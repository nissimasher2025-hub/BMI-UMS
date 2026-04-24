#!/usr/bin/env python
"""Automated makemigrations with default values for all fields."""

import subprocess
import sys

def run_makemigrations():
    """Run makemigrations with automatic responses."""
    
    # Define automatic responses for different prompts
    responses = {
        # All rename questions -> NO
        'renamed': 'n\n',
        
        # Select option 1 for defaults
        'Select an option': '1\n',
        
        # Default values for different field types
        "Please enter the default value": {
            "day_of_week": "'monday'\n",
            "start_time": "'09:00'\n",
            "title": "'Exam'\n",
            "name": "'Unknown'\n",
            "code": "'CODE'\n",
            "description": "''\n",
            "room": "'TBD'\n",
            "location": "'TBD'\n",
            "semester": "'Fall'\n",
            "academic_year": "'2024-2025'\n",
            "status": "'draft'\n",
            "category": "'general'\n",
            "type": "'regular'\n",
            "level": "'beginner'\n",
            "grade": "'C'\n",
            "letter_grade": "'C'\n",
            "remarks": "''\n",
            "notes": "''\n",
            "reference": "''\n",
            "transaction_id": "''\n",
            "reference_number": "''\n",
            "invoice_number": "''\n",
            "payment_method": "'cash'\n",
            "fine_type": "'late'\n",
            "borrow_status": "'available'\n",
            "isbn": "''\n",
            "publisher": "''\n",
            "author": "''\n",
            "edition": "''\n",
            "department": "''\n",
            "position": "'staff'\n",
            "employment_type": "'full_time'\n",
            "relationship": "'other'\n",
            "contact_type": "'other'\n",
            "document_type": "'other'\n",
            "file_path": "''\n",
            "file_name": "''\n",
            "mime_type": "'application/pdf'\n",
            "checksum": "''\n",
            "format": "'pdf'\n",
            "priority": "'medium'\n",
            "visibility": "'private'\n",
            "source_ip": "'127.0.0.1'\n",
            "user_agent": "''\n",
            "session_key": "''\n",
            "token": "''\n",
            "verification_code": "''\n",
            "qr_code_data": "''\n",
            "signature_image": "''\n",
            "watermark_text": "''\n",
            "template_name": "'default'\n",
            "language": "'en'\n",
            "currency": "'USD'\n",
            "country": "'Zambia'\n",
            "city": "''\n",
            "postal_code": "''\n",
            "address_line1": "''\n",
            "address_line2": "''\n",
            "phone": "''\n",
            "mobile": "''\n",
            "emergency_contact": "''\n",
            "emergency_phone": "''\n",
            "blood_group": "'unknown'\n",
            "religion": "''\n",
            "nationality": "''\n",
            "citizenship": "''\n",
            "passport_number": "''\n",
            "national_id": "''\n",
            "driving_license": "''\n",
            "tin_number": "''\n",
            "social_security": "''\n",
            "insurance_number": "''\n",
            "bank_name": "''\n",
            "bank_account": "''\n",
            "bank_branch": "''\n",
            "swift_code": "''\n",
            "iban": "''\n",
            "routing_number": "''\n",
        }
    }
    
    # Start makemigrations process
    process = subprocess.Popen(
        [sys.executable, 'manage.py', 'makemigrations', 'core', 'transcripts', 'courses_exams', 'finance', 'library', 'students'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    
    output_lines = []
    
    try:
        while True:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
            
            if line:
                output_lines.append(line)
                print(line, end='')
                
                # Check what type of prompt this is
                if 'renamed' in line.lower():
                    process.stdin.write('n\n')
                    process.stdin.flush()
                    print('(Auto-responded: n)')
                    
                elif 'Select an option' in line:
                    process.stdin.write('1\n')
                    process.stdin.flush()
                    print('(Auto-responded: 1)')
                    
                elif 'Please enter the default value' in line:
                    # Try to find field name from previous lines
                    field_name = None
                    for prev_line in reversed(output_lines[-5:]):
                        if "field '" in prev_line.lower():
                            # Extract field name
                            parts = prev_line.split("'")
                            if len(parts) >= 2:
                                field_name = parts[1]
                                break
                    
                    # Determine appropriate default
                    if field_name:
                        default = responses["Please enter the default value"].get(field_name, "''\n")
                    else:
                        default = "''\n"
                    
                    process.stdin.write(default)
                    process.stdin.flush()
                    print(f'(Auto-responded: {default.strip()})')
    
    except Exception as e:
        print(f"Error: {e}")
        process.kill()
    
    # Get remaining output
    stdout, stderr = process.communicate()
    if stdout:
        print(stdout)
    if stderr:
        print(stderr, file=sys.stderr)
    
    return process.returncode

if __name__ == '__main__':
    sys.exit(run_makemigrations())
