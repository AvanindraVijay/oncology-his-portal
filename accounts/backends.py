from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

UserModel = get_user_model()

class EmailBackend(ModelBackend):
    """
    Authenticate using email or mobile_number instead of username
    """

    def authenticate(self, request, username=None, email=None, password=None, **kwargs):
        # Django sometimes sends email as username
        if email is None:
            email = email or username

        from django.db.models import Q
        try:
            user = UserModel.objects.get(Q(email__iexact=email) | Q(mobile_number=email))
        except UserModel.DoesNotExist:
            return None
        except UserModel.MultipleObjectsReturned:
            # If both match for different users (unlikely), pick the first
            user = UserModel.objects.filter(Q(email__iexact=email) | Q(mobile_number=email)).first()

        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user

        return None
