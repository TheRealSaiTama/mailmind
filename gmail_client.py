"""
Gmail API Client Module.
Handles all Gmail operations: fetching, searching, and composing emails.
"""

import base64
import email.utils
from email.mime.text import MIMEText
from datetime import datetime
from typing import Optional
from googleapiclient.discovery import Resource


class GmailClient:
    """Client for interacting with Gmail API."""

    def __init__(self, service: Resource):
        self.service = service

    def _decode_body(self, payload: dict) -> str:
        """Recursively decode email body from payload."""
        body = ""

        if "body" in payload and payload["body"].get("data"):
            body = base64.urlsafe_b64decode(payload["body"]["data"]).decode(
                "utf-8", errors="ignore"
            )

        if "parts" in payload:
            for part in payload["parts"]:
                mime_type = part.get("mimeType", "")
                if mime_type == "text/plain":
                    if part["body"].get("data"):
                        body = base64.urlsafe_b64decode(part["body"]["data"]).decode(
                            "utf-8", errors="ignore"
                        )
                        break
                elif mime_type == "text/html" and not body:
                    if part["body"].get("data"):
                        body = base64.urlsafe_b64decode(part["body"]["data"]).decode(
                            "utf-8", errors="ignore"
                        )
                elif mime_type.startswith("multipart/"):
                    body = self._decode_body(part)
                    if body:
                        break

        return body

    def _parse_email(self, msg: dict) -> dict:
        """Parse a Gmail message into a structured dict."""
        headers = {
            h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])
        }

        # Parse date
        date_str = headers.get("date", "")
        try:
            # Handle various date formats
            parsed_date = email.utils.parsedate_to_datetime(date_str)
            date_formatted = parsed_date.strftime("%Y-%m-%d %H:%M")
        except Exception:
            date_formatted = date_str

        return {
            "id": msg["id"],
            "thread_id": msg["threadId"],
            "from": headers.get("from", "Unknown"),
            "to": headers.get("to", ""),
            "subject": headers.get("subject", "(No Subject)"),
            "date": date_formatted,
            "date_raw": date_str,
            "snippet": msg.get("snippet", ""),
            "body": self._decode_body(msg["payload"]),
            "labels": msg.get("labelIds", []),
            "is_unread": "UNREAD" in msg.get("labelIds", []),
        }

    def get_unread_emails(self, max_results: int = 20) -> list[dict]:
        """Fetch unread emails from inbox."""
        results = (
            self.service.users()
            .messages()
            .list(userId="me", q="is:unread", maxResults=max_results)
            .execute()
        )

        messages = results.get("messages", [])
        emails = []

        for msg_ref in messages:
            msg = (
                self.service.users()
                .messages()
                .get(userId="me", id=msg_ref["id"], format="full")
                .execute()
            )
            emails.append(self._parse_email(msg))

        return emails

    def get_recent_emails(self, max_results: int = 20) -> list[dict]:
        """Fetch recent emails from inbox."""
        results = (
            self.service.users()
            .messages()
            .list(userId="me", maxResults=max_results, labelIds=["INBOX"])
            .execute()
        )

        messages = results.get("messages", [])
        emails = []

        for msg_ref in messages:
            msg = (
                self.service.users()
                .messages()
                .get(userId="me", id=msg_ref["id"], format="full")
                .execute()
            )
            emails.append(self._parse_email(msg))

        return emails

    def get_email_by_id(self, email_id: str) -> dict:
        """Fetch a specific email by ID."""
        msg = (
            self.service.users()
            .messages()
            .get(userId="me", id=email_id, format="full")
            .execute()
        )
        return self._parse_email(msg)

    def search_emails(self, query: str, max_results: int = 50) -> list[dict]:
        """Search emails using Gmail search syntax."""
        results = (
            self.service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )

        messages = results.get("messages", [])
        emails = []

        for msg_ref in messages:
            msg = (
                self.service.users()
                .messages()
                .get(userId="me", id=msg_ref["id"], format="full")
                .execute()
            )
            emails.append(self._parse_email(msg))

        return emails

    def get_labels(self) -> list[dict]:
        """Get all labels/folders."""
        results = self.service.users().labels().list(userId="me").execute()
        return results.get("labels", [])

    def get_emails_by_label(self, label_id: str, max_results: int = 20) -> list[dict]:
        """Get emails with a specific label."""
        results = (
            self.service.users()
            .messages()
            .list(userId="me", labelIds=[label_id], maxResults=max_results)
            .execute()
        )

        messages = results.get("messages", [])
        emails = []

        for msg_ref in messages:
            msg = (
                self.service.users()
                .messages()
                .get(userId="me", id=msg_ref["id"], format="full")
                .execute()
            )
            emails.append(self._parse_email(msg))

        return emails

    def create_draft(
        self, to: str, subject: str, body: str, reply_to_id: Optional[str] = None
    ) -> dict:
        """Create an email draft."""
        message = MIMEText(body)
        message["to"] = to
        message["subject"] = subject

        raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

        draft_body = {"message": {"raw": raw}}

        if reply_to_id:
            # Get original message for threading
            original = (
                self.service.users()
                .messages()
                .get(
                    userId="me",
                    id=reply_to_id,
                    format="metadata",
                    metadataHeaders=["Message-ID", "References"],
                )
                .execute()
            )

            headers = {
                h["name"]: h["value"]
                for h in original.get("payload", {}).get("headers", [])
            }

            if "Message-ID" in headers:
                message["In-Reply-To"] = headers["Message-ID"]
                message["References"] = (
                    headers.get("References", "") + " " + headers["Message-ID"]
                )

            draft_body["message"]["threadId"] = original["threadId"]
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            draft_body["message"]["raw"] = raw

        draft = (
            self.service.users().drafts().create(userId="me", body=draft_body).execute()
        )

        return draft

    def mark_as_read(self, email_id: str) -> None:
        """Mark an email as read."""
        self.service.users().messages().modify(
            userId="me", id=email_id, body={"removeLabelIds": ["UNREAD"]}
        ).execute()

    def get_profile(self) -> dict:
        """Get the user's Gmail profile."""
        return self.service.users().getProfile(userId="me").execute()
