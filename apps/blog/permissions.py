from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.blog.models import Post


class IsAuthorOrReadOnly(BasePermission):
    def has_object_permission(
        self, request: Request, view: APIView, obj: Post
    ) -> bool:
        if request.method in SAFE_METHODS:
            return True

        if request.method == "DELETE":
            return obj.author == request.user or request.user.is_staff

        return obj.author == request.user