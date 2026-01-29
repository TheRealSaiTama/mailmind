"""
Interactive CLI for the Smart Email Agent.
Rich terminal UI with menu-based navigation.
"""

import sys
import json
from datetime import datetime
from pathlib import Path

import inquirer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.syntax import Syntax
from rich import box

from config import get_groq_api_key, set_groq_api_key, EXPORTS_DIR, CREDENTIALS_FILE
from auth import GmailAuth
from gmail_client import GmailClient
from llm import EmailLLM

console = Console()


class EmailAgentCLI:
    """Interactive CLI for the Smart Email Agent."""

    def __init__(self):
        self.auth = GmailAuth()
        self.gmail: GmailClient | None = None
        self.llm: EmailLLM | None = None
        self.current_account: str | None = None

    def setup_groq_api_key(self) -> bool:
        """Prompt for and store Groq API key."""
        console.print("\n[bold yellow]Groq API Key Setup[/bold yellow]")
        console.print(
            "Get your API key from: [link]https://console.groq.com/keys[/link]\n"
        )

        questions = [inquirer.Password("api_key", message="Enter your Groq API key")]
        answers = inquirer.prompt(questions)

        if answers and answers["api_key"]:
            set_groq_api_key(answers["api_key"])
            console.print("[green]API key saved securely![/green]")
            return True
        return False

    def check_setup(self) -> bool:
        """Check if the agent is properly configured."""
        issues = []

        # Check Groq API key
        if not get_groq_api_key():
            issues.append("Groq API key not configured")

        # Check credentials.json
        if not CREDENTIALS_FILE.exists():
            issues.append(f"Gmail credentials.json not found at {CREDENTIALS_FILE}")

        if issues:
            console.print("\n[bold red]Setup Required:[/bold red]")
            for issue in issues:
                console.print(f"  [red]- {issue}[/red]")
            return False

        return True

    def initialize_llm(self) -> bool:
        """Initialize the LLM client."""
        try:
            self.llm = EmailLLM()
            return True
        except ValueError as e:
            console.print(f"[red]LLM Error: {e}[/red]")
            return False

    def show_banner(self):
        """Display the application banner."""
        banner = """
[bold cyan]
 ███████╗███╗   ███╗ █████╗ ██╗██╗      
 ██╔════╝████╗ ████║██╔══██╗██║██║      
 █████╗  ██╔████╔██║███████║██║██║      
 ██╔══╝  ██║╚██╔╝██║██╔══██║██║██║      
 ███████╗██║ ╚═╝ ██║██║  ██║██║███████╗ 
 ╚══════╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝╚══════╝ 
      [bold white]Smart Email Agent[/bold white]
[/bold cyan]"""
        console.print(banner)

    def show_main_menu(self) -> str:
        """Display main menu and get user choice."""
        account_display = f" [{self.current_account}]" if self.current_account else ""

        console.print(f"\n[bold]Main Menu{account_display}[/bold]\n")

        choices = [
            ("Inbox Summary", "inbox_summary"),
            ("Read & Analyze Email", "read_email"),
            ("Search Emails", "search"),
            ("Extract Action Items", "actions"),
            ("Draft Reply", "reply"),
            ("Switch Account", "switch_account"),
            ("Add New Account", "add_account"),
            ("Settings", "settings"),
            ("Exit", "exit"),
        ]

        questions = [
            inquirer.List(
                "choice",
                message="What would you like to do?",
                choices=[(c[0], c[1]) for c in choices],
            )
        ]

        answers = inquirer.prompt(questions)
        return answers["choice"] if answers else "exit"

    def select_account(self) -> bool:
        """Select or add a Gmail account."""
        accounts = self.auth.get_authenticated_accounts()

        if not accounts:
            console.print("\n[yellow]No accounts configured. Let's add one.[/yellow]")
            return self.add_account()

        choices = accounts + ["+ Add new account"]

        questions = [
            inquirer.List(
                "account",
                message="Select an account",
                choices=choices,
            )
        ]

        answers = inquirer.prompt(questions)
        if not answers:
            return False

        if answers["account"] == "+ Add new account":
            return self.add_account()

        # Load selected account
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Loading account...", total=None)
            try:
                service = self.auth.load_account(answers["account"])
                self.gmail = GmailClient(service)
                self.current_account = answers["account"]
                console.print(f"[green]Switched to {self.current_account}[/green]")
                return True
            except Exception as e:
                console.print(f"[red]Error loading account: {e}[/red]")
                return False

    def add_account(self) -> bool:
        """Add a new Gmail account via OAuth."""
        if not self.auth.check_credentials_file():
            console.print(f"\n[red]Error: credentials.json not found![/red]")
            console.print(f"Please download it from Google Cloud Console and save to:")
            console.print(f"  [cyan]{CREDENTIALS_FILE}[/cyan]")
            return False

        console.print("\n[yellow]Opening browser for Google sign-in...[/yellow]")

        try:
            email, service = self.auth.authenticate()
            self.gmail = GmailClient(service)
            self.current_account = email
            console.print(f"[green]Successfully connected: {email}[/green]")
            return True
        except Exception as e:
            console.print(f"[red]Authentication failed: {e}[/red]")
            return False

    def inbox_summary(self):
        """Show AI-powered inbox summary."""
        if not self.gmail or not self.llm:
            console.print("[red]Not connected to Gmail or LLM not initialized.[/red]")
            return

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(description="Fetching emails...", total=None)
            emails = self.gmail.get_unread_emails(max_results=15)

            if not emails:
                console.print("\n[green]Inbox zero! No unread emails.[/green]")
                return

            progress.update(task, description="Analyzing with AI...")

            # Analyze each email for priority
            analyzed = []
            for email_data in emails:
                email_content = f"From: {email_data['from']}\nSubject: {email_data['subject']}\n\n{email_data['body'][:2000]}"
                try:
                    priority = self.llm.detect_priority(email_content)
                    email_data["priority_info"] = priority
                except Exception:
                    email_data["priority_info"] = {
                        "priority_score": 5,
                        "priority_level": "Medium",
                    }
                analyzed.append(email_data)

        # Sort by priority
        analyzed.sort(
            key=lambda x: x.get("priority_info", {}).get("priority_score", 5),
            reverse=True,
        )

        # Display summary table
        table = Table(title=f"Inbox Summary - {len(emails)} Unread", box=box.ROUNDED)
        table.add_column("Priority", style="bold", width=10)
        table.add_column("From", width=25)
        table.add_column("Subject", width=40)
        table.add_column("Action", width=20)

        priority_colors = {
            "Critical": "red",
            "High": "yellow",
            "Medium": "blue",
            "Low": "green",
        }

        for email_data in analyzed[:10]:
            priority = email_data.get("priority_info", {})
            level = priority.get("priority_level", "Medium")
            color = priority_colors.get(level, "white")

            from_addr = email_data["from"][:25]
            subject = email_data["subject"][:40]
            action = (
                "Needs attention" if priority.get("needs_immediate_attention") else ""
            )

            table.add_row(f"[{color}]{level}[/{color}]", from_addr, subject, action)

        console.print("\n")
        console.print(table)

        # Show option to view details
        questions = [
            inquirer.List(
                "action",
                message="What next?",
                choices=[
                    ("View email details", "details"),
                    ("Export summary", "export"),
                    ("Back to menu", "back"),
                ],
            )
        ]

        answers = inquirer.prompt(questions)
        if answers and answers["action"] == "details":
            self.view_email_details(analyzed)
        elif answers and answers["action"] == "export":
            self.export_summary(analyzed)

    def view_email_details(self, emails: list[dict]):
        """View detailed analysis of a specific email."""
        choices = [
            (f"{e['subject'][:50]} - from {e['from'][:30]}", i)
            for i, e in enumerate(emails)
        ]

        questions = [
            inquirer.List(
                "email_idx",
                message="Select an email to analyze",
                choices=choices,
            )
        ]

        answers = inquirer.prompt(questions)
        if not answers:
            return

        email_data = emails[answers["email_idx"]]
        email_content = f"From: {email_data['from']}\nSubject: {email_data['subject']}\nDate: {email_data['date']}\n\n{email_data['body']}"

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Analyzing email...", total=None)
            try:
                analysis = self.llm.summarize_email(email_content)
            except Exception as e:
                console.print(f"[red]Analysis failed: {e}[/red]")
                return

        # Display analysis
        console.print("\n")
        console.print(
            Panel(
                f"[bold]{email_data['subject']}[/bold]\n"
                f"From: {email_data['from']}\n"
                f"Date: {email_data['date']}",
                title="Email Details",
            )
        )

        console.print(Panel(analysis.get("summary", ""), title="Summary"))

        if analysis.get("key_points"):
            points = "\n".join([f"  - {p}" for p in analysis["key_points"]])
            console.print(Panel(points, title="Key Points"))

        if analysis.get("action_items"):
            actions = "\n".join(
                [
                    f"  - [{a.get('assignee', 'Unassigned')}] {a.get('task', a)}"
                    if isinstance(a, dict)
                    else f"  - {a}"
                    for a in analysis["action_items"]
                ]
            )
            console.print(Panel(actions, title="Action Items"))

        if analysis.get("deadlines"):
            deadlines = "\n".join(
                [
                    f"  - {d.get('date', d)}: {d.get('description', '')}"
                    if isinstance(d, dict)
                    else f"  - {d}"
                    for d in analysis["deadlines"]
                ]
            )
            console.print(Panel(deadlines, title="Deadlines"))

        urgency = analysis.get("urgency", "Unknown")
        urgency_color = {"High": "red", "Medium": "yellow", "Low": "green"}.get(
            urgency, "white"
        )
        console.print(
            f"\n[bold]Urgency:[/bold] [{urgency_color}]{urgency}[/{urgency_color}]"
        )

        # Options after viewing
        questions = [
            inquirer.List(
                "action",
                message="What next?",
                choices=[
                    ("Draft a reply", "reply"),
                    ("Extract action items", "actions"),
                    ("View another email", "another"),
                    ("Back to menu", "back"),
                ],
            )
        ]

        answers = inquirer.prompt(questions)
        if answers:
            if answers["action"] == "reply":
                self.draft_reply_for_email(email_data)
            elif answers["action"] == "actions":
                self.extract_actions_for_email(email_data)
            elif answers["action"] == "another":
                self.view_email_details(emails)

    def search_emails(self):
        """Search emails with AI analysis."""
        if not self.gmail or not self.llm:
            console.print("[red]Not connected.[/red]")
            return

        console.print("\n[bold]Email Search[/bold]")
        console.print(
            "Use Gmail search syntax: from:, to:, subject:, has:attachment, etc.\n"
        )

        questions = [inquirer.Text("query", message="Search query")]

        answers = inquirer.prompt(questions)
        if not answers or not answers["query"]:
            return

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(description="Searching...", total=None)
            emails = self.gmail.search_emails(answers["query"], max_results=20)

            if not emails:
                console.print("\n[yellow]No emails found.[/yellow]")
                return

            progress.update(task, description="Analyzing results...")
            try:
                analysis = self.llm.analyze_search_results(emails, answers["query"])
            except Exception as e:
                console.print(f"[red]Analysis error: {e}[/red]")
                analysis = {}

        # Display results
        console.print(f"\n[bold]Found {len(emails)} emails[/bold]\n")

        if analysis.get("overall_summary"):
            console.print(Panel(analysis["overall_summary"], title="AI Summary"))

        table = Table(box=box.SIMPLE)
        table.add_column("Date", width=12)
        table.add_column("From", width=25)
        table.add_column("Subject", width=45)

        for email_data in emails[:15]:
            table.add_row(
                email_data["date"][:10],
                email_data["from"][:25],
                email_data["subject"][:45],
            )

        console.print(table)

        if analysis.get("themes"):
            themes = ", ".join(analysis["themes"])
            console.print(f"\n[bold]Common themes:[/bold] {themes}")

        if analysis.get("insights"):
            console.print("\n[bold]Insights:[/bold]")
            for insight in analysis["insights"]:
                console.print(f"  - {insight}")

    def extract_actions_menu(self):
        """Extract action items from recent emails."""
        if not self.gmail or not self.llm:
            console.print("[red]Not connected.[/red]")
            return

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Fetching recent emails...", total=None)
            emails = self.gmail.get_recent_emails(max_results=10)

        if not emails:
            console.print("\n[yellow]No recent emails.[/yellow]")
            return

        choices = [
            (f"{e['subject'][:50]} - from {e['from'][:30]}", i)
            for i, e in enumerate(emails)
        ]

        questions = [
            inquirer.Checkbox(
                "email_idxs",
                message="Select emails to extract actions from (Space to select)",
                choices=choices,
            )
        ]

        answers = inquirer.prompt(questions)
        if not answers or not answers["email_idxs"]:
            return

        all_actions = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(
                description="Extracting actions...", total=len(answers["email_idxs"])
            )

            for idx in answers["email_idxs"]:
                email_data = emails[idx]
                email_content = f"From: {email_data['from']}\nSubject: {email_data['subject']}\n\n{email_data['body']}"

                try:
                    actions = self.llm.extract_actions(email_content)
                    actions["source_email"] = email_data["subject"]
                    all_actions.append(actions)
                except Exception as e:
                    console.print(
                        f"[red]Error processing {email_data['subject']}: {e}[/red]"
                    )

                progress.advance(task)

        # Display all extracted actions
        console.print("\n[bold]Extracted Action Items[/bold]\n")

        for action_set in all_actions:
            console.print(
                f"[cyan]From: {action_set.get('source_email', 'Unknown')}[/cyan]"
            )

            if action_set.get("action_items"):
                for item in action_set["action_items"]:
                    if isinstance(item, dict):
                        priority_color = {
                            "High": "red",
                            "Medium": "yellow",
                            "Low": "green",
                        }.get(item.get("priority", "Medium"), "white")
                        assignee = item.get("assignee") or "Unassigned"
                        task_text = item.get("task", str(item))
                        deadline = (
                            f" (Due: {item['deadline']})"
                            if item.get("deadline")
                            else ""
                        )
                        console.print(
                            f"  [{priority_color}]-[/{priority_color}] [{assignee}] {task_text}{deadline}"
                        )
                    else:
                        console.print(f"  - {item}")

            if action_set.get("decisions_needed"):
                console.print("  [yellow]Decisions needed:[/yellow]")
                for decision in action_set["decisions_needed"]:
                    console.print(f"    ? {decision}")

            console.print()

    def extract_actions_for_email(self, email_data: dict):
        """Extract actions from a specific email."""
        email_content = f"From: {email_data['from']}\nSubject: {email_data['subject']}\n\n{email_data['body']}"

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Extracting actions...", total=None)
            try:
                actions = self.llm.extract_actions(email_content)
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
                return

        console.print("\n[bold]Action Items[/bold]\n")

        if actions.get("action_items"):
            for item in actions["action_items"]:
                if isinstance(item, dict):
                    console.print(
                        f"  - [{item.get('assignee', 'Unassigned')}] {item.get('task', str(item))}"
                    )
                else:
                    console.print(f"  - {item}")

        if actions.get("decisions_needed"):
            console.print("\n[bold]Decisions Needed[/bold]")
            for decision in actions["decisions_needed"]:
                console.print(f"  ? {decision}")

        if actions.get("follow_ups"):
            console.print("\n[bold]Follow-ups[/bold]")
            for followup in actions["follow_ups"]:
                console.print(f"  -> {followup}")

    def draft_reply_menu(self):
        """Draft a reply to an email."""
        if not self.gmail or not self.llm:
            console.print("[red]Not connected.[/red]")
            return

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Fetching recent emails...", total=None)
            emails = self.gmail.get_recent_emails(max_results=15)

        if not emails:
            console.print("\n[yellow]No recent emails.[/yellow]")
            return

        choices = [
            (f"{e['subject'][:50]} - from {e['from'][:30]}", i)
            for i, e in enumerate(emails)
        ]

        questions = [
            inquirer.List(
                "email_idx",
                message="Select an email to reply to",
                choices=choices,
            )
        ]

        answers = inquirer.prompt(questions)
        if answers:
            self.draft_reply_for_email(emails[answers["email_idx"]])

    def draft_reply_for_email(self, email_data: dict):
        """Draft a reply for a specific email."""
        console.print(f"\n[bold]Replying to: {email_data['subject']}[/bold]")
        console.print(f"From: {email_data['from']}\n")

        questions = [
            inquirer.Text(
                "intent",
                message="What's your intent for this reply? (e.g., 'agree and confirm deadline', 'ask for more details')",
            )
        ]

        answers = inquirer.prompt(questions)
        if not answers or not answers["intent"]:
            return

        email_content = f"From: {email_data['from']}\nSubject: {email_data['subject']}\nDate: {email_data['date']}\n\n{email_data['body']}"

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Drafting reply...", total=None)
            try:
                reply = self.llm.draft_reply(email_content, answers["intent"])
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
                return

        # Display draft
        console.print(
            Panel(
                f"[bold]Subject:[/bold] {reply.get('subject', 'Re: ' + email_data['subject'])}\n\n"
                f"{reply.get('body', '')}",
                title="Draft Reply",
                border_style="green",
            )
        )

        console.print(f"[dim]Tone: {reply.get('tone', 'neutral')}[/dim]")

        # Options
        questions = [
            inquirer.List(
                "action",
                message="What would you like to do?",
                choices=[
                    ("Save as draft in Gmail", "save"),
                    ("Regenerate with different intent", "regenerate"),
                    ("Copy to clipboard", "copy"),
                    ("Back", "back"),
                ],
            )
        ]

        answers2 = inquirer.prompt(questions)
        if answers2:
            if answers2["action"] == "save":
                self.save_draft(email_data, reply)
            elif answers2["action"] == "regenerate":
                self.draft_reply_for_email(email_data)
            elif answers2["action"] == "copy":
                try:
                    import subprocess

                    subprocess.run(
                        ["xclip", "-selection", "clipboard"],
                        input=reply.get("body", "").encode(),
                        check=True,
                    )
                    console.print("[green]Copied to clipboard![/green]")
                except Exception:
                    console.print(
                        f"[yellow]Could not copy. Here's the text:\n\n{reply.get('body', '')}[/yellow]"
                    )

    def save_draft(self, original_email: dict, reply: dict):
        """Save a draft reply to Gmail."""
        # Extract email address from "Name <email@example.com>" format
        from_field = original_email["from"]
        if "<" in from_field and ">" in from_field:
            to_email = from_field.split("<")[1].split(">")[0]
        else:
            to_email = from_field

        try:
            draft = self.gmail.create_draft(
                to=to_email,
                subject=reply.get("subject", f"Re: {original_email['subject']}"),
                body=reply.get("body", ""),
                reply_to_id=original_email["id"],
            )
            console.print(f"[green]Draft saved! Draft ID: {draft['id']}[/green]")
        except Exception as e:
            console.print(f"[red]Error saving draft: {e}[/red]")

    def export_summary(self, emails: list[dict]):
        """Export inbox summary to files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # JSON export
        json_path = EXPORTS_DIR / f"inbox_summary_{timestamp}.json"
        export_data = []
        for e in emails:
            export_data.append(
                {
                    "id": e["id"],
                    "from": e["from"],
                    "subject": e["subject"],
                    "date": e["date"],
                    "priority": e.get("priority_info", {}),
                    "snippet": e["snippet"],
                }
            )

        with open(json_path, "w") as f:
            json.dump(export_data, f, indent=2)

        # Text export
        txt_path = EXPORTS_DIR / f"inbox_summary_{timestamp}.txt"
        with open(txt_path, "w") as f:
            f.write(f"Inbox Summary - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            f.write(f"Account: {self.current_account}\n")
            f.write("=" * 60 + "\n\n")

            for e in emails:
                priority = e.get("priority_info", {}).get("priority_level", "Unknown")
                f.write(f"[{priority}] {e['subject']}\n")
                f.write(f"  From: {e['from']}\n")
                f.write(f"  Date: {e['date']}\n")
                f.write(f"  {e['snippet'][:100]}...\n\n")

        console.print(f"\n[green]Exported to:[/green]")
        console.print(f"  - {json_path}")
        console.print(f"  - {txt_path}")

    def settings_menu(self):
        """Settings menu."""
        console.print("\n[bold]Settings[/bold]\n")

        questions = [
            inquirer.List(
                "setting",
                message="Select setting to modify",
                choices=[
                    ("Update Groq API Key", "groq_key"),
                    ("Remove an account", "remove_account"),
                    ("View current configuration", "view_config"),
                    ("Back", "back"),
                ],
            )
        ]

        answers = inquirer.prompt(questions)
        if not answers:
            return

        if answers["setting"] == "groq_key":
            self.setup_groq_api_key()
        elif answers["setting"] == "remove_account":
            self.remove_account_menu()
        elif answers["setting"] == "view_config":
            self.view_config()

    def remove_account_menu(self):
        """Remove a configured account."""
        accounts = self.auth.get_authenticated_accounts()
        if not accounts:
            console.print("[yellow]No accounts configured.[/yellow]")
            return

        questions = [
            inquirer.List(
                "account",
                message="Select account to remove",
                choices=accounts + ["Cancel"],
            )
        ]

        answers = inquirer.prompt(questions)
        if answers and answers["account"] != "Cancel":
            confirm = inquirer.confirm(f"Remove {answers['account']}?", default=False)
            if confirm:
                self.auth.remove_account(answers["account"])
                console.print(f"[green]Removed {answers['account']}[/green]")

    def view_config(self):
        """View current configuration."""
        console.print("\n[bold]Current Configuration[/bold]\n")

        # API Key status
        has_key = bool(get_groq_api_key())
        key_status = (
            "[green]Configured[/green]" if has_key else "[red]Not configured[/red]"
        )
        console.print(f"Groq API Key: {key_status}")

        # Credentials file
        creds_status = (
            "[green]Found[/green]"
            if CREDENTIALS_FILE.exists()
            else "[red]Not found[/red]"
        )
        console.print(f"Gmail credentials.json: {creds_status}")
        console.print(f"  Path: {CREDENTIALS_FILE}")

        # Accounts
        accounts = self.auth.get_authenticated_accounts()
        console.print(f"\nConfigured accounts: {len(accounts)}")
        for acc in accounts:
            marker = "[cyan]*[/cyan] " if acc == self.current_account else "  "
            console.print(f"  {marker}{acc}")

    def run(self):
        """Main application loop."""
        self.show_banner()

        # Check and setup Groq API key
        if not get_groq_api_key():
            console.print("\n[yellow]First time setup: Groq API key required[/yellow]")
            if not self.setup_groq_api_key():
                console.print("[red]Cannot continue without API key.[/red]")
                return

        # Initialize LLM
        if not self.initialize_llm():
            return

        # Check credentials file
        if not CREDENTIALS_FILE.exists():
            console.print(f"\n[red]Gmail credentials.json not found![/red]")
            console.print("\n[bold]Setup Instructions:[/bold]")
            console.print("1. Go to https://console.cloud.google.com/")
            console.print("2. Create a project and enable Gmail API")
            console.print("3. Create OAuth 2.0 credentials (Desktop app)")
            console.print("4. Download credentials.json and save to:")
            console.print(f"   [cyan]{CREDENTIALS_FILE}[/cyan]")
            return

        # Select or add account
        if not self.select_account():
            console.print("[yellow]No account selected. Exiting.[/yellow]")
            return

        # Main loop
        while True:
            try:
                choice = self.show_main_menu()

                if choice == "exit":
                    console.print("\n[cyan]Goodbye![/cyan]")
                    break
                elif choice == "inbox_summary":
                    self.inbox_summary()
                elif choice == "read_email":
                    self.view_recent_emails()
                elif choice == "search":
                    self.search_emails()
                elif choice == "actions":
                    self.extract_actions_menu()
                elif choice == "reply":
                    self.draft_reply_menu()
                elif choice == "switch_account":
                    self.select_account()
                elif choice == "add_account":
                    self.add_account()
                elif choice == "settings":
                    self.settings_menu()

            except KeyboardInterrupt:
                console.print(
                    "\n\n[yellow]Use 'Exit' option or Ctrl+C again to quit.[/yellow]"
                )
                try:
                    continue
                except KeyboardInterrupt:
                    console.print("\n[cyan]Goodbye![/cyan]")
                    break
            except Exception as e:
                console.print(f"\n[red]Error: {e}[/red]")
                import traceback

                console.print(f"[dim]{traceback.format_exc()}[/dim]")

    def view_recent_emails(self):
        """View and analyze recent emails."""
        if not self.gmail:
            console.print("[red]Not connected.[/red]")
            return

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Fetching emails...", total=None)
            emails = self.gmail.get_recent_emails(max_results=15)

        if not emails:
            console.print("\n[yellow]No emails found.[/yellow]")
            return

        self.view_email_details(emails)


def main():
    """Entry point."""
    cli = EmailAgentCLI()
    cli.run()


if __name__ == "__main__":
    main()
