"""
Configuration and environment management for the Email Agent.
"""

import os
import json
import keyring
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent
ACCOUNTS_DIR = BASE_DIR / "accounts"
EXPORTS_DIR = BASE_DIR / "exports"
CREDENTIALS_FILE = BASE_DIR / "credentials.json"

# Ensure directories exist
ACCOUNTS_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)

# Gmail API Scopes
GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.modify",
]

# Keyring service name
KEYRING_SERVICE = "email-agent"


def get_groq_api_key() -> str | None:
    """Get Groq API key from keyring or environment."""
    # Try keyring first
    key = keyring.get_password(KEYRING_SERVICE, "groq_api_key")
    if key:
        return key
    # Fall back to environment
    return os.getenv("GROQ_API_KEY")


def set_groq_api_key(key: str) -> None:
    """Store Groq API key securely in keyring."""
    keyring.set_password(KEYRING_SERVICE, "groq_api_key", key)


def get_accounts() -> list[dict]:
    """Get list of configured Gmail accounts."""
    accounts = []
    for token_file in ACCOUNTS_DIR.glob("*.json"):
        account_name = token_file.stem
        accounts.append(
            {
                "name": account_name,
                "token_file": str(token_file),
            }
        )
    return accounts


def get_account_token_path(email: str) -> Path:
    """Get token file path for an account."""
    safe_name = email.replace("@", "_at_").replace(".", "_")
    return ACCOUNTS_DIR / f"{safe_name}.json"
