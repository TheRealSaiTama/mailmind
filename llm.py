"""
Groq LLM Integration Module.
Handles all AI-powered email analysis features.
"""

import json
from typing import Generator
from groq import Groq

from config import get_groq_api_key


class EmailLLM:
    """LLM-powered email analysis using Groq."""

    MODEL = "openai/gpt-oss-120b"  # Powerful reasoning model on Groq

    SYSTEM_PROMPTS = {
        "summarize": """You are an expert Email Summarization Agent.

Your job is to analyze emails and provide:
1. A concise summary (2-3 sentences)
2. Key points extracted from the email
3. Action items (who should do what)
4. Deadlines mentioned
5. Urgency classification: Low, Medium, or High

Return ONLY valid JSON with this exact schema:
{
    "summary": "string",
    "key_points": ["string"],
    "action_items": [{"assignee": "string", "task": "string"}],
    "deadlines": [{"date": "string", "description": "string"}],
    "urgency": "Low|Medium|High",
    "category": "string"
}""",
        "priority": """You are an Email Priority Detection Agent.

Analyze the email and determine its priority based on:
- Sender importance
- Time sensitivity
- Keywords indicating urgency
- Business impact
- Required response time

Return ONLY valid JSON:
{
    "priority_score": 1-10,
    "priority_level": "Critical|High|Medium|Low",
    "reasoning": "string",
    "needs_immediate_attention": boolean,
    "suggested_response_time": "string"
}""",
        "actions": """You are an Action Item Extraction Agent.

Extract ALL action items from the email including:
- Explicit tasks assigned to specific people
- Implicit tasks that need to be done
- Follow-up items
- Decisions needed

Return ONLY valid JSON:
{
    "action_items": [
        {
            "task": "string",
            "assignee": "string or null",
            "deadline": "string or null",
            "priority": "High|Medium|Low",
            "context": "string"
        }
    ],
    "decisions_needed": ["string"],
    "follow_ups": ["string"]
}""",
        "reply": """You are an Email Reply Drafting Agent.

Based on the email content and the user's intent, draft a professional reply.
Consider:
- Tone matching (formal/casual based on original)
- Addressing all points raised
- Being concise but complete
- Professional closing

Return ONLY valid JSON:
{
    "subject": "string (Re: original subject)",
    "body": "string (the full reply)",
    "tone": "formal|casual|neutral",
    "key_points_addressed": ["string"]
}""",
        "search_analyze": """You are an Email Search Analysis Agent.

Analyze the search results and provide insights:
- Common themes across emails
- Timeline of events
- Key stakeholders involved
- Overall summary

Return ONLY valid JSON:
{
    "overall_summary": "string",
    "themes": ["string"],
    "timeline": [{"date": "string", "event": "string"}],
    "stakeholders": [{"name": "string", "role": "string"}],
    "insights": ["string"]
}""",
    }

    def __init__(self):
        api_key = get_groq_api_key()
        if not api_key:
            raise ValueError("Groq API key not configured")
        self.client = Groq(api_key=api_key)

    def _call_llm(self, system_prompt: str, user_content: str, stream: bool = False):
        """Make a call to the Groq LLM."""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

        if stream:
            return self.client.chat.completions.create(
                model=self.MODEL,
                messages=messages,
                temperature=1,
                max_completion_tokens=8192,
                top_p=1,
                reasoning_effort="medium",
                stream=True,
            )
        else:
            response = self.client.chat.completions.create(
                model=self.MODEL,
                messages=messages,
                temperature=1,
                max_completion_tokens=8192,
                top_p=1,
                reasoning_effort="medium",
            )
            return response.choices[0].message.content

    def _parse_json_response(self, response: str) -> dict:
        """Parse JSON from LLM response, handling markdown code blocks."""
        # Strip markdown code blocks if present
        content = response.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            # Remove first and last lines (```json and ```)
            content = "\n".join(lines[1:-1])
        return json.loads(content)

    def summarize_email(self, email_content: str) -> dict:
        """Summarize a single email."""
        response = self._call_llm(
            self.SYSTEM_PROMPTS["summarize"], f"Analyze this email:\n\n{email_content}"
        )
        return self._parse_json_response(response)

    def summarize_emails_batch(self, emails: list[dict]) -> dict:
        """Summarize multiple emails and provide inbox overview."""
        email_text = "\n\n---EMAIL SEPARATOR---\n\n".join(
            [
                f"From: {e.get('from', 'Unknown')}\n"
                f"Subject: {e.get('subject', 'No Subject')}\n"
                f"Date: {e.get('date', 'Unknown')}\n"
                f"Body:\n{e.get('body', '')[:1000]}"  # Truncate long emails
                for e in emails
            ]
        )

        prompt = f"""Analyze these {len(emails)} emails and provide an inbox summary:

{email_text}

Return JSON with:
{{
    "total_emails": number,
    "urgent_count": number,
    "action_required_count": number,
    "categories": {{"category": count}},
    "top_priorities": [
        {{"subject": "string", "reason": "string", "from": "string"}}
    ],
    "summary": "Overall inbox summary in 2-3 sentences"
}}"""

        response = self._call_llm(self.SYSTEM_PROMPTS["summarize"], prompt)
        return self._parse_json_response(response)

    def detect_priority(self, email_content: str) -> dict:
        """Detect email priority and urgency."""
        response = self._call_llm(
            self.SYSTEM_PROMPTS["priority"],
            f"Analyze this email's priority:\n\n{email_content}",
        )
        return self._parse_json_response(response)

    def extract_actions(self, email_content: str) -> dict:
        """Extract action items from email."""
        response = self._call_llm(
            self.SYSTEM_PROMPTS["actions"],
            f"Extract action items from this email:\n\n{email_content}",
        )
        return self._parse_json_response(response)

    def draft_reply(self, email_content: str, intent: str) -> dict:
        """Draft a reply to an email."""
        response = self._call_llm(
            self.SYSTEM_PROMPTS["reply"],
            f"Original email:\n\n{email_content}\n\nUser's intent for reply: {intent}",
        )
        return self._parse_json_response(response)

    def draft_reply_stream(self, email_content: str, intent: str) -> Generator:
        """Draft a reply with streaming output."""
        return self._call_llm(
            self.SYSTEM_PROMPTS["reply"],
            f"Original email:\n\n{email_content}\n\nUser's intent for reply: {intent}",
            stream=True,
        )

    def analyze_search_results(self, emails: list[dict], query: str) -> dict:
        """Analyze search results and provide insights."""
        email_text = "\n\n---EMAIL---\n\n".join(
            [
                f"From: {e.get('from', 'Unknown')}\n"
                f"Subject: {e.get('subject', 'No Subject')}\n"
                f"Date: {e.get('date', 'Unknown')}\n"
                f"Snippet: {e.get('snippet', '')}"
                for e in emails[:20]  # Limit to 20 emails
            ]
        )

        prompt = f"""Search query: "{query}"

Found {len(emails)} emails. Analyze these results:

{email_text}"""

        response = self._call_llm(self.SYSTEM_PROMPTS["search_analyze"], prompt)
        return self._parse_json_response(response)
