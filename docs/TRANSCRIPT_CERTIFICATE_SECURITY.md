# BMI University - Transcript & Certificate Security System

## Executive Summary

This document outlines the comprehensive security architecture implemented for the BMI University Management System's transcript and certificate generation. The system incorporates industry-leading security practices including digital signatures, QR code verification, tamper-evident features, and cryptographic integrity checks.

## Security Standards & Research Foundation

### 1. Professional Academic Document Standards

Based on research from PESC (Postsecondary Electronic Standards Council), AACRAO, and international best practices:

**Core Requirements:**
- PESC XML compliance for electronic transcript exchange
- Common Digital Layout (CDL) standards for PDF rendering
- Machine-readable metadata embedded in documents
- Standardized transcript format for interoperability

**Professional Design Standards:**
- ISO 216 A4 paper size for international compatibility
- High-resolution output (300+ DPI for print)
- Pantone color matching for official branding
- Typography hierarchy following academic conventions

### 2. Security Features Research

Based on analysis of solutions from Qryptal, Authentix, and leading certificate security providers:

#### Tier 1: Visual Security Features (Overt)
- **Complex Guilloche Patterns**: Geometric patterns that are difficult to replicate
- **Microtext**: Text readable only under magnification (0.5-1mm height)
- **Holographic Elements**: Simulated via advanced CSS/vector graphics
- **Security Borders**: Ornate borders with anti-copy patterns
- **Watermark Technology**: Multi-layer watermarks visible under different conditions

#### Tier 2: Digital Security Features (Covert)
- **QR Code Verification**: Cryptographically signed QR codes for instant validation
- **Digital Signatures**: PAdES-compliant PDF digital signatures
- **Document Fingerprinting**: SHA-256 hash of document content
- **Anti-Copy Patterns**: VOID pantograph patterns that appear on photocopies
- **Metadata Embedding**: Machine-readable XML metadata

#### Tier 3: Verification Infrastructure
- **Public Verification Portal**: No-login required verification endpoint
- **Cryptographic Chain**: End-to-end signing with institutional certificates
- **Audit Trail**: Immutable logging of all document lifecycle events
- **Revocation System**: Real-time certificate invalidation capability

## Open-Source Security Tools Selected

### 1. PDF Digital Signing: `pyHanko`
**Rationale**: Most comprehensive open-source PDF signing library
- PAdES baseline profiles B-B, B-T, B-LT, B-LTA support
- RFC 3161 timestamp server support
- LTV (Long Term Validation) enabled signatures
- ECDSA, RSA, EdDSA signature algorithms
- PKCS#11 hardware token support

### 2. QR Code Generation: `qrcode` + `Pillow`
**Rationale**: Industry standard, actively maintained
- High-capacity data encoding
- Error correction levels (L, M, Q, H)
- SVG and PNG output formats
- Custom styling options

### 3. Cryptographic Operations: `cryptography` library
**Rationale**: Python standard for cryptographic operations
- FIPS-compliant where required
- Certificate generation and management
- SHA-256 hashing for document fingerprints
- HMAC for API authentication

### 4. PDF Generation: `WeasyPrint` + `PyPDF2`
**Rationale**: Superior CSS support + PDF manipulation
- CSS3/HTML5 compliance
- Custom fonts and typography
- Digital signature field embedding
- Incremental updates for signatures

## Security Architecture

### Document Generation Flow

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Data Collection │────▶│  Content Assembly │────▶│  PDF Generation│
│  (Courses,       │     │  (Template Engine) │     │  (WeasyPrint)   │
│   Grades, etc)  │     │                  │     │                 │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                              ┌─────────────────────────────┼───────────────────────┐
                              │                             │                       │
                              ▼                             ▼                       ▼
                    ┌─────────────────┐           ┌──────────────────┐     ┌─────────────────┐
                    │  QR Code Gen    │           │  Visual Security │     │  Digital Sign  │
                    │  (Signed URL)   │           │  (Watermarks)    │     │  (PKI)          │
                    └────────┬────────┘           └────────┬─────────┘     └────────┬────────┘
                             │                             │                       │
                             └─────────────────────────────┼───────────────────────┘
                                                           ▼
                                               ┌─────────────────────┐
                                               │  Final PDF Output   │
                                               │  - Signed           │
                                               │  - QR Code          │
                                               │  - Watermarked      │
                                               │  - Encrypted Hash   │
                                               └─────────────────────┘
```

### Verification Flow

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Document       │────▶│  QR Code Scan    │────▶│  Verification    │
│  Presentation   │     │  / URL Access    │     │  API Call        │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                         │
                              ┌─────────────────────────┴───────────────────┐
                              │                                             │
                              ▼                                             ▼
                    ┌──────────────────┐                        ┌──────────────────┐
                    │  Database Lookup │                        │  Signature       │
                    │  (Document Hash) │                        │  Verification    │
                    └────────┬─────────┘                        └────────┬─────────┘
                             │                                         │
                             └─────────────────┬───────────────────────┘
                                               ▼
                                   ┌─────────────────────┐
                                   │  Verification Result│
                                   │  - Valid/Invalid    │
                                   │  - Document Details │
                                   │  - Issuer Info      │
                                   │  - Timestamp        │
                                   └─────────────────────┘
```

