from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.exceptions import AuthenticationFailed
from accounts.authentication import BearerTokenAuthentication


class AuthenticationTests(SimpleTestCase):
    @patch("rest_framework.authentication.TokenAuthentication.authenticate_credentials")
    def test_banned_user_token_rejected(self, authenticate):
        authenticate.return_value = (
            SimpleNamespace(status="banned"), SimpleNamespace(key="token"))
        with self.assertRaises(AuthenticationFailed):
            BearerTokenAuthentication().authenticate_credentials("token")

    @patch("rest_framework.authentication.TokenAuthentication.authenticate_credentials")
    def test_active_user_token_accepted(self, authenticate):
        user = SimpleNamespace(status="active")
        token = SimpleNamespace(key="token")
        authenticate.return_value = (user, token)
        self.assertEqual(
            BearerTokenAuthentication().authenticate_credentials("token"),
            (user, token)
        )
