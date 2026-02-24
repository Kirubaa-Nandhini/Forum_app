from django.test import TestCase
from django.urls import reverse, resolve
from django.contrib.auth.models import User
from ..forms import NewTopicForm
from ..views import home, board_topics, new_topic
from ..models import Board, Topic, Post


class HomeTests(TestCase):

    def setUp(self):
        self.board = Board.objects.create(
            name='Django',
            description='Django board.'
        )
        self.url = reverse('home')
        self.response = self.client.get(self.url)

    def test_home_view_status_code(self):
        self.assertEqual(self.response.status_code, 200)

    def test_home_url_resolves_home_view(self):
        view = resolve('/')
        self.assertEqual(view.func, home)

    def test_home_view_contains_link_to_topics_page(self):
        board_topics_url = reverse(
            'board_topics', kwargs={'pk': self.board.pk}
        )
        self.assertContains(
            self.response,
            f'href="{board_topics_url}"'
        )


class BoardTopicsTests(TestCase):

    def setUp(self):
        self.board = Board.objects.create(
            name='Django',
            description='Django board.'
        )

    def test_board_topics_view_success_status_code(self):
        url = reverse('board_topics', kwargs={'pk': self.board.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_board_topics_view_not_found_status_code(self):
        url = reverse('board_topics', kwargs={'pk': 99})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_board_topics_url_resolves_board_topics_view(self):
        view = resolve(f'/boards/{self.board.pk}/')
        self.assertEqual(view.func, board_topics)

    def test_board_topics_view_contains_link_back_to_homepage(self):
        url = reverse('board_topics', kwargs={'pk': self.board.pk})
        response = self.client.get(url)
        homepage_url = reverse('home')
        self.assertContains(
            response,
            f'href="{homepage_url}"'
        )


class NewTopicTests(TestCase):

    def setUp(self):
        self.board = Board.objects.create(
            name='Django',
            description='Django board.'
        )

        self.user = User.objects.create_user(
            username='john',
            email='john@doe.com',
            password='123'
        )

        self.url = reverse('new_topic', kwargs={'pk': self.board.pk})

    def test_csrf(self):
        self.client.login(username='john', password='123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'csrfmiddlewaretoken')

    def test_new_topic_valid_post_data(self):
        self.client.login(username='john', password='123')

        data = {
            'subject': 'Test title',
            'message': 'Lorem ipsum dolor sit amet'
        }

        response = self.client.post(self.url, data)

        self.assertTrue(Topic.objects.exists())
        self.assertTrue(Post.objects.exists())

    def test_new_topic_invalid_post_data(self):
        self.client.login(username='john', password='123')

        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 200)

        form = response.context.get('form')
        self.assertTrue(form.errors)

    def test_new_topic_invalid_post_data_empty_fields(self):
        self.client.login(username='john', password='123')

        data = {
            'subject': '',
            'message': ''
        }

        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)

        form = response.context.get('form')
        self.assertTrue(form.errors)

def test_contains_form(self):
    self.client.login(username='john', password='123')
    response = self.client.get(self.url)
    form = response.context.get('form')
    self.assertIsInstance(form, NewTopicForm)