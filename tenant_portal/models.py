import secrets
import string

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import models
from django.utils import timezone

from super_admin.models import Platform


class TenantSignupRequest(models.Model):
    """Self-service marketplace application awaiting super admin review."""

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending approval'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    marketplace_name = models.CharField(max_length=100)
    subdomain = models.CharField(max_length=100, unique=True)
    country = models.CharField(max_length=100)
    currency = models.CharField(max_length=3, default='KES')
    currency_symbol = models.CharField(max_length=5, default='KES')

    admin_name = models.CharField(max_length=100)
    admin_email = models.EmailField()
    admin_phone = models.CharField(max_length=20)

    business_registration = models.CharField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)

    preferred_commission = models.DecimalField(max_digits=5, decimal_places=2, default=15)
    payment_methods = models.JSONField(default=list, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_signup_requests',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    created_tenant = models.OneToOneField(
        'tenant_management.Tenant',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='signup_request',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.marketplace_name} ({self.subdomain}) — {self.status}'

    @property
    def marketplace_url(self):
        return f'https://{self.subdomain}.bizapp.com'

    def approve(self, reviewer):
        from tenant_management.models import Tenant, TenantAdmin

        if self.status == self.STATUS_APPROVED and self.created_tenant_id:
            return self.created_tenant

        platform = Platform.get_solo()
        tenant = Tenant.objects.create(
            platform=platform,
            name=self.marketplace_name,
            subdomain=self.subdomain,
            currency=self.currency,
            currency_symbol=self.currency_symbol,
            timezone=self._timezone_for_country(),
            platform_commission=self.preferred_commission,
            payment_methods=self.payment_methods or [],
            is_active=True,
            is_approved=True,
        )

        User = get_user_model()
        username = f'tenant_admin_{self.subdomain}'
        admin_user, user_created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': self.admin_email,
                'first_name': self.admin_name.split()[0] if self.admin_name else '',
                'last_name': ' '.join(self.admin_name.split()[1:]) if self.admin_name else '',
                'is_staff': True,
            },
        )
        if not user_created and admin_user.email != self.admin_email:
            admin_user.email = self.admin_email
            admin_user.save(update_fields=['email'])

        password = None
        if user_created:
            password = self._generate_password()
            admin_user.set_password(password)
            admin_user.save(update_fields=['password'])

        TenantAdmin.objects.update_or_create(
            user=admin_user,
            defaults={
                'tenant': tenant,
                'can_approve_vendors': True,
                'can_manage_apps': True,
            },
        )

        self.status = self.STATUS_APPROVED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.created_tenant = tenant
        self.save()

        self._send_welcome_email(admin_user, password, tenant)
        return tenant

    def reject(self, reviewer, reason=''):
        self.status = self.STATUS_REJECTED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.rejection_reason = reason
        self.save()
        self._send_rejection_email(reason)

    def _timezone_for_country(self):
        mapping = {
            'Kenya': 'Africa/Nairobi',
            'Tanzania': 'Africa/Dar_es_Salaam',
            'Uganda': 'Africa/Kampala',
            'Rwanda': 'Africa/Kigali',
            'Nigeria': 'Africa/Lagos',
            'South Africa': 'Africa/Johannesburg',
        }
        return mapping.get(self.country, 'Africa/Nairobi')

    @staticmethod
    def _generate_password(length=12):
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    def _send_welcome_email(self, admin_user, password, tenant):
        subject = f'Your marketplace "{self.marketplace_name}" is approved'
        if password:
            body = (
                f'Hello {self.admin_name},\n\n'
                f'Your marketplace has been approved.\n\n'
                f'Storefront: http://127.0.0.1:8000/m/{tenant.subdomain}/\n'
                f'Tenant admin: http://127.0.0.1:8000/m/{tenant.subdomain}/admin/\n'
                f'Username: {admin_user.username}\n'
                f'Temporary password: {password}\n\n'
                f'Please change your password after first login.\n'
            )
        else:
            body = (
                f'Hello {self.admin_name},\n\n'
                f'Your marketplace "{self.marketplace_name}" has been approved.\n'
                f'Use your existing account ({admin_user.username}) to sign in.\n'
            )
        send_mail(subject, body, None, [self.admin_email], fail_silently=True)

    def _send_rejection_email(self, reason):
        subject = f'Update on your marketplace application — {self.marketplace_name}'
        body = (
            f'Hello {self.admin_name},\n\n'
            f'Unfortunately we could not approve your application at this time.\n'
        )
        if reason:
            body += f'\nReason: {reason}\n'
        body += '\nYou may contact platform support if you have questions.\n'
        send_mail(subject, body, None, [self.admin_email], fail_silently=True)

    @classmethod
    def notify_super_admin(cls, signup):
        platform = Platform.get_solo()
        User = get_user_model()
        recipients = {platform.support_email}
        recipients.update(
            User.objects.filter(is_superuser=True).exclude(email='').values_list('email', flat=True)
        )
        recipients = [e for e in recipients if e]

        subject = f'New marketplace application: {signup.marketplace_name}'
        body = (
            f'A new tenant signup is pending review.\n\n'
            f'Marketplace: {signup.marketplace_name}\n'
            f'Subdomain: {signup.subdomain}.bizapp.com\n'
            f'Country: {signup.country}\n'
            f'Admin: {signup.admin_name} <{signup.admin_email}>\n'
            f'Phone: {signup.admin_phone}\n\n'
            f'Review: http://127.0.0.1:8000/super-admin/pending-approvals/\n'
        )
        if recipients:
            send_mail(subject, body, None, recipients, fail_silently=True)
