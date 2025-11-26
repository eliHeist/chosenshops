from django.db import models
from django.core.mail import send_mail
from django.contrib.auth.models import (
    BaseUserManager,
    AbstractBaseUser,
    PermissionsMixin,
)
from django.utils.translation import gettext_lazy as _


# Create your models here.
class UserManager(BaseUserManager):
    """Class to manage the creation of user objects"""
    
    def make_random_password(self, length=16):
        """Generates a random password of given length using allowed characters"""
        # define the allowed characters including all leters, digits, and some special characters
        allowed_chars = (
            'abcdefghijklmnopqrstuvwxyz'
            'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
            '0123456789'
            '!@#$%^&*()-_=+[]{}|;:,.<>?'
        )
        # use random.choice to select characters from the allowed set and join them to form a password of the specified length
        import random
        return ''.join(random.choice(allowed_chars) for _ in range(length))
        
    def get_queryset(self):
        """Returns the queryset of users"""
        return super().get_queryset().filter(is_active=True)

    def create_user(self, email, password, username=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')

        user = self.model(email=self.normalize_email(email), username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, username=None):
        user = self.create_user(email, password=password, username=username)
        user.is_admin=True
        user.is_superuser=True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(max_length=25, null=True, blank=True)
    last_name = models.CharField(max_length=25, null=True, blank=True)
    username = models.CharField(max_length=25, unique=True, null=True, blank=True)
    email = models.EmailField(verbose_name='Email address', max_length=255, unique=True)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    USERNAME_FIELD = 'email'
    # REQUIRED_FIELDS = ['email']

    objects = UserManager()
    
    class Meta:
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        
    def __str__(self):
        return self.username or self.email

    def disable(self, using=None, keep_parents=False):
        self.is_active ^= True
        self.save()

    def get_full_name(self):
        full_name = f"{self.first_name} {self.last_name}"
        return full_name.strip()

    def get_short_name(self):
        return self.first_name

    def email_user(self, subject, message, from_email=None, **kwargs):
        """Send an email to this user."""
        send_mail(subject, message, from_email, [self.email], **kwargs)

    def get_initials(self):
        """Returns the initials of the user"""
        initials = ""
        if self.first_name:
            initials += self.first_name[0].upper()
        if self.last_name:
            initials += self.last_name[0].upper()
        if not initials and self.username:
            initials = self.username[:1].upper()
        if not initials and self.email:
            initials = self.email[:1].upper()
        return initials

    @property
    def is_staff(self):
        "Is the user a member of staff?"
        return self.is_admin
    
