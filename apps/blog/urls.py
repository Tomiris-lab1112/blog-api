from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.blog.views import (
    CategoryViewSet,
    TagViewSet,
    PostViewSet,
)

router = DefaultRouter(trailing_slash=False)

router.register("categories", CategoryViewSet, basename="category")
router.register("tags", TagViewSet, basename="tag")
router.register("posts", PostViewSet, basename="post")

urlpatterns = [
    path("v1/", include(router.urls)),
]