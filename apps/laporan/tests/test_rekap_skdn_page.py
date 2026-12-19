from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class RekapSKDNPageTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.username = "kader_skdn"
        self.password = "RahasiaPosyandu123!"
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )
        self.url = reverse("rekap-skdn-page")

    def test_guest_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        login_url = reverse("login")
        self.assertEqual(response["Location"], f"{login_url}?next={self.url}")

    def test_authenticated_user_renders_200(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "base.html")
        self.assertTemplateUsed(response, "laporan/rekap_skdn.html")
        self.assertContains(response, "Rekap SKDN")

    def test_authenticated_user_with_periode_query(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url, {"periode": "2026-12"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["periode"], "2026-12")
        self.assertContains(response, 'value="2026-12"')

    def test_dashboard_contains_rekap_skdn_nav_link(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.url)