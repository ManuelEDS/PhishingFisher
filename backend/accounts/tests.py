from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


class AccountsFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_creates_user_and_api_key_without_verification(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "ana@example.com",
                "password": "superpassword123",
                "full_name": "Ana López",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["user"]["email"], "ana@example.com")
        self.assertEqual(data["user"]["full_name"], "Ana López")
        self.assertNotIn("username", data["user"])
        self.assertNotIn("organization", data["user"])
        self.assertTrue(data["user"]["api_key"].startswith("pf_"))

    def test_login_with_email_and_regenerate_api_key(self):
        self.client.post(
            "/api/auth/register/",
            {
                "email": "carlos@example.com",
                "password": "secretpassword1",
                "full_name": "Carlos Ruiz",
            },
            format="json",
        )
        self.client.post("/api/auth/logout/")

        login_resp = self.client.post(
            "/api/auth/login/",
            {"email": "carlos@example.com", "password": "secretpassword1"},
            format="json",
        )
        self.assertEqual(login_resp.status_code, 200)
        old_key = login_resp.json()["user"]["api_key"]

        regen_resp = self.client.post("/api/auth/regenerate-api-key/")
        self.assertEqual(regen_resp.status_code, 200)
        new_key = regen_resp.json()["api_key"]
        self.assertNotEqual(old_key, new_key)
        self.assertTrue(new_key.startswith("pf_"))

        me_resp = self.client.get("/api/auth/me/")
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.json()["user"]["api_key"], new_key)
