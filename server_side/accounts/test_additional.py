
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory
from rest_framework.request import Request
from rest_framework.parsers import JSONParser

from accounts import views


class AccountAdditionalTests(SimpleTestCase):

    def setUp(self):
        self.factory = APIRequestFactory()

    @patch('accounts.views.RegisterSerializer')
    @patch('accounts.views.User.objects.filter')
    @patch('accounts.views.User.objects.create_user')
    @patch('accounts.views.send_verification')
    @patch('accounts.views.transaction.atomic', return_value=nullcontext())
    def test_registration_success(
        self, atomic, send, create, filt, serializer
    ):
        serializer.return_value.validated_data = dict(
            username='newuser',
            email='new@example.com',
            password='SecurePass123!abcd',
            first_name='New',
            last_name='User'
        )

        filt.return_value.exists.return_value = False

        create.return_value = SimpleNamespace(
            id=8,
            first_name='New',
            last_name='User',
            username='newuser',
            email='new@example.com',
            email_verified_at=None,
            profile_photo_url=None,
            status='active'
        )

        request = Request(
            self.factory.post('/api/user', {}, format='json'),
            parsers=[JSONParser()]
        )

        response = views.create_user(request)

        self.assertEqual(response.status_code, 201)
        create.assert_called_once()
        send.assert_called_once_with(create.return_value)

    @patch('accounts.views.RegisterSerializer')
    @patch('accounts.views.User.objects.filter')
    def test_duplicate_registration_rejected(
        self, filt, serializer
    ):
        serializer.return_value.validated_data = dict(
            username='taken',
            email='taken@example.com'
        )

        filt.return_value.exists.return_value = True

        request = Request(
            self.factory.post('/api/user', {}, format='json'),
            parsers=[JSONParser()]
        )

        response = views.create_user(request)

        self.assertEqual(response.status_code, 409)

    @patch('accounts.views.limited', return_value=False)
    @patch('accounts.views.User.objects.filter')
    @patch('accounts.views.LoginSerializer')
    def test_login_invalid_password(
        self, serializer, filt, limited
    ):
        serializer.return_value.validated_data = {
            'email': 'a@example.com',
            'password': 'wrong'
        }

        filt.return_value.first.return_value = SimpleNamespace(
            check_password=Mock(return_value=False)
        )

        response = views.login_user(
            self.factory.post('/api/user/login', {}, format='json')
        )

        self.assertEqual(response.status_code, 401)

    @patch('accounts.views.limited', return_value=False)
    @patch('accounts.views.User.objects.filter')
    @patch('accounts.views.LoginSerializer')
    def test_banned_account_login_rejected(
        self, serializer, filt, limited
    ):
        serializer.return_value.validated_data = {
            'email': 'a@example.com',
            'password': 'correct'
        }

        filt.return_value.first.return_value = SimpleNamespace(
            check_password=Mock(return_value=True),
            status='banned',
            email_verified_at='yes'
        )

        response = views.login_user(
            self.factory.post('/api/user/login', {}, format='json')
        )

        self.assertEqual(response.status_code, 403)

    @patch('accounts.views.limited', return_value=False)
    @patch('accounts.views.User.objects.filter')
    @patch('accounts.views.LoginSerializer')
    def test_unverified_account_login_rejected(
        self, serializer, filt, limited
    ):
        serializer.return_value.validated_data = {
            'email': 'a@example.com',
            'password': 'correct'
        }

        filt.return_value.first.return_value = SimpleNamespace(
            check_password=Mock(return_value=True),
            status='active',
            email_verified_at=None
        )

        response = views.login_user(
            self.factory.post('/api/user/login', {}, format='json')
        )

        self.assertEqual(response.status_code, 403)

    @patch('accounts.views.limited', return_value=False)
    @patch('accounts.views.Token.objects.get_or_create')
    @patch('accounts.views.User.objects.filter')
    @patch('accounts.views.LoginSerializer')
    def test_verified_account_login_success(
        self, serializer, filt, token, limited
    ):
        serializer.return_value.validated_data = {
            'email': 'a@example.com',
            'password': 'correct'
        }

        user = SimpleNamespace(
            id=3,
            first_name='A',
            last_name='B',
            username='ab',
            email='a@example.com',
            status='active',
            email_verified_at='yes',
            profile_photo_url=None,
            check_password=Mock(return_value=True)
        )

        filt.return_value.first.return_value = user

        token.return_value = (
            SimpleNamespace(key='test-token'),
            True
        )

        response = views.login_user(
            self.factory.post('/api/user/login', {}, format='json')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['authToken'], 'test-token')
