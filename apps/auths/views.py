from rest_framework.decorators import action 
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request as DRFRequest 
from rest_framework.response import Response as DRFResponse
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.auths.serializers import (
    UserDetailSerializer,
    UserLoginSerializer,
    UserRegisterSerializer,
)

ACCESS_TOKEN_HEADER = "X-Access-Token"
REFRESH_TOKEN_HEADER = "X-Refresh-Token"

class UserViewSet(ViewSet) :


    @action(
        detail=False,
        methods=["post"],
        permission_classes=[AllowAny],
    )
    def register(self, request: DRFRequest) -> DRFResponse:
        """Register a new user"""
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return DRFResponse(
            data=UserDetailSerializer(user).data,
            status=HTTP_201_CREATED,
        )

    @action(
        detail=False,
        methods=["post"],
        permission_classes=[AllowAny],
    )
    def login(self, request: DRFRequest) -> DRFResponse:
        """Log in and return JWT tokens it headers"""
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)

        return DRFResponse(
            data=UserDetailSerializer(user).data,
            status=HTTP_200_OK,
            headers={
                ACCESS_TOKEN_HEADER: str(refresh.access_token),
                REFRESH_TOKEN_HEADER: str(refresh),
            },
        )

    @action(
        detail=False,
        methods=["get", "patch"],
        permission_classes=[IsAuthenticated],
    )
    def me(self, request: DRFRequest) -> DRFResponse:
        """Read or update the current users profile"""
        user = request.user

        if request.method == "PATCH":
            serializer = UserDetailSerializer(
                instance=user,
                data=request.data,
                partial=True,
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()

        return DRFResponse(
            data=UserDetailSerializer(user).data,
            status=HTTP_200_OK,
        )

class CustomTokenRefreshView(TokenRefreshView):
    """Return the new access token in a response header"""

    def post(self,request, *args, **kwargs) -> DRFResponse:
        response = super().post(request, *args, **kwargs)
        access_token = response.data.pop("access", None)

        if access_token is not None:
            response[ACCESS_TOKEN_HEADER] = access_token

        return response
