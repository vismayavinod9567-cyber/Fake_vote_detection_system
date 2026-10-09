from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile

@receiver(post_save, sender=Profile)
def create_user_account(sender, instance, created, **kwargs):
    if created and instance.user is None:
        user = User.objects.create(
            username=instance.mobile,   # login using mobile number
            first_name=instance.full_name
        )
        instance.user = user
        instance.save()
