from django.contrib.auth.models import User
from django.urls import reverse, resolve
from django.contrib.auth import views as auth_views
from django.test import TestCase


class PasswordChangeTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='john',
            email='john@doe.com',
            password='oldpassword'
        )
        self.client.login(username='john', password='oldpassword')
        self.url = reverse('password_change')
        self.response = self.client.get(self.url)

    def test_status_code(self):
        self.assertEquals(self.response.status_code, 200)

    def test_view_function(self):
        view = resolve('/settings/password/')
        self.assertEquals(view.func.view_class, auth_views.PasswordChangeView)

    def test_csrf(self):
        self.assertContains(self.response, 'csrfmiddlewaretoken')

    def test_contains_form(self):
        self.assertContains(self.response, '<input', 4)

    def test_redirect_if_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url)
        self.assertNotEquals(response.status_code, 200)
class SuccessfulPasswordChangeTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='john',
            email='john@doe.com',
            password='oldpassword'
        )
        self.client.login(username='john', password='oldpassword')
        self.url = reverse('password_change')
        self.response = self.client.post(self.url, {
            'old_password': 'oldpassword',
            'new_password1': 'newstrongpassword123',
            'new_password2': 'newstrongpassword123'
        })

    def test_redirection(self):
        url = reverse('password_change_done')
        self.assertRedirects(self.response, url)

    def test_password_changed(self):
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newstrongpassword123'))