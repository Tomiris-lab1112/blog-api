from rest_framework import status
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from django.core.cache import cache
from django.db import transaction
from django.db.models import Count, Q, QuerySet
from django.shortcuts import get_object_or_404
from django.utils.text import slugify

from apps.blog.models import Category, Tag, Post
from apps.blog.permissions import IsAuthorOrReadOnly
from apps.blog.serializers import (
    CategorySerializer,
    TagSerializer,
    PostListSerializer,
    PostDetailSerializer,
    PostWriteSerializer,
    CommentSerializer,
)
from apps.blog.tasks import send_new_comment_email


CACHE_TIMEOUT = 60 * 10
CATEGORIES_CACHE_KEY = "categories:list"
TAGS_CACHE_KEY = "tags:list"
POSTS_PAGE_SIZE = 10
SLUG_MAX_LENGTH = 50


class CachedListMixin:
    def list(self, request: Request) -> Response:
        data = cache.get(self.cache_key)

        if data is None:
            queryset = self.model.objects.order_by("name")
            data = self.serializer_class(queryset, many=True).data
            cache.set(self.cache_key, data, CACHE_TIMEOUT)

        return Response(data)


class CategoryViewSet(CachedListMixin, ViewSet):
    permission_classes = [AllowAny]
    model = Category
    serializer_class = CategorySerializer
    cache_key = CATEGORIES_CACHE_KEY


class TagViewSet(CachedListMixin, ViewSet):
    permission_classes = [AllowAny]
    model = Tag
    serializer_class = TagSerializer
    cache_key = TAGS_CACHE_KEY


class PostPagination(PageNumberPagination):
    page_size = POSTS_PAGE_SIZE


class PostViewSet(ViewSet):
    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsAuthorOrReadOnly,
    ]

    def get_queryset(self) -> QuerySet[Post]:
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
        )

    def get_post(self, request: Request, pk: str) -> Post:
        queryset = self.get_queryset()

        if request.user.is_authenticated:
            queryset = queryset.filter(
                Q(status=Post.Status.PUBLISHED)
                | Q(author=request.user)
            )
        else:
            queryset = queryset.filter(
                status=Post.Status.PUBLISHED
            )

        if not str(pk).isdigit():
            from django.http import Http404
            raise Http404

        return get_object_or_404(queryset, pk=pk)

    def list(self, request: Request) -> Response:
        queryset = self.get_queryset().filter(
            status=Post.Status.PUBLISHED
        ).order_by("-created_at", "-id")

        category = request.query_params.get("category")

        if category is not None:
            queryset = queryset.filter(category__slug=category)

        paginator = PostPagination()
        page = paginator.paginate_queryset(
            queryset, request, view=self
        )

        serializer = PostListSerializer(page, many=True)

        return paginator.get_paginated_response(
            serializer.data
        )

    def retrieve(self, request: Request, pk=None) -> Response:
        post = self.get_post(request, pk)

        return Response(PostDetailSerializer(post).data)

    def create(self, request: Request) -> Response:
        serializer = PostWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        title = serializer.validated_data["title"]
        base_slug = slugify(title) or "post"
        base_slug = base_slug[:SLUG_MAX_LENGTH]

        slug = base_slug
        number = 2

        while Post.objects.filter(slug=slug).exists():
            suffix = f"-{number}"
            slug = base_slug[:SLUG_MAX_LENGTH - len(suffix)] + suffix
            number += 1

        post = serializer.save(
            author=request.user,
            slug=slug,
        )

        post = self.get_queryset().get(pk=post.pk)

        return Response(
            PostDetailSerializer(post).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(
        self, request: Request, pk=None
    ) -> Response:
        post = self.get_post(request, pk)
        self.check_object_permissions(request, post)

        serializer = PostWriteSerializer(
            post,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        post = self.get_queryset().get(pk=post.pk)

        return Response(PostDetailSerializer(post).data)

    def destroy(self, request: Request, pk=None) -> Response:
        post = self.get_post(request, pk)
        self.check_object_permissions(request, post)
        post.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=True,
        methods=["get", "post"],
        url_path="comments",
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def comments(self, request: Request, pk=None) -> Response:
        post = self.get_post(request, pk)

        if post.status != Post.Status.PUBLISHED:
            return Response(
                {"detail": "Not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if request.method == "GET":
            comments = post.comments.select_related(
                "author"
            ).order_by("created_at", "id")

            return Response(
                CommentSerializer(comments, many=True).data
            )

        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        comment = serializer.save(
            post=post,
            author=request.user,
        )

        if post.author_id != request.user.id:
            transaction.on_commit(
                lambda: send_new_comment_email.delay(comment.id)
            )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )