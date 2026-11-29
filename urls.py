from django.contrib import admin
from django.urls import include, path

admin.site.index_template = "admin/blog/dashboard.html"

urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/auths/", include("apps.auths.urls")),
    path("api/blog/", include("apps.blog.urls")),
]