<p align="center">
  <img src="https://em-content.zobj.net/source/apple/391/brain_1f9e0.png" alt="MailMind Logo" width="100" height="100">
</p>

<h1 align="center">🧠 MailMind</h1>

<p align="center">
  <strong>Your AI-Powered Terminal Email Command Center</strong>
</p>

<p align="center">
  <em>Stop drowning in emails. Start commanding them.</em>
</p>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#-demo">Demo</a> •
  <a href="#-installation">Installation</a> •
  <a href="#-usage">Usage</a> •
  <a href="#-configuration">Configuration</a> •
  <a href="#-license">License</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Groq-GPT--OSS--120B-FF6B35?style=for-the-badge&logo=openai&logoColor=white" alt="Groq">
  <img src="https://img.shields.io/badge/Gmail-API-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Gmail">
  <img src="https://img.shields.io/badge/License-MIT-00D26A?style=for-the-badge" alt="License">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square" alt="PRs Welcome">
  <img src="https://img.shields.io/badge/Made%20with-❤️-red.svg?style=flat-square" alt="Made with Love">
  <img src="https://img.shields.io/badge/Powered%20by-Groq-orange.svg?style=flat-square" alt="Powered by Groq">
</p>

---

<div align="center">

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║   ███╗   ███╗ █████╗ ██╗██╗     ███╗   ███╗██╗███╗   ██╗██████╗              ║
║   ████╗ ████║██╔══██╗██║██║     ████╗ ████║██║████╗  ██║██╔══██╗             ║
║   ██╔████╔██║███████║██║██║     ██╔████╔██║██║██╔██╗ ██║██║  ██║             ║
║   ██║╚██╔╝██║██╔══██║██║██║     ██║╚██╔╝██║██║██║╚██╗██║██║  ██║             ║
║   ██║ ╚═╝ ██║██║  ██║██║███████╗██║ ╚═╝ ██║██║██║ ╚████║██████╔╝             ║
║   ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝╚══════╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═════╝              ║
║                                                                               ║
║                       ⚡ Your Inbox. Supercharged. ⚡                          ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

</div>

---

## 🤔 What is MailMind?

**MailMind** is a blazingly fast, AI-powered email agent that lives in your terminal. It connects to your Gmail accounts and uses the powerful `GPT-OSS-120B` model via **Groq** to intelligently analyze, prioritize, and help you manage your inbox like never before.

> 🚀 **No more context switching. No more inbox anxiety. Just pure terminal productivity.**

---

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 📊 **Smart Inbox Summary**
Get an AI-powered bird's eye view of your unread emails, automatically sorted by priority. Know what needs attention first.

### 🎯 **Priority Detection**
Every email is scored 1-10 with intelligent urgency classification. Critical emails surface immediately.

### ✅ **Action Item Extraction**
Automatically pulls out tasks, deadlines, decisions needed, and follow-ups from your emails.

</td>
<td width="50%" valign="top">

### 🔍 **Intelligent Search**
Search using Gmail syntax and get AI-powered insights, themes, and summaries of the results.

### 👥 **Multi-Account Support**
Connect unlimited Gmail accounts and switch between them seamlessly.

### ✍️ **AI Reply Drafting**
Describe your intent in plain English, get a professionally crafted reply. Save as draft directly to Gmail.

</td>
</tr>
</table>

---

## 🎬 Demo

### 📥 Inbox Summary View

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      📬 Inbox Summary - 12 Unread                       │
├────────────┬──────────────────────────┬────────────────────────────────┤
│  Priority  │  From                    │  Subject                       │
├────────────┼──────────────────────────┼────────────────────────────────┤
│  🔴 CRIT   │  boss@company.com        │  URGENT: Client presentation   │
│  🟠 HIGH   │  hr@company.com          │  Benefits enrollment deadline  │
│  🟡 MED    │  team@slack.com          │  New message in #general       │
│  🟢 LOW    │  newsletter@medium.com   │  Your weekly digest            │
└────────────┴──────────────────────────┴────────────────────────────────┘
```

### ✅ Action Items Extraction

```
╭──────────────────────────────────────────────────────────────────────────╮
│                          📋 Action Items                                 │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   🔴 [HIGH] Review Q4 budget proposal              ⏰ Due: Friday 5pm    │
│   🔴 [HIGH] Send updated designs to client         ⏰ Due: Tomorrow      │
│   🟡 [MED]  Schedule 1:1 with new hire             ⏰ Due: This week     │
│   🟢 [LOW]  Update Slack profile photo             ⏰ Due: None          │
│                                                                          │
│   💡 Decisions Needed:                                                   │
│      • Approve new vendor contract                                       │
│      • Choose conference room for Friday                                 │
│                                                                          │
╰──────────────────────────────────────────────────────────────────────────╯
```

### ✉️ AI Reply Drafting

```
💭 Your intent: "politely decline the meeting but offer next week instead"

