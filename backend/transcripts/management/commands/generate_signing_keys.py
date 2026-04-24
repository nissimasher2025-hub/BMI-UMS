"""
Management command to generate signing keys and certificates for document signing.

Usage:
    python manage.py generate_signing_keys [--password PASSWORD]
"""

import os
from datetime import datetime, timedelta
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.backends import default_backend
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'Generate signing keys and certificates for document security'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--password',
            type=str,
            help='Password to encrypt the private key',
            default=''
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Overwrite existing keys',
        )
    
    def handle(self, *args, **options):
        password = options['password']
        force = options['force']
        
        # Create security directory
        security_dir = settings.BASE_DIR / 'security'
        security_dir.mkdir(exist_ok=True)
        
        key_path = security_dir / 'signing_key.pem'
        cert_path = security_dir / 'signing_cert.pem'
        
        # Check if keys already exist
        if key_path.exists() and not force:
            self.stdout.write(
                self.style.WARNING(
                    f'Signing keys already exist at {key_path}\n'
                    'Use --force to overwrite.'
                )
            )
            return
        
        self.stdout.write('Generating ECDSA P-256 key pair...')
        
        # Generate ECDSA key
        private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
        public_key = private_key.public_key()
        
        # Create certificate
        university_name = getattr(settings, 'UNIVERSITY_NAME', 'BMI University')
        
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "State"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "City"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, university_name),
            x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "Document Signing Authority"),
            x509.NameAttribute(NameOID.COMMON_NAME, f"{university_name} Document CA"),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            public_key
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.utcnow()
        ).not_valid_after(
            datetime.utcnow() + timedelta(days=365*5)  # 5 years
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("bmi.edu"),
                x509.DNSName("verify.bmi.edu"),
            ]),
            critical=False
        ).add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False
            ),
            critical=True
        ).add_extension(
            x509.ExtendedKeyUsage([
                x509.ExtendedKeyUsageOID.CODE_SIGNING,
                x509.oid.ExtendedKeyUsageOID("1.3.6.1.4.1.311.10.3.12"),  # Document Signing
            ]),
            critical=False
        ).sign(private_key, hashes.SHA256(), default_backend())
        
        # Save private key
        encryption = (
            serialization.BestAvailableEncryption(password.encode())
            if password else serialization.NoEncryption()
        )
        
        with open(key_path, 'wb') as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=encryption
            ))
        
        os.chmod(key_path, 0o600)  # Restrict permissions
        
        # Save certificate
        with open(cert_path, 'wb') as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        self.stdout.write(self.style.SUCCESS(
            f'Successfully generated signing keys:\n'
            f'  Private Key: {key_path}\n'
            f'  Certificate: {cert_path}\n'
            f'  Algorithm: ECDSA P-256\n'
            f'  Valid Until: {cert.not_valid_after}\n'
            f'  Serial: {cert.serial_number}'
        ))
        
        # Update settings file reference
        self.stdout.write(self.style.NOTICE(
            '\nAdd or update these settings in your environment:\n'
            f'DOCUMENT_SIGNING_ENABLED=True\n'
            f'SIGNATURE_KEY_PATH={key_path}\n'
            f'SIGNATURE_CERT_PATH={cert_path}\n'
        ))
