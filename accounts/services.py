from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken, UntypedToken


Account = get_user_model()


class AuthServiceError(Exception):
	"""Base exception for auth service layer."""


class InvalidCredentials(AuthServiceError):
	pass


class InactiveAccount(AuthServiceError):
	pass


class AuthService:
	def tokens_for_user(self, user) -> dict[str, str]:
		refresh = RefreshToken.for_user(user)
		return {
			"access": str(refresh.access_token),
			"refresh": str(refresh),
		}

	def register_user(
		self,
		*,
		username: str,
		email: str,
		password: str,
		first_name: str = "",
		last_name: str = "",
		profile_picture=None,
	):
		user = Account(
			username=username,
			email=email,
			first_name=first_name,
			last_name=last_name,
		)
		user.set_password(password)
		user.save()

		if profile_picture is not None:
			user.profile_picture = profile_picture
			user.save(update_fields=["profile_picture"])

		return user, self.tokens_for_user(user)

	def login_user(self, *, username: str, password: str):
		user = Account.objects.filter(username__iexact=username).first()
		if user is None or not user.check_password(password):
			raise InvalidCredentials("Invalid credentials")
		if not user.is_active:
			raise InactiveAccount("Account is inactive")
		return user, self.tokens_for_user(user)

	def refresh_access_token(self, *, refresh: str) -> str:
		token = RefreshToken(refresh)
		return str(token.access_token)

	def verify_token(self, *, token: str) -> None:
		UntypedToken(token)

	def blacklist_refresh_token(self, *, refresh: str) -> None:
		token = RefreshToken(refresh)
		token.blacklist()


auth_service = AuthService()

