import re
from typing import Dict

def analyze_resume_content(resume_text: str) -> Dict:
    """
    Secure Resume Analysis Service
    - Extracts basic metrics like word count, email presence, etc.
    - Can be expanded with ML/NLP models later.
    """

    if not resume_text or not isinstance(resume_text, str):
        return {"error": "Invalid resume text"}

    # Basic secure parsing
    word_count = len(resume_text.split())
    email_present = bool(re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}", resume_text))

    # Example scoring logic
    score = 50
    if word_count > 300:
        score += 20
    if email_present:
        score += 10

    return {
        "word_count": word_count,
        "email_present": email_present,
        "score": min(score, 100)
    }
