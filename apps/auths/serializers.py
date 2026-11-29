from typing import Any

from django.contrib.auth.password_validation import validate_password 
from rest_framework import serializers

from apps.auths.models import User 

class UserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")
        read_only_fields =("id", "email")

class UserRegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "password")
        read_only_fields = ("id",)

    def validate_email(self, value: str) -> str:
        """Normalize email and check uniqueness"""
        value = value.lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists"
            )

        return value 

    def validate_password(self, value: str) -> str:
        """Check password strength"""
        validate_password(value)
        return value 

    def create(self, validated_data: dict[str, Any]) -> User:
        """Create a user with a hashed password"""
        return User.objects.create_user(**validated_data)

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs: dict[str,Any]) -> dict[str, Any] :
        """Check user credentials"""
        email = attrs["email"].lower()
        user = User.objects.filter(email=email).first()

        if (
            user is None
            or not user.is_active
            or not user.check_password(attrs["password"])
        ):
            raise serializers.ValidationError(
                "Invalid email or password"
            )

        attrs["user"] = user 
        return attrs 
  