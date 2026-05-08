from django.urls import path

from .views import (
	LoginView,
	LogoutView,
	MeView,
	RefreshView,
	RegisterView,
	VerifyView,
)


urlpatterns = [
	path("register/", RegisterView.as_view(), name="auth-register"),
	path("login/", LoginView.as_view(), name="auth-login"),
	path("logout/", LogoutView.as_view(), name="auth-logout"),
	path("refresh/", RefreshView.as_view(), name="auth-refresh"),
	path("verify/", VerifyView.as_view(), name="auth-verify"),
	path("me/", MeView.as_view(), name="auth-me"),
]

