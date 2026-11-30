from django.contrib.auth import get_user_model
from .models import Profile
def ensure_profile(user):
    profile,_=Profile.objects.get_or_create(user=user)
    return profile
def students():
    return get_user_model().objects.filter(profile__role="student")
def instructors():
    return get_user_model().objects.filter(profile__role="instructor")
