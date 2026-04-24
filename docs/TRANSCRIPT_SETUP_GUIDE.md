# Transcript & Certificate Security System - Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

New packages installed:
- `pyhanko` - PDF digital signing
- `pyhanko-certvalidator` - Certificate validation
- `PyPDF2` - PDF manipulation
- `qrcode` - QR code generation
- `cryptography` - Cryptographic operations
- `asn1crypto` - ASN.1 encoding

### 2. Generate Signing Keys

```bash
python manage.py generate_signing_keys --password your_secure_password
```

This creates:
- `backend/security/signing_key.pem` - Private key (ECDSA P-256)
- `backend/security/signing_cert.pem` - Self-signed certificate

**Production Note**: For production, use a proper PKI infrastructure with a trusted Certificate Authority.

### 3. Run Migrations

```bash
python manage.py makemigrations transcripts
python manage.py migrate
```

### 4. Environment Configuration

Add to your `.env` file:

```env
# Document Security
DOCUMENT_SIGNING_ENABLED=True
SIGNATURE_KEY_PATH=/path/to/signing_key.pem
SIGNATURE_CERT_PATH=/path/to/signing_cert.pem
SIGNATURE_KEY_PASSWORD=your_secure_password

# University Information
UNIVERSITY_NAME="BMI University"
UNIVERSITY_ADDRESS="123 University Ave, City, Country"
UNIVERSITY_WEBSITE="https://bmi.edu"
VERIFICATION_BASE_URL="https://verify.bmi.edu"

# QR Code Settings
QR_CODE_ENABLED=True
QR_CODE_VERSION=10
QR_CODE_ERROR_CORRECTION=H

# Security Features
WATERMARK_ENABLED=True
WATERMARK_OPACITY=0.08
GUILLOCHE_ENABLED=True
MICROTEXT_ENABLED=True
```

### 5. Add Your Logo

Place your university logo at:
```
backend/static/images/university_logo.png
```

The logo will appear on all generated transcripts and certificates.

## API Endpoints

### Admin Endpoints (Authentication Required)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/transcripts/transcripts/` | GET | List all transcripts |
| `/api/transcripts/transcripts/generate/` | POST | Generate new transcript |
| `/api/transcripts/certificates/` | GET | List all certificates |
| `/api/transcripts/certificates/generate/` | POST | Generate new certificate |

### Public Verification Endpoints (No Authentication)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/transcripts/verify/<uuid>/` | GET | Verify document by UUID |
| `/api/transcripts/verify/qr/` | POST | Verify from QR code data |
| `/api/transcripts/verify/hash/` | POST | Verify with hash check |
| `/api/transcripts/verify/bulk/` | POST | Bulk verify multiple documents |

## Generating Documents

### Transcript Generation

```bash
POST /api/transcripts/transcripts/generate/
{
    "student_id": "STU001",
    "academic_year": "2024-2025",
    "semester": "Fall"
}
```

Response includes:
- `document_uuid` - For verification
- `document_hash` - Content fingerprint
- `qr_code_data` - Embedded verification data
- `pdf_file` - Generated PDF URL

### Certificate Generation

```bash
POST /api/transcripts/certificates/generate/
{
    "student_id": "STU001",
    "certificate_type": "degree",
    "title": "Bachelor of Science in Computer Science",
    "description": "Awarded for successful completion...",
    "issue_date": "2024-06-15",
    "include_qr_code": true,
    "include_signature": true
}
```

## Verifying Documents

### By UUID (Public)

```bash
GET /api/transcripts/verify/a1b2c3d4-e5f6-7890-abcd-ef1234567890/
```

Response:
```json
{
    "valid": true,
    "document": {
        "type": "transcript",
        "uuid": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "student_name": "John Doe",
        "student_id": "STU001",
        "status": "verified",
        "digitally_signed": true,
        "verification_count": 5
    }
}
```

### By QR Code

```bash
POST /api/transcripts/verify/qr/
{
    "qr_data": "{\"v\":\"1.0\",\"u\":\"https://verify.bmi.edu/...\"}"
}
```

## Security Features

Each generated document includes:

1. **QR Code Verification** - Scannable QR code linking to verification endpoint
2. **Digital Signature** - PAdES-compliant PDF signature using ECDSA P-256
3. **Document Hash** - SHA-256 fingerprint of document content
4. **Visual Watermark** - Semi-transparent university name watermark
5. **Guilloche Patterns** - Complex geometric patterns (difficult to replicate)
6. **Microtext** - Tiny text visible only under magnification
7. **Security Borders** - Anti-copy border patterns
8. **Revocation Support** - Documents can be revoked with reason
9. **Audit Logging** - All operations logged with timestamps
10. **Verification Tracking** - Count of verification attempts

## Admin Interface

Access the enhanced admin interface at `/admin/`:

- **Transcripts** - View with security fields expanded
- **Certificates** - Manage with verification URLs
- **Audit Logs** - Track all document operations
- **Verification Attempts** - Monitor verification patterns
- **Document Templates** - Customize PDF layouts
- **PKI Certificates** - Manage signing certificates

## Testing

### Run Tests

```bash
python manage.py test transcripts
```

### Manual Testing

1. Generate a transcript via API
2. Download the PDF
3. Scan the QR code with your phone
4. Verify at the public endpoint
5. Check audit logs in admin

## Troubleshooting

### PDF Generation Fails

Check WeasyPrint dependencies:
```bash
# Ubuntu/Debian
sudo apt-get install weasyprint-dependencies

# Or install individually
sudo apt-get install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0
```

### Digital Signing Fails

Verify key permissions:
```bash
chmod 600 backend/security/signing_key.pem
```

Check key format:
```bash
openssl ec -in backend/security/signing_key.pem -text -noout
```

### QR Code Not Scanning

Increase QR code size in settings:
```python
QR_CODE_VERSION = 15  # Higher = more capacity
QR_CODE_BOX_SIZE = 8  # Larger pixels
```

## Production Deployment

### 1. Use Proper SSL/TLS

```env
VERIFICATION_BASE_URL=https://verify.bmi.edu
```

### 2. Secure Key Storage

Use a Hardware Security Module (HSM) or key management service:
- AWS KMS
- Azure Key Vault
- HashiCorp Vault

### 3. Rate Limiting

Already configured - 100 requests/hour per IP for verification endpoints.

### 4. Monitoring

Monitor these metrics:
- Document generation rate
- Verification attempt patterns
- Failed verifications
- Certificate expiry dates

### 5. Backup

Regularly backup:
- Signing keys (encrypted)
- Document audit logs
- Generated PDFs

## Customization

### Custom Templates

Create custom templates in admin:
1. Go to `/admin/transcripts/documenttemplate/`
2. Create new template with HTML/CSS
3. Set as default for certificate type

### Custom Watermark

```env
WATERMARK_TEXT="YOUR CUSTOM TEXT"
WATERMARK_OPACITY=0.1
```

### Custom Colors

Edit templates to match university colors:
- Primary: `#1a365d` (navy blue)
- Accent: `#c9a227` (gold)

## Support

For issues or questions:
1. Check security documentation: `docs/TRANSCRIPT_CERTIFICATE_SECURITY.md`
2. Review audit logs in admin
3. Verify key and certificate validity
