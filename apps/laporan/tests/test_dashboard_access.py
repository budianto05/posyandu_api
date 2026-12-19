from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DashboardLoginNextRedirectTest(TestCase):
    def test_login_with_next_redirects_back_to_dashboard(self):
        User = get_user_model()
        password = "KaderPassword123!"
        user = User.objects.create_user(username="kader_test", password=password)

        dashboard_url = reverse("home")
        login_url = reverse("login")

        # 1. Tamu diarahkan ke /login/?next=/
        res_guest = self.client.get(dashboard_url)
        self.assertEqual(res_guest.status_code, 302)
        self.assertEqual(res_guest["Location"], f"{login_url}?next={dashboard_url}")

        # 2. Login dengan parameter next mengarah kembali ke dashboard
        res_login = self.client.post(
            f"{login_url}?next={dashboard_url}",
            data={"username": user.username, "password": password},
        )
        self.assertEqual(res_login.status_code, 302)
        self.assertEqual(res_login["Location"], dashboard_url)

        # 3. Ikuti redirect sampai halaman dashboard (200)
        res_final = self.client.post(
            f"{login_url}?next={dashboard_url}",
            data={"username": user.username, "password": password},
            follow=True,
        )
        self.assertEqual(res_final.status_code, 200)
        self.assertEqual(res_final.request["PATH_INFO"], dashboard_url)