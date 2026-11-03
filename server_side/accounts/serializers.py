import re

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import User



def validate_strong_password(value, attrs):
    if len(value) < 16 or not all((re.search(r'[a-z]', value), re.search(r'[A-Z]', value), re.search(r'\d', value), re.search(r'[^\w\s]', value))):
        raise serializers.ValidationError('Password must be at least 16 characters with uppercase, lowercase, number and symbol.')
    parts = [attrs.get('firstName', ''), attrs.get('lastName', ''), attrs.get('username', ''), attrs.get('email', '').split('@')[0]]
    if any(len(part) >= 3 and part.lower() in value.lower() for part in parts):
        raise serializers.ValidationError('Password cannot contain personal information or email name.')
    validate_password(value)
    return value


class RegisterSerializer(serializers.ModelSerializer):
    firstName = serializers.CharField(
        source="first_name",
        required=True,
        allow_blank=False
    )

    lastName = serializers.CharField(
        source="last_name",
        required=True,
        allow_blank=False
    )

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )

    termsAccepted = serializers.BooleanField(
        write_only=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "firstName",
            "lastName",
            "username",
            "email",
            "password",
            "termsAccepted",
        ]
        read_only_fields = ["id"]

    def validate_termsAccepted(self, value):
        if not value:
            raise serializers.ValidationError(
                "You must accept the terms."
            )
        return value

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "Username already exists."
            )
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "Email already exists."
            )
        return value

    def create(self, validated_data):
        validated_data.pop("termsAccepted")
        password = validated_data.pop("password")

        try:
            with transaction.atomic():
                return User.objects.create_user(
                    password=password,
                    terms_accepted_at=timezone.now(),
                    **validated_data
                )
        except IntegrityError:
            raise serializers.ValidationError(
                "Unable to register. Username or email may already exist."
            )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField() #ting stated just email and password login, so I don't know about the username but I added it
    
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        username = attrs.get("username")
        password = attrs.get("password")
        
        user = User.objects.filter(username__iexact=username).first()
        
        if user is None or not user.check_password(password):
            raise serializers.ValidationError(
                "Invalid username or password."
            )
            
        if not user.is_active:
            raise serializers.ValidationError(
                "This account is inactive."
            )
            
        attrs['user'] = user
        return attrs
    

class UpdateUserSerializer(serializers.ModelSerializer):
    firstName = serializers.CharField(
        source="first_name",
        required=False,
        allow_blank=False
    )

    lastName = serializers.CharField(
        source="last_name",
        required=False,
        allow_blank=False
    )

    username = serializers.CharField(
        required=False,
        min_length=5
    )

    email = serializers.EmailField(required=False)

    currentPassword = serializers.CharField(
        required=False,
        write_only=True
    )

    password = serializers.CharField(
        required=False,
        write_only=True
    )

    class Meta:
        model = User
        fields = [
            "firstName",
            "lastName",
            "username",
            "email",
            "currentPassword",
            "password"
        ]

    def validate(self, attrs):
        if ("email" in attrs or "password" in attrs) and not attrs.get("currentPassword"):
            raise serializers.ValidationError({
                "currentPassword": "Required to change email or password."
            })

        if "password" in attrs:
            user = self.context["request"].user

            context = {
                "firstName": attrs.get("first_name", user.first_name),
                "lastName": attrs.get("last_name", user.last_name),
                "username": attrs.get("username", user.username),
                "email": attrs.get("email", user.email),
            }

            validate_strong_password(attrs["password"], context)

        return attrs