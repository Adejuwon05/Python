from django.test import TestCase
from django.test import Client
from django.contrib.auth.models import User
from django.urls import reverse


class AccountTests(TestCase):
    def credentials(self):
        return {"username": "learner", "password": "River!Trail7294"}

    def test_registration_stores_a_hashed_password(self):
        credentials = self.credentials()
        response = self.client.post(reverse("register"), {
            "username": credentials["username"],
            "password1": credentials["password"],
            "password2": credentials["password"],
        })
        self.assertRedirects(response, reverse("login"))
        user = User.objects.get(username="learner")
        self.assertNotEqual(user.password, credentials["password"])
        self.assertTrue(user.check_password(credentials["password"]))

    def test_invalid_registration_does_not_create_user(self):
        response = self.client.post(reverse("register"), {
            "username": "learner", "password1": "River!Trail7294",
            "password2": "Different!7294",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())
        self.assertTrue(response.context["form"].errors)

    def test_home_requires_login(self):
        self.assertRedirects(self.client.get(reverse("home")), "/login/?next=/")

    def test_login_and_logout_with_csrf_protection(self):
        User.objects.create_user(**self.credentials())
        client = Client(enforce_csrf_checks=True)
        client.get(reverse("login"))
        token = client.cookies["csrftoken"].value
        response = client.post(reverse("login"), {
            **self.credentials(), "csrfmiddlewaretoken": token,
        })
        self.assertRedirects(response, reverse("home"))
        self.assertContains(client.get(reverse("home")), "Welcome, learner!")
        self.assertEqual(client.get(reverse("logout")).status_code, 405)
        self.assertEqual(client.post(reverse("logout")).status_code, 403)
        token = client.cookies["csrftoken"].value
        response = client.post(reverse("logout"), {"csrfmiddlewaretoken": token})
        self.assertRedirects(response, reverse("login"))
        self.assertRedirects(client.get(reverse("home")), "/login/?next=/")

    def test_wrong_password_does_not_start_session(self):
        User.objects.create_user(**self.credentials())
        response = self.client.post(reverse("login"), {
            "username": "learner", "password": "incorrect",
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_duplicate_username_is_rejected(self):
        User.objects.create_user(**self.credentials())
        response = self.client.post(reverse("register"), {
            "username": "learner", "password1": "River!Trail7294",
            "password2": "River!Trail7294",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 1)
        self.assertIn("username", response.context["form"].errors)
