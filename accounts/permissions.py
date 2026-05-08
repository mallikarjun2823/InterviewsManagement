from __future__ import annotations

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
	message = "You do not have permission to modify this resource."

	def has_object_permission(self, request, view, obj):
		if request.method in SAFE_METHODS:
			return True

		user = getattr(request, "user", None)
		if not user or not user.is_authenticated:
			return False

		if getattr(user, "is_staff", False) or getattr(user, "is_superuser", False):
			return True

		if hasattr(obj, "pk") and obj.__class__.__name__ in {"Account", "ActiveAccount"}:
			return obj.pk == user.pk

		for attr in ("owner", "user", "account"):
			owner_obj = getattr(obj, attr, None)
			if owner_obj is not None and getattr(owner_obj, "pk", None) == user.pk:
				return True

		return False


class IsAdmin(BasePermission):
	message = "Admin access required."

	def has_permission(self, request, view):
		user = getattr(request, "user", None)
		return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


class IsActiveUser(BasePermission):
	message = "Inactive account."

	def has_permission(self, request, view):
		user = getattr(request, "user", None)
		return bool(user and user.is_authenticated and user.is_active)

