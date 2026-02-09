import psycopg2
from psycopg2.extras import RealDictCursor
from . import config

def get_connection():
    """Establishes and returns a connection to the PostgreSQL database."""
    if config.DATABASE_URL:
        return psycopg2.connect(config.DATABASE_URL)
    
    return psycopg2.connect(
        dbname=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        host=config.DB_HOST,
        port=config.DB_PORT
    )

from datetime import datetime, timedelta

def log_outreach_success(contact_name, contact_email, company_name, company_url, role_targeted, linkedin_url="", notes=""):
    """
    Logs a successful outreach attempt into the existing 'outreach' table.
    Maps fields to match the provided PostgreSQL/PgTable schema.
    """
    # Calculate follow-up date (e.g., 5 days from now)
    sent_at = datetime.now()
    follow_up_due_at = sent_at + timedelta(days=5)

    insert_query = """
    INSERT INTO outreach (
        "userId", company_name, company_link, role_targeted, 
        person_name, person_role, contact_method, email_address, 
        linkedin_profile_url, status, follow_up_due_at, message_type, notes
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
    """
    
    # We use some default values for Enums - User may need to adjust these strings
    # based on their exact roleInternalEnum and statusEnum values.
    user_id = config.USER_ID
    person_role = "OTHER" # Placeholder for roleInternalEnum
    contact_method = "EMAIL" # Placeholder for contactMethodEnum
    status = "SENT" # Placeholder for statusEnum
    message_type = "COLD" # Placeholder for messageTypeEnum

    # Clean up notes
    final_notes = f"AI Outreach: {notes}" if notes else "AI Outreach"

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(insert_query, (
                user_id, company_name, company_url, role_targeted,
                contact_name, person_role, contact_method, contact_email,
                linkedin_url, status, follow_up_due_at, message_type, final_notes
            ))
            conn.commit()
    finally:
        conn.close()

def check_already_outreached(email):
    """
    Checks if an email address already exists in the 'outreach' table.
    Used for deduplication.
    """
    query = 'SELECT 1 FROM outreach WHERE email_address = %s LIMIT 1;'
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, (email,))
            return cur.fetchone() is not None
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Error checking email existence: {e}")
        return False
    finally:
        conn.close()
