from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DashboardLoginNextRedirectTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.password = "KaderPassword123!"
        self.user = User.objects.create_user(username="kader_test", password=self.password)
        self.dashboard_url = reverse("home")
        self.login_url = reverse("login")

    def test_login_with_next_redirects_back_to_dashboard(self):
        # 1. Tamu diarahkan ke /login/?next=/
        res_guest = self.client.get(self.dashboard_url)
        self.assertEqual(res_guest.status_code, 302)
        self.assertEqual(res_guest["Location"], f"{self.login_url}?next={self.dashboard_url}")

        # 2. Login dengan parameter next mengarah kembali ke dashboard
        target = f"{self.login_url}?next={self.dashboard_url}"
        res_login = self.client.post(
            target,
            data={"username": self.user.username, "password": self.password},
        )
        self.assertEqual(res_login.status_code, 302)
        self.assertEqual(res_login["Location"], self.dashboard_url)

        # 3. Ikuti redirect sampai halaman dashboard (200)
        res_final = self.client.post(
            target,
            data={"username": self.user.username, "password": self.password},
            follow=True,
        )
        self.assertEqual(res_final.status_code, 200)
        self.assertEqual(res_final.request["PATH_INFO"], self.dashboard_url)

    def test_login_rejects_external_next_open_redirect(self):
        res = self.client.post(
            f"{self.login_url}?next=https://example.com/phishing",
            data={"username": self.user.username, "password": self.password},
        )
        self.assertEqual(res.status_code, 302)
        self.assertNotIn("example.com", res["Location"])