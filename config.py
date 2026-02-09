import os
from dotenv import load_dotenv

load_dotenv()

EMAIL = os.getenv("NAUKRI_EMAIL")
PASSWORD = os.getenv("NAUKRI_PASSWORD")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
KEYWORDS = os.getenv("KEYWORDS", "Python Developer")
LOCATION = os.getenv("LOCATION", "Bangalore")
EXPERIENCE = os.getenv("EXPERIENCE", "0")
