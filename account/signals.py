from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.apps import apps

User = get_user_model() #Returns the currently active User model.

from django.db import transaction

@receiver(post_save, sender=User)
# @receiver → a decorator that connects a function to a Django signal.
# post_save → signal sent after a model’s save() method is called.
# sender=User → we only want this signal to run when a User model is saved.
def create_user_profile(sender, instance, created, **kwargs): #instance → the actual User object that was just saved.
    if created:
        with transaction.atomic():
            Profile = apps.get_model('account', 'Profile')
            Profile.objects.create(user=instance) #user=instance → assigns the User object (instance) to the user field of the Profile.


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    Profile = apps.get_model('account', 'Profile')  # ✅ Lazy load
    instance.profile.save()



# Without atomic() → User may exist without a profile (incomplete data).
# With atomic() → If profile creation fails, both user and profile are rolled back (no incomplete user).
