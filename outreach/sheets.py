import requests
import csv
import io
import re
from . import config

def get_sheet_data(sheet_url):
    """
    Fetches data from a Google Sheet URL.
    Handles both sheets with headers and without.
    """
    if not sheet_url:
        print("No SHEET_URL provided in configuration.")
        return []

    try:
        # Convert sharing URL to CSV export URL
        csv_url = re.sub(r'/edit.*', '/export?format=csv', sheet_url)
        if '/export?format=csv' not in csv_url:
            csv_url += '/export?format=csv'

        response = requests.get(csv_url)
        response.raise_for_status()
        
        content = response.content.decode('utf-8')
        lines = content.splitlines()
        if not lines:
            return []

        # Parse with standard csv reader first to check for headers
        raw_reader = csv.reader(io.StringIO(content))
        rows = list(raw_reader)
        if not rows:
            return []

        if not rows[0]:
            return []

        first_row = [cell.strip().lower() for cell in rows[0]]
        
        # Heuristic: Check if first row contains keywords
        keywords = ['url', 'email', 'name', 'contact', 'company', 'profile']
        has_headers = any(any(kw in cell for kw in keywords) for cell in first_row)
        
        data = []
        if has_headers:
            # Use DictReader
            reader = csv.DictReader(io.StringIO(content))
            for row in reader:
                norm_row = {k.lower().replace(' ', '_').strip(): v for k, v in row.items() if k}
                # Map to standard keys
                final_row = {
                    'company_name': norm_row.get('name', norm_row.get('company_name', 'Company')),
                    'company_url': norm_row.get('url', norm_row.get('company_url', '')),
                    'contact_name': norm_row.get('contact_name', norm_row.get('person', '')),
                    'contact_email': norm_row.get('email', norm_row.get('contact_email', '')),
                    'profile': norm_row.get('profile', norm_row.get('role', 'Full Stack Developer')),
                    'linkedin_url': norm_row.get('linkdein', norm_row.get('linkedin', '')),
                    'notes': norm_row.get('notes', norm_row.get('comment', ''))
                }
                data.append(final_row)
        else:
            # Positional mapping based on user's image:
            # [Company Name, URL, Contact Name, Email, Profile, LinkedIn]
            for row in rows:
                if len(row) < 4: continue # Basic check
                
                clean_row = [c.strip() for c in row if c.strip()]
                if not clean_row: continue
                
                # Check if this looks like a header row and skip if so
                if "name" in row[0].lower() and "url" in row[1].lower():
                    continue

                data.append({
                    'company_name': row[0].strip(),
                    'company_url': row[1].strip(),
                    'contact_name': row[2].strip() if len(row) > 2 else 'Contact',
                    'contact_email': row[3].strip() if len(row) > 3 else '',
                    'profile': row[4].strip() if len(row) > 4 else 'Full Stack Developer',
                    'linkedin_url': row[5].strip() if len(row) > 5 else '',
                    'notes': '' # Positional doesn't have a stable notes yet unless we add it
                })
            
        return data
            
        return data
        
    except Exception as e:
        print(f"Error fetching Google Sheet data: {e}")
        return []

def validate_row(row):
    """
    Checks if the row has the necessary fields.
    """
    url = row.get('company_url', '')
    email = row.get('contact_email', '')
    
    # Simple check: URL should start with http, Email should have @
    return url.startswith('http') and '@' in email
