from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


Account = get_user_model()


class AccountSerializer(serializers.ModelSerializer):
	profile_picture = serializers.SerializerMethodField()

	class Meta:
		model = Account
		fields = (
			"id",
			"username",
			"email",
			"first_name",
			"last_name",
			"is_active",
			"profile_picture",
		)
		read_only_fields = fields

	def get_profile_picture(self, obj):
		if not getattr(obj, "profile_picture", None):
			return None
		if not obj.profile_picture:
			return None

		try:
			url = obj.profile_picture.url
		except Exception:
			return None

		request = self.context.get("request")
		if request is None:
			return url
		return request.build_absolute_uri(url)


class RegisterSerializer(serializers.ModelSerializer):
	password = serializers.CharField(write_only=True, trim_whitespace=False)

	class Meta:
		model = Account
		fields = (
			"username",
			"email",
			"password",
			"first_name",
			"last_name",
			"profile_picture",
		)

	def validate_username(self, value: str) -> str:
		value = (value or "").strip()
		if not value:
			raise serializers.ValidationError("Username is required.")
		if Account.objects.filter(username__iexact=value).exists():
			raise serializers.ValidationError("Username already exists.")
		return value

	def validate_email(self, value: str) -> str:
		value = (value or "").strip().lower()
		if not value:
			raise serializers.ValidationError("Email is required.")
		if Account.objects.filter(email__iexact=value).exists():
			raise serializers.ValidationError("Email already exists.")
		return value

	def validate_password(self, value: str) -> str:
		try:
			validate_password(value)
		except DjangoValidationError as exc:
			raise serializers.ValidationError(list(exc.messages))
		return value


class LoginSerializer(serializers.Serializer):
	username = serializers.CharField()
	password = serializers.CharField(write_only=True, trim_whitespace=False)

	def validate(self, attrs):
		username = (attrs.get("username") or "").strip()
		password = attrs.get("password") or ""

		if not username or not password:
			raise serializers.ValidationError("Username and password are required.")

		attrs["username"] = username
		attrs["password"] = password
		return attrs

