# IT Support Agent — Decawork Take-Home

An AI agent that takes natural-language IT support requests and completes them by
navigating a browser-based mock admin panel — exactly like a human would.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│  Natural Language Task (CLI / demo.py)                  │
│    "reset password for john@company.com"                │
└─────────────────────────┬───────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────┐
│  IT Agent  (agent/it_agent.py)                          │
│  • Claude claude-opus-4-5 as the reasoning LLM           │
│  • browser-use library wrapping Playwright               │
│  • System prompt with page map & task instructions      │
└─────────────────────────┬───────────────────────────────┘
                          │  controls browser
┌─────────────────────────▼───────────────────────────────┐
│  Chromium Browser (headless=False — you see it work!)   │
│  Navigates real HTML, clicks buttons, fills forms       │
└─────────────────────────┬───────────────────────────────┘
                          │  HTTP
┌─────────────────────────▼───────────────────────────────┐
│  Flask Admin Panel  (admin_panel/app.py)                │
│  • /             — Dashboard                            │
│  • /users        — User list with all actions           │
│  • /users/create — Create new user form                 │
│  • /audit        — Audit log                            │
└─────────────────────────────────────────────────────────┘
```

---

## Setup (Windows 11 — VS Code Terminal)

### 1. Prerequisites
- Python 3.10+ installed  →  `python --version`
- pip available           →  `pip --version`

### 2. Clone / extract this project
```
cd Desktop
# (already done — you're reading this README)
```

### 3. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Install Playwright browser
```bash
playwright install chromium
```

### 6. Set your Anthropic API key
```bash
copy .env.example .env
```
Open `.env` in VS Code and replace `your_anthropic_api_key_here` with your real key.

---

## Running the Project

### Terminal 1 — Start the admin panel
```bash
venv\Scripts\activate
cd admin_panel
python app.py
```
Open http://127.0.0.1:5000 in your browser to verify it's running.

### Terminal 2 — Run the AI agent
```bash
venv\Scripts\activate

# Interactive demo menu (recommended for Loom):
python agent/demo.py

# Or run a specific task directly:
python agent/it_agent.py "reset password for john@company.com"
python agent/it_agent.py "create a new user sarah@company.com with role Viewer"
python agent/it_agent.py "check if mike@company.com exists, if not create them, then assign Enterprise license"
```

---

## Demo Tasks for Loom Video

| # | Task | Description |
|---|------|-------------|
| 1 | Reset password | Agent finds John, clicks Reset Pwd button |
| 2 | Create user | Agent fills create-user form end-to-end |
| 3 | Conditional multi-step | Check existence → create → assign license |
| 4 | Disable account | Agent disables Bob's account |

---

## Folder Structure

```
it-agent/
├── admin_panel/
│   ├── app.py              ← Flask app (all routes)
│   ├── users.json          ← auto-created on first run
│   └── templates/
│       ├── base.html       ← shared layout & styles
│       ├── dashboard.html
│       ├── users.html      ← main user management page
│       ├── create_user.html
│       └── audit.html
├── agent/
│   ├── it_agent.py         ← core agent (browser-use + Claude)
│   └── demo.py             ← interactive demo menu
├── scripts/
│   ├── start_panel.bat     ← double-click to start Flask
│   └── run_agent.bat       ← double-click to run demo
├── .env.example            ← copy to .env and add your key
├── requirements.txt
└── README.md
```

---

## Key Design Decisions

1. **browser-use over Anthropic CUA** — faster setup, Playwright-backed, great Python API.
2. **System prompt with page map** — tells the agent exactly which URL/button to use for each task type, reducing hallucinations.
3. **headless=False** — you can watch the agent work in real time (great for demos).
4. **Conditional logic** — the agent uses the /users page to check existence before creating.
5. **Audit log** — every action is logged server-side, showing the agent's work history.

---

## Bonus Features Implemented

- ✅ Multi-step conditional logic (`check if exists → create → assign license`)
- ✅ Audit log page tracking all agent actions
- ✅ JSON API endpoint `/api/users` for programmatic checks
