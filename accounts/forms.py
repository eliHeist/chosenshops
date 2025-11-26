from django import forms
from django.contrib.auth import get_user_model, forms as auth_forms
from django.contrib.auth.models import Permission

from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.conf import settings

from authc.permissions.groups import GROUPED_PERMISSIONS

User = get_user_model()

class PasswordResetForm(auth_forms.PasswordResetForm):
    pass


class CustomPasswordResetForm(auth_forms.PasswordResetForm):
    def save(self, request=None, custom_message=None, domain="app.terekaonline.com", reset_type="reset", **kwargs):
        protocol = "http"
        if settings.DEBUG:
            domain = "localhost:8000"
            protocol = "http"
        if request:
            domain = get_current_site(request).domain
            if request.is_secure():
                protocol = "https"
            
        email = self.cleaned_data["email"]
        for user in self.get_users(email):
            context = {
                'email': user.email,
                'domain': domain,
                'site_name': 'DotScholar',
                'uid': urlsafe_base64_encode(force_bytes(str(user.pk))),
                'user': user,
                'token': default_token_generator.make_token(user),
                'protocol': protocol,
                'custom_message': custom_message,  # 👈 my custom context
                'reset_type': "reset"
            }

            subject = "Password Reset on DotScholar" if reset_type == "reset" else "Set up your DotScholar password"
            body = render_to_string('registration/password_reset_email_message.html', context)
            html_email = render_to_string('registration/password_reset_email.html', context)

            email_message = EmailMultiAlternatives(subject, body, kwargs.get('from_email'), [user.email])
            email_message.attach_alternative(html_email, "text/html")
            email_message.send()


class UserPermissionsForm(forms.Form):
    def __init__(self, *args, **kwargs):
        self.user_instance = kwargs.pop('user_instance', None)
        super().__init__(*args, **kwargs)

        all_codenames = []
        for group in GROUPED_PERMISSIONS:
            all_codenames.extend([perm.split('.')[1] for perm in group["permissions"]])

        # Fetch all matching Permission objects
        perms_qs = Permission.objects.filter(codename__in=all_codenames).select_related('content_type')
        perms_map = {f"{p.content_type.app_label}.{p.codename}": p for p in perms_qs}

        # Build grouped structure for the template
        self.grouped_permissions = []
        for group in GROUPED_PERMISSIONS:
            items = []
            for perm_code in group["permissions"]:
                perm = perms_map.get(perm_code)
                if perm:
                    items.append(perm)
            self.grouped_permissions.append({
                "title": group["title"],
                "permissions": items,
            })

        self.fields['permissions'] = forms.ModelMultipleChoiceField(
            queryset=perms_qs,
            widget=forms.CheckboxSelectMultiple,
            required=False,
        )

        if self.user_instance:
            self.initial['permissions'] = self.user_instance.user_permissions.all()

    def save(self):
        if self.user_instance:
            self.user_instance.user_permissions.set(self.cleaned_data['permissions'])

