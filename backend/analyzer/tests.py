from django.test import TestCase
from rest_framework.test import APIClient


class AnalyzerAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        reg_resp = self.client.post(
            "/api/auth/register/",
            {
                "email": "tester@example.com",
                "password": "password1234",
                "full_name": "Tester",
            },
            format="json",
        )
        self.api_key = reg_resp.json()["user"]["api_key"]
        self.urgency_payload = {
            "subject": "URGENT: account locked",
            "body": "Act now! Your account will be locked within 24 hours. Click here to secure it immediately before it is too late. Do not ignore this warning.",
            "has_links": True,
            "has_attachments": False,
        }
        self.authority_payload = {
            "subject": "Notice from your bank",
            "body": "Dear customer. This is an official notice from the Security Department. Your account violates our policy and must be verified. Confirm your details at http://bank-secure.example/login",
            "has_links": True,
            "has_attachments": False,
        }
        self.persuasion_payload = {
            "subject": "You have been selected",
            "body": "Congratulations! You have won a free vacation package. Claim your reward now with this exclusive limited-time offer. Click here to activate it.",
            "has_links": True,
            "has_attachments": False,
        }
        self.legit_payload = {
            "subject": "meeting notes",
            "body": "Hi all, attached are the notes from yesterday's meeting about the python release. Please review the action items before Friday. Thanks, Vince",
            "has_links": False,
            "has_attachments": True,
        }

    def test_web_analyze_uses_real_models_and_returns_predictions(self):
        resp = self.client.post("/api/analyze/", self.urgency_payload, format="json")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data["models_info"]["is_placeholder"])
        self.assertTrue(data["is_phishing_likely"])
        self.assertGreater(data["phishing_probability"], 0.7)
        self.assertEqual(data["most_probable_strategy"], "Urgencia")
        self.assertIsNotNone(data["unsupervised_profile"])

    def test_legitimate_email_gets_low_phishing_probability(self):
        resp = self.client.post("/api/analyze/", self.legit_payload, format="json")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data["is_phishing_likely"])
        self.assertLess(data["phishing_probability"], 0.35)

    def test_public_api_requires_valid_api_key(self):
        anon = APIClient()
        no_key = anon.post("/api/v1/analyze/", self.urgency_payload, format="json")
        self.assertEqual(no_key.status_code, 401)

        bad_key = anon.post(
            "/api/v1/analyze/",
            self.urgency_payload,
            format="json",
            HTTP_X_API_KEY="pf_invalid_key",
        )
        self.assertEqual(bad_key.status_code, 401)

    def test_public_api_works_for_all_strategies_with_x_api_key_and_bearer(self):
        anon = APIClient()
        r_auth = anon.post(
            "/api/v1/analyze/",
            self.authority_payload,
            format="json",
            HTTP_X_API_KEY=self.api_key,
        )
        self.assertEqual(r_auth.status_code, 200)
        self.assertTrue(r_auth.json()["is_phishing_likely"])
        self.assertEqual(r_auth.json()["most_probable_strategy"], "Autoridad")

        r_pers = anon.post(
            "/api/v1/analyze/",
            self.persuasion_payload,
            format="json",
            HTTP_AUTHORIZATION=f"Bearer {self.api_key}",
        )
        self.assertEqual(r_pers.status_code, 200)
        self.assertTrue(r_pers.json()["is_phishing_likely"])
        self.assertEqual(r_pers.json()["most_probable_strategy"], "Persuasión")

    def test_short_text_fallback_does_not_fail(self):
        resp = self.client.post(
            "/api/analyze/",
            {
                "subject": "Verify account",
                "body": "Click now",
                "has_links": True,
                "has_attachments": False,
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(
            resp.json()["most_probable_strategy"],
            ("Autoridad", "Persuasión", "Urgencia"),
        )

    def test_regenerating_key_invalidates_previous_api_key(self):
        old_key = self.api_key
        regen = self.client.post("/api/auth/regenerate-api-key/")
        new_key = regen.json()["api_key"]

        anon = APIClient()
        old_resp = anon.post(
            "/api/v1/analyze/",
            self.urgency_payload,
            format="json",
            HTTP_X_API_KEY=old_key,
        )
        self.assertEqual(old_resp.status_code, 401)

        new_resp = anon.post(
            "/api/v1/analyze/",
            self.urgency_payload,
            format="json",
            HTTP_X_API_KEY=new_key,
        )
        self.assertEqual(new_resp.status_code, 200)
