from __future__ import annotations

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin


Account = get_user_model()


@admin.register(Account)
class AccountAdmin(UserAdmin):
	fieldsets = UserAdmin.fieldsets + (
		(
			"Profile",
			{
				"fields": (
					"profile_picture",
				)
			},
		),
	)

	add_fieldsets = UserAdmin.add_fieldsets + (
		(
			"Profile",
			{
				"fields": (
					"profile_picture",
				)
			},
		),
	)

	list_display = (
		"username",
		"email",
		"is_active",
		"is_staff",
		"is_superuser",
	)