╭──────────────────────────────────────────────────────────────────────────╮
│                          ✍️  Draft Reply                                 │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  📧 Subject: Re: Meeting Request - Project Sync                          │
│                                                                          │
│  ─────────────────────────────────────────────────                       │
│                                                                          │
│  Hi Sarah,                                                               │
│                                                                          │
│  Thank you for reaching out about the project sync. Unfortunately,       │
│  I have a conflict this Thursday and won't be able to attend.            │
│                                                                          │
│  Would any time next week work for you instead? I'm flexible             │
│  Tuesday through Thursday afternoon.                                     │
│                                                                          │
│  Best regards                                                            │
│                                                                          │
╰──────────────────────────────────────────────────────────────────────────╯

  [💾 Save as Draft]   [🔄 Regenerate]   [📋 Copy]   [← Back]
```

---

## 🚀 Installation

### Prerequisites

| Requirement | Version | Link |
|-------------|---------|------|
| 🐍 Python | 3.11+ | [Download](https://python.org) |
| 📧 Gmail Account | - | [Gmail](https://gmail.com) |
| 🤖 Groq API Key | Free | [Get Key](https://console.groq.com/keys) |

### ⚡ Quick Start

```bash
# 1️⃣ Clone the repository
git clone https://github.com/therealsaitama/mailmind.git
cd mailmind

# 2️⃣ Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3️⃣ Install dependencies
pip install -r requirements.txt

# 4️⃣ Run MailMind
python main.py
```

### 🎯 First Run

1. **🔑 Enter your Groq API key** → Stored securely in system keyring
2. **📁 Add Gmail credentials.json** → See [Gmail Setup](#-gmail-setup)
3. **🌐 Authenticate via browser** → One-time OAuth flow
4. **🎉 Start managing your inbox!**

---

## ⚙️ Configuration

### 📧 Gmail Setup

<details>
<summary><b>📋 Click to expand step-by-step Gmail API Setup</b></summary>

<br>

#### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"New Project"** → Name it `MailMind` → **Create**

#### Step 2: Enable Gmail API

1. Navigate to **APIs & Services** → **Enable APIs and Services**
2. Search for **"Gmail API"**
3. Click **Enable**

#### Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** → **OAuth consent screen**
2. Select **"External"** → Create
3. Fill in the required fields:

| Field | Value |
|-------|-------|
| App name | `MailMind` |
| User support email | Your email |
| Developer contact | Your email |

4. Click **Save and Continue**

#### Step 4: Add Scopes

1. Click **"Add or Remove Scopes"**
2. Search and select:
   - ✅ `gmail.readonly`
   - ✅ `gmail.compose`
   - ✅ `gmail.modify`
3. Click **Update** → **Save and Continue**

#### Step 5: Add Test Users

1. Click **"Add Users"**
2. Enter your Gmail address
3. Click **Save and Continue**

#### Step 6: Create OAuth Client ID

1. Go to **Credentials** → **Create Credentials** → **OAuth client ID**
2. Application type: **Desktop app**
3. Name: `MailMind Desktop`
4. Click **Create**
5. 📥 **Download JSON** file
6. Rename to `credentials.json`
7. Place in the `mailmind` folder

</details>

### 🔐 API Key Storage

Your Groq API key is stored securely using your system's native keyring:

| OS | Storage |
|----|---------|
| 🍎 macOS | Keychain |
| 🪟 Windows | Credential Manager |
| 🐧 Linux | Secret Service / libsecret |

---

## 📖 Usage

### 🎛️ Main Menu

```
? What would you like to do?

  ❯ 📊 Inbox Summary        │ AI-powered overview of unread emails
    📧 Read & Analyze Email │ Deep dive into specific emails  
    🔍 Search Emails        │ Find and analyze email threads
    ✅ Extract Action Items │ Pull tasks from multiple emails
    ✍️  Draft Reply         │ AI-generated response drafts
    🔄 Switch Account       │ Change active Gmail account
    ➕ Add New Account      │ Connect another Gmail
    ⚙️  Settings            │ Manage API keys and accounts
    🚪 Exit
```

### ⌨️ Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `↑` `↓` | Navigate menu |
| `Enter` | Select option |
| `Space` | Toggle checkbox |
| `Ctrl+C` | Exit / Go back |

### 🔍 Gmail Search Operators

```bash
# 👤 From specific sender
from:boss@company.com

