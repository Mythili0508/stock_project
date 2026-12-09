import os

from dotenv import load_dotenv

load_dotenv()

MANAGER_EMAIL = os.getenv("MANAGER_EMAIL", "")
MANAGER_PHONE = os.getenv("MANAGER_PHONE", "")
