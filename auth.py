"""
Gmail OAuth2 Authentication Module.
Handles multi-account authentication with secure token storage.
"""

import os
import json
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build, Resource

from config import GMAIL_SCOPES, CREDENTIALS_FILE, get_account_token_path, ACCOUNTS_DIR


class GmailAuth:
    """Handles Gmail OAuth2 authentication for multiple accounts."""

    def __init__(self):
        self._services: dict[str, Resource] = {}
        self._current_account: str | None = None

    def check_credentials_file(self) -> bool:
        """Check if OAuth credentials file exists."""
        return CREDENTIALS_FILE.exists()

    def authenticate(self, email_hint: str | None = None) -> tuple[str, Resource]:
        """
        Authenticate with Gmail and return service object.

        Args:
            email_hint: Optional email to identify the account

        Returns:
            Tuple of (email, gmail_service)
        """
        if not self.check_credentials_file():
            raise FileNotFoundError(
                f"credentials.json not found at {CREDENTIALS_FILE}\n"
                "Please download it from Google Cloud Console."
            )

        creds = None
        token_path = None

        # If we have a hint, try to load existing token
        if email_hint:
            token_path = get_account_token_path(email_hint)
            if token_path.exists():
                creds = Credentials.from_authorized_user_file(
                    str(token_path), GMAIL_SCOPES
                )

        # Refresh or get new credentials
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        elif not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), GMAIL_SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Build service to get email address
        service = build("gmail", "v1", credentials=creds)
        profile = service.users().getProfile(userId="me").execute()
        email = profile["emailAddress"]

        # Save token for this account
        token_path = get_account_token_path(email)
        with open(token_path, "w") as f:
            f.write(creds.to_json())

        self._services[email] = service
        self._current_account = email

        return email, service

    def load_account(self, email: str) -> Resource:
        """Load an existing authenticated account."""
        if email in self._services:
            self._current_account = email
            return self._services[email]

        token_path = get_account_token_path(email)
        if not token_path.exists():
            raise ValueError(f"No token found for {email}")

        creds = Credentials.from_authorized_user_file(str(token_path), GMAIL_SCOPES)

        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(token_path, "w") as f:
                f.write(creds.to_json())

        service = build("gmail", "v1", credentials=creds)
        self._services[email] = service
        self._current_account = email

        return service

    def get_authenticated_accounts(self) -> list[str]:
        """Get list of authenticated account emails."""
        accounts = []
        for token_file in ACCOUNTS_DIR.glob("*.json"):
            try:
                with open(token_file) as f:
                    data = json.load(f)
                # Extract email from token file name
                name = token_file.stem
                email = name.replace("_at_", "@").replace("_", ".")
                accounts.append(email)
            except Exception:
                continue
        return accounts

    def get_current_service(self) -> Resource | None:
        """Get the current active Gmail service."""
        if self._current_account:
            return self._services.get(self._current_account)
        return None

    def get_current_account(self) -> str | None:
        """Get the current active account email."""
        return self._current_account

    def remove_account(self, email: str) -> bool:
        """Remove an authenticated account."""
        token_path = get_account_token_path(email)
        if token_path.exists():
            token_path.unlink()
            if email in self._services:
                del self._services[email]
            if self._current_account == email:
                self._current_account = None
            return True
        return False