## Implementation Specifications

### 1. Document Security Model

Each document (Transcript/Certificate) includes:

```python
{
    "document_id": "UUID v4",
    "document_hash": "SHA-256 of canonical content",
    "signature_data": {
        "algorithm": "ECDSA-SHA256",
        "public_key_fingerprint": "SHA-1 of signing cert",
        "signature_timestamp": "RFC 3161 timestamp",
        "signature_value": "Base64-encoded signature"
    },
    "qr_data": {
        "verification_url": "https://verify.bmi.edu/doc/{id}",
        "document_hash_truncated": "First 16 chars",
        "expiry": "ISO 8601 timestamp"
    },
    "security_features": {
        "guilloche_seed": "Deterministic pattern seed",
        "microtext_content": "Institutional motto",
        "watermark_opacity": "8%",
        "anti_copy_pattern": "Enabled"
    }
}
```

### 2. PKI Infrastructure

**Certificate Hierarchy:**
```
BMI University Root CA (Self-Signed)
    └── BMI Document Signing CA (Intermediate)
            └── Document Signing Certificate (End-Entity)
```

**Key Specifications:**
- Root CA: RSA 4096-bit, SHA-384
- Signing CA: RSA 3072-bit, SHA-256
- Document Keys: ECDSA P-256, SHA-256 (performance optimized)

### 3. QR Code Specifications

**Data Format (Signed JWT-style):**
```
HEADER: {"alg":"ES256","typ":"BMI-DOC"}
PAYLOAD: {
    "doc_id": "uuid",
    "hash": "sha256_truncated",
    "iat": 1234567890,
    "iss": "BMI University",
    "exp": 1734567890
}
SIGNATURE: ECDSA signature
```

**Physical Specifications:**
- Minimum size: 30x30mm
- Error correction: Level H (30%)
- Border: 4 modules (quiet zone)
- Format: SVG for vector fidelity

### 4. Visual Security Implementation

**CSS Guilloche Pattern:**
```css
.guilloche {
    background: repeating-radial-gradient(
        circle at 0 0,
        transparent 0,
        transparent 2px,
        #1a365d 3px,
        #1a365d 4px
    ),
    repeating-linear-gradient(
        45deg,
        rgba(26, 54, 93, 0.03) 0px,
        rgba(26, 54, 93, 0.03) 1px,
        transparent 1px,
        transparent 11px
    );
}
```

**Microtext:**
- Font size: 6pt (2.1mm)
- Content: "BMI UNIVERSITY - OFFICIAL DOCUMENT - BMI.EDU"
- Repeated in border patterns

**Watermark:**
- Opacity: 5-10%
- Content: Document number + verification URL
- Diagonal orientation: -45°

## API Security

### Verification Endpoint

**Public Access (No Authentication Required):**
```
GET /api/verify/doc/{document_id}/
Response: {
    "valid": true,
    "document_type": "transcript",
    "student_name": "John Doe",
    "issue_date": "2024-01-15",
    "status": "active",
    "verification_timestamp": "2024-06-20T10:30:00Z"
}
```

**Security Measures:**
- Rate limiting: 100 requests per IP per hour
- No sensitive data exposure
- Cache-friendly for 1 hour

### Admin Endpoints

**Authentication Requirements:**
- JWT token with admin role
- Document signing key access (HSM/simulated)
- Audit logging for all operations

## Compliance & Standards

### Data Protection
- GDPR compliant (student data minimization)
- FERPA compliant (US education records)
- Encryption at rest (AES-256)
- TLS 1.3 for all transmissions

### Audit Requirements
- Immutable audit log (append-only)
- Document lifecycle tracking
- Admin action attribution
- Retention: 7 years minimum

## Deployment Architecture

### Security Considerations

1. **Signing Keys**: Stored in HSM or encrypted filesystem
2. **Certificate Rotation**: Automated annual renewal
3. **Backup Security**: Encrypted, geographically distributed
4. **Access Control**: Role-based with principle of least privilege

### Monitoring & Alerting

- Failed verification attempts logged
- Unusual generation patterns detected
- Certificate expiry alerts (30/7/1 day)
- System health metrics

## Testing & Validation

### Security Testing
- Penetration testing of verification API
- QR code cloning resistance
- Digital signature validation
- Watermark removal attempts

### Functional Testing
- Cross-platform PDF rendering
- QR code scan reliability
- Signature chain validation
- Document hash integrity

## Future Enhancements

1. **Blockchain Anchoring**: Document hashes to public blockchain
2. **Biometric Integration**: Fingerprint/document binding
3. **NFC Integration**: Embedded chip certificates
4. **AR Verification**: Augmented reality validation interface

---

**Document Version**: 1.0
**Last Updated**: 2024
**Classification**: Technical Specification
**Owner**: BMI University IT Security Team
