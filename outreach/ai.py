import google.generativeai as genai
import requests
import json
import re
from . import config

# Configure Gemini
genai.configure(api_key=config.GEMINI_API_KEY)

def get_supported_model():
    """Dynamically finds a supported model for Gemini."""
    preferred = ['models/gemini-1.5-flash', 'models/gemini-1.5-pro', 'models/gemini-pro']
    try:
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        for pref in preferred:
            if pref in models: return pref
        return models[0] if models else 'models/gemini-pro'
    except:
        return 'models/gemini-pro'

def ollama_generate(prompt, model=config.OLLAMA_MODEL):
    """Helper to call the local Ollama API."""
    url = f"{config.OLLAMA_URL}/api/generate"
    payload = {"model": model, "prompt": prompt, "stream": False}
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json().get('response', '').strip()
    except Exception as e:
        return f"Error with Ollama generation: {e}"

# --- GEMINI SPECIFIC FUNCTIONS ---
def summarize_company_gemini(extracted_text):
    prompt = f"Summarize the following company information into 3-5 concise bullet points:\n{extracted_text}"
    try:
        model = genai.GenerativeModel(get_supported_model())
        return model.generate_content(prompt).text.strip()
    except Exception as e:
        return f"Gemini Error: {e}"

def generate_email_gemini(company_summary, person_name, resume_context, profile):
    prompt = f"Context: {company_summary}\nRecipient: {person_name}\nMy Resume: {resume_context}\nRole: {profile}\nDraft a professional cold email starting with 'Hey {person_name},'. Include signature."
    try:
        model = genai.GenerativeModel(get_supported_model())
        raw = model.generate_content(prompt).text.strip()
        return parse_email_response(raw)
    except Exception as e:
        return {"subject": "Connecting", "body": f"Gemini Error: {e}"}

# --- OLLAMA SPECIFIC FUNCTIONS ---
def summarize_company_ollama(extracted_text):
    prompt = f"""
Summarize this company into 3-5 technical bullet points. 
DO NOT include any introductory text or conclusions. Just the bullet points.

Company Data:
{extracted_text}
"""
    return ollama_generate(prompt)

def generate_email_ollama(company_summary, person_name, resume_context, profile):
    prompt = f"""
Write a punchy, 3-4 sentence job application email to {person_name} for the {profile} position.

Context:
- Company: {company_summary}
- My Background: {resume_context}

STRICT INSTRUCTIONS:
1. Start with "Hey {person_name},"
2. Be concise. Max 2 short paragraphs.
3. Use the name "Arinjay Bhola" in the signature.
4. NO meta-talk. NO placeholders.
5. Provide ONLY the Subject and Body.

FORMAT:
Subject: <Curiosity-inducing subject under 6 words>
Body:
Hey {person_name},
<Content>
Best,
Arinjay Bhola
"""
    raw = ollama_generate(prompt)
    return parse_email_response(raw)

# --- COMMON DISPATCHERS ---
def summarize_company(extracted_text):
    if config.AI_PROVIDER == "OLLAMA":
        return summarize_company_ollama(extracted_text)
    return summarize_company_gemini(extracted_text)

def generate_email(company_summary, person_name, resume_context, profile="Full Stack Developer"):
    if config.AI_PROVIDER == "OLLAMA":
        return generate_email_ollama(company_summary, person_name, resume_context, profile)
    return generate_email_gemini(company_summary, person_name, resume_context, profile)

def parse_email_response(raw_output):
    """
    Extracts Subject and Body with robust fallback and deduplication logic.
    """
    # 1. Extract Subject
    subject = "Connecting"
    subject_match = re.search(r'Subject:\s*(.*)', raw_output, re.I)
    if subject_match:
        subject = subject_match.group(1).split('\n')[0].strip()
        subject = re.sub(r'\s*Body:.*', '', subject, flags=re.I).strip()

    # 2. Extract Body content
    body = raw_output
    if "Body:" in raw_output:
        body = raw_output.split("Body:", 1)[1].strip()
    elif "Hey " in raw_output:
        body = "Hey " + raw_output.split("Hey ", 1)[1].strip()

    # 3. Clean up the body
    body_lines = body.splitlines()
    # Strip any leading lines that look like headers/meta
    while body_lines and (not body_lines[0].strip() or "subject:" in body_lines[0].lower() or "body:" in body_lines[0].lower()):
        body_lines.pop(0)
    
    body = "\n".join(body_lines).strip()

    # 4. Deduplicate Greeting
    greeting = f"Hey {person_name},"
    if body.lower().count(greeting.lower()) > 1:
        # If it appears twice, keep only the first one
        parts = re.split(re.escape(greeting), body, flags=re.I)
        body = greeting + "".join(parts[1:]).strip()

    # 5. Deduplicate Signature
    signature_name = "Arinjay Bhola"
    if body.count(signature_name) > 1:
        # Keep only the first occurrence of the signature block
        sig_marker = "Best,\nArinjay Bhola"
        parts = body.split(sig_marker)
        if len(parts) > 1:
            body = parts[0].strip() + "\n\n" + sig_marker

    # 6. Final safety: Ensure signature links are present (if missing)
    if "arinjaybhola.vercel.app" not in body.lower():
        # But only if "Arinjay Bhola" isn't already followed by links or we are appending
        links = "\n\nPortfolio: https://arinjaybhola.vercel.app/\nGitHub: https://github.com/arinjayBhola"
        if signature_name in body:
            # Append links to the existing signature
            body = body.replace(signature_name, signature_name + links)
        else:
            body += f"\n\nBest,\nArinjay Bhola{links}"

    return {"subject": subject, "body": body}

def validate_email(text, person_name):
    return "hey" in text.lower()[:20] and person_name.lower() in text.lower()[:50]
