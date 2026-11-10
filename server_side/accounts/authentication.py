from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


class BearerTokenAuthentication(TokenAuthentication):
    keyword = "Bearer"

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)

        # Reject banned users even if their token is valid
        if user.status == "banned":
            raise AuthenticationFailed(
                "Your account has been banned."
            )

        return user, token