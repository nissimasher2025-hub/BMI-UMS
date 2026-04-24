# Logo Setup Guide for BMI University Documents

## Overview

The system supports two logo variants to ensure optimal visibility across different backgrounds:
- **Dark Background Logo**: For dark themed displays, digital screens, dark mode
- **Light Background Logo**: For printed documents, watermarks, light backgrounds

## Logo URLs Provided

Based on the ImgBB links provided:

| Variant | ImgBB URL | Likely Direct URL |
|---------|-----------|-------------------|
| Dark Background | https://ibb.co/SwCc8rCk | `https://i.ibb.co/SwCc8rCk/bitmap.png` |
| Light Background | https://ibb.co/MDVDNghP | `https://i.ibb.co/MDVDNghP/BMI.png` |

## Setup Instructions

### Option 1: Use Direct ImgBB URLs (Quick Setup)

Add to your `.env` file:

```env
# Logo URLs from ImgBB (replace with actual direct URLs from the "Direct links" section)
UNIVERSITY_LOGO_DARK_URL=https://i.ibb.co/SwCc8rCk/bitmap.png
UNIVERSITY_LOGO_LIGHT_URL=https://i.ibb.co/MDVDNghP/BMI.png
```

**To get exact URLs**:
1. Open each ImgBB link
2. Click on "Direct links" section
3. Copy the URL under "Image link"
4. Paste into your `.env` file

### Option 2: Download and Host Locally (Recommended for Production)

For better control and reliability:

```bash
# 1. Download the logos
cd backend/static/images/
curl -o logo_dark.png "YOUR_IMGBB_DIRECT_URL_DARK"
curl -o logo_light.png "YOUR_IMGBB_DIRECT_URL_LIGHT"

# 2. Update settings to use local files
```

Update `.env`:
```env
UNIVERSITY_LOGO_DARK_URL=/static/images/logo_dark.png
UNIVERSITY_LOGO_LIGHT_URL=/static/images/logo_light.png
```

### Option 3: Use Cloud Storage (AWS S3, Azure Blob, etc.)

For high-traffic production:

```env
UNIVERSITY_LOGO_DARK_URL=https://your-cdn.com/bmi/logo_dark.png
UNIVERSITY_LOGO_LIGHT_URL=https://your-cdn.com/bmi/logo_light.png
```

## Logo Usage in Templates

### Transcript Template

**Header Logo** (Light background):
- Uses `logo_dark_url` - the dark-colored logo suitable for white/light backgrounds

**Watermark Logo** (Light background, subtle):
- Uses `logo_light_url` - appears at 3% opacity as a background watermark

### Certificate Template

**Header Logo**:
- Uses `logo_dark_url` as primary
- Falls back to `logo_light_url` if dark not available
- Fallback to text if no logos configured

## Logo Format Recommendations

### For Best Results:

| Aspect | Recommendation |
|--------|----------------|
| Format | PNG with transparency (preferred) or SVG |
| Resolution | Minimum 300x300px for documents |
| Color Mode | RGB for digital, CMYK for print (if separate versions) |
| File Size | Keep under 500KB for fast PDF generation |
| Transparency | Yes, for flexible background placement |

### Logo Design Guidelines:

**Dark Background Logo** (`logo_dark`):
- Light colored (white, light gray, gold)
- High contrast against dark backgrounds
- Use for: Digital displays, dark mode, certificates with dark borders

**Light Background Logo** (`logo_light`):
- Dark colored (navy, black, dark blue)
- High contrast against white/light backgrounds
- Use for: Printed documents, watermarks, transcripts

## Testing Logo Integration

### 1. Test Logo URLs

```python
# In Django shell
from django.conf import settings
print("Dark URL:", settings.UNIVERSITY_LOGO_DARK_URL)
print("Light URL:", settings.UNIVERSITY_LOGO_LIGHT_URL)
```

### 2. Generate Test Transcript

```bash
# Generate a transcript and check if logo appears
# View the generated PDF
```

### 3. Verify Logo Rendering

Check that:
- [ ] Logo appears in header
- [ ] Logo watermark is subtle but visible
- [ ] Logo maintains aspect ratio
- [ ] No broken image icons
- [ ] Print quality is acceptable

## Troubleshooting

### Logo Not Appearing

1. Check URL is accessible:
   ```bash
   curl -I https://your-logo-url.png
   ```

2. Verify settings loaded:
   ```python
   from django.conf import settings
   print(settings.UNIVERSITY_LOGO_DARK_URL)
   ```

3. Check template context (add logging):
   ```python
   # In security_services.py
   print(f"Logo URLs: dark={logo_dark_url}, light={logo_light_url}")
   ```

### Logo Too Large/Small

Adjust in template CSS:
```css
.university-logo img {
    max-width: 100px;  /* Adjust as needed */
    max-height: 100px; /* Adjust as needed */
}
```

### Logo Not Printing

Add print-specific CSS:
```css
@media print {
    .university-logo img {
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
    }
}
```

## Alternative: Inline Base64 Logos

For completely self-contained PDFs (no external dependencies):

```python
import base64

# Convert logo to base64
def get_logo_base64(image_path):
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

# In template
# <img src="data:image/png;base64,{{ logo_base64 }}" />
```

## Security Considerations

1. **Logo Tampering**: The logo is NOT part of the digital signature. Documents can be verified even if the logo is removed.

2. **External URL Risks**: Using external URLs (like ImgBB) means:
   - PDF generation depends on external service availability
   - Privacy: ImgBB may track requests
   - Reliability: URLs may change or expire

3. **Recommendation**: For production, download logos and serve from your own CDN or static files.

## Customization

### Change Logo Size

Edit template:
```html
<!-- In secure_transcript_template.html -->
<div class="university-logo">
    <img src="{{ logo_dark_url }}" style="max-height: 120px;" />
</div>
```

### Use Different Logos per Document Type

```python
# In security_services.py
certificate_logos = {
    'degree': settings.UNIVERSITY_LOGO_DARK_URL,
    'completion': settings.UNIVERSITY_LOGO_LIGHT_URL,
}
```

### Add Logo to Email Notifications

```html
<!-- In email templates -->
<img src="{{ university_logo_url }}" alt="BMI University" style="max-width: 200px;" />
```

## Next Steps

1. **Verify Direct URLs**: Get exact URLs from ImgBB "Direct links" section
2. **Update `.env` file**: Add the correct URLs
3. **Test generation**: Create test transcript and certificate
4. **Review PDF output**: Ensure logos render correctly
5. **Production setup**: Consider downloading and hosting locally

## Support

If logo doesn't appear:
1. Check browser can load the URL directly
2. Verify WeasyPrint can access external URLs (network access)
3. Try base64 encoding for self-contained PDFs
4. Check error logs during PDF generation