# 📎 With attachments
has:attachment

# 📅 Date range
after:2024/01/01 before:2024/12/31

# 📬 Unread only
is:unread

# 🔗 Combine operators
from:client subject:invoice has:attachment is:unread
```

---

## 🏗️ Project Structure

```
mailmind/
│
├── 🚀 main.py           # Entry point
├── 🎨 cli.py            # Interactive terminal UI (Rich + Inquirer)
├── ⚙️  config.py         # Configuration & secure storage
├── 🔐 auth.py           # Gmail OAuth2 multi-account auth
├── 📧 gmail_client.py   # Gmail API operations
├── 🤖 llm.py            # Groq LLM integration (GPT-OSS-120B)
├── 📦 requirements.txt  # Python dependencies
├── 🔑 credentials.json  # Gmail OAuth (you add this)
├── 📁 accounts/         # Stored account tokens
└── 📁 exports/          # Exported summaries (JSON + TXT)
```

---

## 🔒 Security

| Component | Protection |
|-----------|------------|
| 🔑 **Groq API Key** | System keyring (encrypted) |
| 🎫 **Gmail Tokens** | Local files, user-only permissions |
| 📄 **credentials.json** | Gitignored, never committed |
| 🛡️ **OAuth Scopes** | Minimal required permissions |

> ⚠️ **Your credentials never leave your machine.** All API calls go directly from your terminal to Google/Groq.

---

## 🛠️ Tech Stack

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
  <a href="https://groq.com/"><img src="https://img.shields.io/badge/Groq-FF6B35?style=for-the-badge&logo=openai&logoColor=white" alt="Groq"></a>
  <a href="https://developers.google.com/gmail/api"><img src="https://img.shields.io/badge/Gmail_API-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Gmail API"></a>
  <a href="https://github.com/Textualize/rich"><img src="https://img.shields.io/badge/Rich-000000?style=for-the-badge&logo=python&logoColor=white" alt="Rich"></a>
</p>

| Package | Purpose |
|---------|---------|
| [Groq](https://groq.com/) | ⚡ Lightning-fast LLM inference |
| [Gmail API](https://developers.google.com/gmail/api) | 📧 Official Gmail integration |
| [Rich](https://github.com/Textualize/rich) | 🎨 Beautiful terminal formatting |
| [Inquirer](https://github.com/magmax/python-inquirer) | 🎛️ Interactive CLI prompts |
| [Keyring](https://github.com/jaraco/keyring) | 🔐 Secure credential storage |

---

## 🐛 Troubleshooting

<details>
<summary><b>❌ "credentials.json not found"</b></summary>

Download OAuth credentials from Google Cloud Console and save to the project folder.
See [Gmail Setup](#-gmail-setup).
</details>

<details>
<summary><b>❌ "Groq API key not configured"</b></summary>

Run the agent and enter your key when prompted, or set environment variable:
```bash
export GROQ_API_KEY="your-key-here"
```
</details>

<details>
<summary><b>❌ "Token expired"</b></summary>

Delete the account token file from `accounts/` folder and re-authenticate.
</details>

<details>
<summary><b>❌ "Access blocked: org_internal"</b></summary>

Change OAuth consent screen from "Internal" to "External" in Google Cloud Console, then add yourself as a test user.
</details>

---

## 🤝 Contributing

Contributions are welcome! Here's how:

```bash
# 1. Fork the repo
# 2. Create your feature branch
git checkout -b feature/amazing-feature

# 3. Commit your changes
git commit -m '✨ Add amazing feature'

# 4. Push to the branch
git push origin feature/amazing-feature

# 5. Open a Pull Request
```

---

## 📄 License

```
MIT License

Copyright (c) 2025 therealsaitama

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 🙏 Acknowledgments

- 🚀 [Groq](https://groq.com/) - For blazingly fast LLM inference
- 📧 [Google](https://developers.google.com/gmail/api) - For the Gmail API
- 🐍 The amazing Python open-source community

---

<p align="center">
  <b>Built with ❤️ and ☕ by <a href="https://github.com/therealsaitama">@therealsaitama</a></b>
</p>

<p align="center">
  <a href="https://github.com/therealsaitama/mailmind/issues">🐛 Report Bug</a>
  •
  <a href="https://github.com/therealsaitama/mailmind/issues">💡 Request Feature</a>
</p>

<p align="center">
  <sub>If MailMind helped you, consider giving it a ⭐</sub>
</p>

---

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=100&section=footer" width="100%">
</p>
