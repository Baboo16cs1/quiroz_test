from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from userauth.models import Profile

@receiver(user_logged_in)
def set_user_online(sender, user, request, **kwargs):
    Profile.objects.filter(user=user).update(is_online=True)

@receiver(user_logged_out)
def set_user_offline(sender, user, request, **kwargs):
    if user:
        Profile.objects.filter(user=user).update(is_online=False)