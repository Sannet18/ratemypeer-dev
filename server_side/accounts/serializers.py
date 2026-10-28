from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )

    terms_accepted = serializers.BooleanField(
        write_only=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "username",
            "email",
            "password",
            "terms_accepted",
        ]
        read_only_fields = ["id"]

    def validate_terms_accepted(self, value):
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
        validated_data.pop("terms_accepted")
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