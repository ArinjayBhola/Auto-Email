import time
import logging
from . import db, scraper, ai, mailer, config, sheets

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_outreach_cycle():
    """
    Main orchestration logic for the cold email outreach system.
    """
    logger.info("Starting outreach cycle from Google Sheets...")
    
    # 1. Fetch data from Google Sheets
    contacts = sheets.get_sheet_data(config.SHEET_URL)
    logger.info(f"Fetched {len(contacts)} rows from the sheet.")
    
    for row in contacts:
        if not sheets.validate_row(row):
            logger.warning(f"Skipping invalid row: {row}")
            continue
            
        email = row['contact_email']
        company_link = row['company_url']
        person_name = row['contact_name']

        # 1.5. Skip if already outreached
        if db.check_already_outreached(email):
            logger.info(f"Skipping {person_name} ({email}) - Already in database.")
            continue
            
        company_name = row.get('company_name', 'your company')
        profile = row.get('profile', 'Full Stack Developer')
        linkedin_url = row.get('linkedin_url', '')
        notes = row.get('notes', '')
        resume_context = config.RESUME_CONTEXT
        
        logger.info(f"Processing: {person_name} ({email}) at {company_link}")
        
        try:
            # 2a/b. Scrape company website
            logger.info(f"Scraping website: {company_link}...")
            extracted_text = scraper.scrape_website(company_link)
            logger.info(f"Status: Scraped {len(extracted_text)} characters.")
            
            # 2c. Summarize company using Gemini
            logger.info("Summarizing company info...")
            company_summary = ai.summarize_company(extracted_text)
            logger.info("Status: Company summarized.")
            
            # 2d. Generate personalized email using Gemini
            logger.info("Generating personalized email...")
            email_result = ai.generate_email(company_summary, person_name, resume_context, profile)
            
            email_subject = email_result.get("subject", f"Connecting with {person_name}")
            email_body = email_result.get("body")
            
            if not email_body or "Error" in email_body:
                logger.error(f"Failed to generate valid email for {person_name}. Output/Error: {email_body}")
                continue
            
            logger.info("Status: Email generated.")

            # 2e. Send the email via SMTP
            logger.info(f"Sending email to {email}...")
            if mailer.send_email(email, email_subject, email_body):
                logger.info(f"Status: Email sent successfully.")
                
                # 2f. Log the outreach success in the database
                logger.info(f"Hitting DB with fresh data for {person_name}...")
                db.log_outreach_success(person_name, email, company_name, company_link, profile, linkedin_url, notes)
                logger.info(f"Status: Database updated.")
            else:
                logger.error(f"Failed to send email to {email}.")
                
            # Rate limiting delay
            if config.RATE_LIMIT_DELAY > 0:
                logger.info(f"Waiting {config.RATE_LIMIT_DELAY}s before next contact...")
                time.sleep(config.RATE_LIMIT_DELAY)
                
        except Exception as e:
            logger.error(f"An error occurred while processing {person_name}: {e}")
            continue

    logger.info("Outreach cycle completed.")

if __name__ == "__main__":
    run_outreach_cycle()
