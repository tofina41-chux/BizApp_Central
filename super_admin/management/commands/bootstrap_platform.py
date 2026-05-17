from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from super_admin.models import Platform, SuperAdmin
from tenant_management.models import Tenant


class Command(BaseCommand):
    help = 'Initialize platform settings, default Kenya tenant, and super admin profiles.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            default='ett',
            help='Django user to grant SuperAdmin profile (must exist).',
        )

    def handle(self, *args, **options):
        platform = Platform.get_solo()
        self.stdout.write(self.style.SUCCESS(f'Platform: {platform.name}'))

        tenant, created = Tenant.objects.get_or_create(
            subdomain='kenya',
            defaults={
                'platform': platform,
                'name': 'BizApp Central Kenya',
                'currency': 'KES',
                'currency_symbol': 'KES',
                'timezone': 'Africa/Nairobi',
                'payment_methods': ['mpesa'],
                'platform_commission': platform.global_commission_default,
                'is_active': True,
                'is_approved': True,
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created tenant: {tenant.name}'))
        else:
            self.stdout.write(f'Tenant already exists: {tenant.name}')

        User = get_user_model()
        for username in (options['username'],):
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'User "{username}" not found — skip SuperAdmin link'))
                continue
            profile, was_created = SuperAdmin.objects.get_or_create(
                user=user,
                defaults={'platform': platform},
            )
            if was_created:
                self.stdout.write(self.style.SUCCESS(f'SuperAdmin profile linked to {username}'))
            else:
                self.stdout.write(f'SuperAdmin profile already exists for {username}')

        self.stdout.write('')
        self.stdout.write('Super Admin dashboard: http://127.0.0.1:8000/super-admin/')
        self.stdout.write(f'Kenya tenant URL (future): {tenant.full_url}')
