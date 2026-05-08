from __future__ import annotations

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.exceptions import TokenError

from .permissions import IsActiveUser
from .serializers import AccountSerializer, LoginSerializer, RegisterSerializer
from .services import (
    InactiveAccount,
    InvalidCredentials,
    auth_service,
)


def _success(message: str, data=None, http_status: int = status.HTTP_200_OK):
    payload = {"message": message}
    if data is not None:
        payload["data"] = data
    return Response(payload, status=http_status)


def _error(message: str, http_status: int, details=None):
    payload = {"error": message}
    if details is not None:
        payload["details"] = details
    return Response(payload, status=http_status)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return _error("Validation error", status.HTTP_400_BAD_REQUEST, serializer.errors)

        user, tokens = auth_service.register_user(**serializer.validated_data)
        data = {
            "user": AccountSerializer(user, context={"request": request}).data,
            "tokens": tokens,
        }
        return _success("Registration successful", data, status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return _error("Validation error", status.HTTP_400_BAD_REQUEST, serializer.errors)

        try:
            user, tokens = auth_service.login_user(
                username=serializer.validated_data["username"],
                password=serializer.validated_data["password"],
            )
        except InactiveAccount:
            return _error("Account is inactive", status.HTTP_403_FORBIDDEN)
        except InvalidCredentials:
            return _error("Invalid credentials", status.HTTP_401_UNAUTHORIZED)

        data = {
            "user": AccountSerializer(user, context={"request": request}).data,
            "tokens": tokens,
        }
        return _success("Login successful", data, status.HTTP_200_OK)


class RefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_str = request.data.get("refresh")
        if not refresh_str:
            return _error("Refresh token is required", status.HTTP_400_BAD_REQUEST)

        try:
            access = auth_service.refresh_access_token(refresh=refresh_str)
        except TokenError:
            return _error("Invalid or expired token", status.HTTP_401_UNAUTHORIZED)

        return _success("Token refreshed", {"access": access}, status.HTTP_200_OK)


class VerifyView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.data.get("token")
        if not token:
            return _error("Token is required", status.HTTP_400_BAD_REQUEST)

        try:
            auth_service.verify_token(token=token)
        except TokenError:
            return _error("Invalid or expired token", status.HTTP_401_UNAUTHORIZED)

        return _success("Token is valid", {"valid": True}, status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser]

    def post(self, request):
        refresh_str = request.data.get("refresh")
        if not refresh_str:
            return _error("Refresh token is required", status.HTTP_400_BAD_REQUEST)

        try:
            auth_service.blacklist_refresh_token(refresh=refresh_str)
        except TokenError:
            return _error("Invalid or expired token", status.HTTP_401_UNAUTHORIZED)
        except Exception:
            return _error("Unable to logout", status.HTTP_400_BAD_REQUEST)

        return _success("Logout successful", status.HTTP_200_OK)


class MeView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser]

    def get(self, request):
        return _success(
            "Current user",
            {"user": AccountSerializer(request.user, context={"request": request}).data},
            status.HTTP_200_OK,
        )
