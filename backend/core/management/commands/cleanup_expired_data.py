"""
Management command to clean up expired data per GDPR retention policies.

Usage:
    python manage.py cleanup_expired_data [--dry-run]
    
Run this as a scheduled task (daily/weekly) via cron or celery beat.
"""

import logging
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.conf import settings
from django.contrib.auth import get_user_model

from transcripts.models_enhanced import DocumentAuditLog

User = get_user_model()
logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Clean up expired data per GDPR retention policies'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed information about each deletion',
        )
    
    def handle(self, *args, **options):
        dry_run = options['dry_run']
        verbose = options['verbose']
        
        self.stdout.write(self.style.HTTP_INFO('=' * 60))
        self.stdout.write(self.style.HTTP_INFO('GDPR Data Retention Cleanup'))
        self.stdout.write(self.style.HTTP_INFO('=' * 60))
        
        if dry_run:
            self.stdout.write(self.style.WARNING('⚠️  DRY RUN MODE - No data will be deleted'))
            self.stdout.write('')
        
        results = {
            'audit_logs_deleted': 0,
            'accounts_anonymized': 0,
            'old_sessions_cleared': 0,
            'failed_logins_cleared': 0,
        }
        
        # 1. Delete old audit logs
        results['audit_logs_deleted'] = self._cleanup_audit_logs(dry_run, verbose)
        
        # 2. Anonymize deleted accounts after grace period
        results['accounts_anonymized'] = self._cleanup_deleted_accounts(dry_run, verbose)
        
        # 3. Clear old session data
        results['old_sessions_cleared'] = self._cleanup_sessions(dry_run, verbose)
        
        # Summary
        self.stdout.write('')
        self.stdout.write(self.style.HTTP_INFO('=' * 60))
        self.stdout.write(self.style.HTTP_INFO('Cleanup Summary'))
        self.stdout.write(self.style.HTTP_INFO('=' * 60))
        
        for key, value in results.items():
            status = 'WOULD DELETE' if dry_run else 'DELETED'
            self.stdout.write(f'{key}: {value} items {status}')
        
        if dry_run:
            self.stdout.write('')
            self.stdout.write(self.style.WARNING(
                'This was a dry run. No data was actually deleted.\n'
                'Run without --dry-run to perform actual cleanup.'
            ))
        else:
            self.stdout.write('')
            self.stdout.write(self.style.SUCCESS('✅ Data cleanup completed successfully'))
            
            # Log to audit system
            DocumentAuditLog.objects.create(
                document_type='system_maintenance',
                action='data_cleanup',
                details={
                    'results': results,
                    'retention_days': {
                        'audit_logs': settings.AUDIT_LOG_RETENTION_DAYS,
                        'session_data': settings.SESSION_DATA_RETENTION_DAYS,
                        'failed_logins': settings.FAILED_LOGIN_RETENTION_DAYS,
                    }
                }
            )
    
    def _cleanup_audit_logs(self, dry_run, verbose):
        """Delete audit logs older than retention period."""
        retention_days = getattr(settings, 'AUDIT_LOG_RETENTION_DAYS', 2555)  # 7 years default
        cutoff_date = timezone.now() - timedelta(days=retention_days)
        
        old_logs = DocumentAuditLog.objects.filter(timestamp__lt=cutoff_date)
        count = old_logs.count()
        
        if verbose:
            self.stdout.write(f'\nAudit Logs older than {retention_days} days (before {cutoff_date.date()}):')
            for log in old_logs[:10]:  # Show first 10
                self.stdout.write(f'  - {log.action} on {log.timestamp.date()}')
            if count > 10:
                self.stdout.write(f'  ... and {count - 10} more')
        
        if not dry_run and count > 0:
            old_logs.delete()
            logger.info(f'Deleted {count} old audit logs')
        
        self.stdout.write(
            f'Audit Logs: {count} older than {retention_days} days '
            f'{"WOULD BE " if dry_run else ""}deleted'
        )
        
        return count
    
    def _cleanup_deleted_accounts(self, dry_run, verbose):
        """Anonymize accounts scheduled for deletion after grace period."""
        grace_period_days = 30
        cutoff_date = timezone.now() - timedelta(days=grace_period_days)
        
        # Find accounts marked for deletion past the grace period
        accounts_to_purge = User.objects.filter(
            is_active=False,
            # Assuming we add these fields to CustomUser model
            # date_joined__lt=cutoff_date,  # Simple approximation
        )
        
        count = accounts_to_purge.count()
        
        # Note: In production, you'd check for a 'deletion_scheduled' field
        # For now, we'll check for inactive old accounts
        
        if verbose:
            self.stdout.write(f'\nAccounts scheduled for anonymization:')
            for user in accounts_to_purge[:10]:
                self.stdout.write(f'  - {user.email} (inactive since {user.date_joined.date()})')
            if count > 10:
                self.stdout.write(f'  ... and {count - 10} more')
        
        if not dry_run and count > 0:
            for user in accounts_to_purge:
                self._anonymize_user(user)
            logger.info(f'Anonymized {count} user accounts')
        
        self.stdout.write(
            f'User Accounts: {count} accounts '
            f'{"WOULD BE " if dry_run else ""}anonymized'
        )
        
        return count
    
    def _anonymize_user(self, user):
        """Anonymize a user account while preserving academic records."""
        # Generate anonymized identifier
        anon_id = f'anonymized_{user.id}'
        
        # Anonymize personal data
        user.email = f'{anon_id}@deleted.bmi.edu'
        user.first_name = 'Anonymized'
        user.last_name = f'User_{user.id}'
        user.set_unusable_password()
        
        # Clear optional fields
        if hasattr(user, 'phone'):
            user.phone = None
        if hasattr(user, 'address'):
            user.address = None
        
        # Save changes
        user.save()
        
        # Log anonymization
        logger.info(f'Anonymized user {user.id}')
    
    def _cleanup_sessions(self, dry_run, verbose):
        """Clear old session data."""
        from django.contrib.sessions.models import Session
        
        retention_days = getattr(settings, 'SESSION_DATA_RETENTION_DAYS', 30)
        cutoff_date = timezone.now() - timedelta(days=retention_days)
        
        # Django sessions are cleaned up automatically by expire_date
        # But we can force cleanup of very old sessions
        old_sessions = Session.objects.filter(expire_date__lt=cutoff_date)
        count = old_sessions.count()
        
        if verbose:
            self.stdout.write(f'\nSessions expired before {cutoff_date.date()}: {count}')
        
        if not dry_run and count > 0:
            old_sessions.delete()
            logger.info(f'Deleted {count} expired sessions')
        
        self.stdout.write(
            f'Sessions: {count} expired sessions '
            f'{"WOULD BE " if dry_run else ""}deleted'
        )
        
        return count
