from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


Account = get_user_model()


class AuthFlowTests(APITestCase):
	def test_register_login_me_logout(self):
		register_payload = {
			"username": "alice",
			"email": "alice@example.com",
			"password": "StrongPass123!",
		}
		res = self.client.post("/api/auth/register/", register_payload, format="json")
		self.assertEqual(res.status_code, 201)
		self.assertIn("data", res.data)
		self.assertIn("tokens", res.data["data"])
		access = res.data["data"]["tokens"]["access"]
		refresh = res.data["data"]["tokens"]["refresh"]

		login_payload = {"username": "alice", "password": "StrongPass123!"}
		res = self.client.post("/api/auth/login/", login_payload, format="json")
		self.assertEqual(res.status_code, 200)
		self.assertIn("tokens", res.data["data"])

		self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
		res = self.client.get("/api/auth/me/")
		self.assertEqual(res.status_code, 200)
		self.assertEqual(res.data["data"]["user"]["username"], "alice")

		res = self.client.post("/api/auth/logout/", {"refresh": refresh}, format="json")
		self.assertEqual(res.status_code, 200)

	def test_inactive_user_cannot_access_me(self):
		user = Account.objects.create_user(
			username="inactive",
			email="inactive@example.com",
			password="StrongPass123!",
			is_active=False,
		)

		res = self.client.post(
			"/api/auth/login/",
			{"username": "inactive", "password": "StrongPass123!"},
			format="json",
		)
		self.assertEqual(res.status_code, 403)

