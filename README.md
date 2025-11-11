# AI Scheduling & Interview Coordinator

Turn ChatGPT (or any LLM runtime) into a hands‑off coordinator that:

1. parses a resume + job‑description link + a desired day/time,
2. books an interview on your calendar, and
3. emails the candidate with tailored “fit” bullets grounded in their resume vs. the JD.

---

## ✨ Features

* **Single‑prompt workflow**: paste resume/JD link + target day/time → the agent does the rest.
* **Smart slotting**: picks the nearest viable slot if only a date is given; respects time zones.
* **Auto‑summary of JD**: extracts 5–7 responsibilities & 5–7 must‑have skills from the JD link.
* **Resume parsing**: derives 4–6 concrete “fit” bullets mapped to the JD (no fluff, no fabrication).
* **Calendar event**: creates an event with agenda, links, attendees, reminders.
* **Candidate email**: warm, concise message with the scheduled time in the candidate’s time zone.
* **Full chat recap**: returns what was scheduled and what got sent, plus citations for any web content.

> Designed to be *tool‑aware*: Knowledge Base (uploaded files), Web (for the JD), Calendar, and Gmail.

---

## 🧰 What’s in this repo

* `app.py` — example runner (or integration stub) that wires the prompt to your LLM/tooling.
* `README.md` — you’re here.

*(You can rename/restructure to fit your stack: Streamlit, FastAPI, LangGraph, n8n, MCP, etc.)*

---

## 🧭 How it works (at a glance)

1. **Inputs**: candidate name/email, resume (file or pasted text), JD URL, requested day/time.
2. **JD fetch** (Web): scrape & extract responsibilities/skills → cached summary with source citation.
3. **Resume parse** (KB): extract experiences/keywords → map to JD → 4–6 “fit” bullets.
4. **Slot pick** (Calendar): verify/choose the earliest suitable future slot; time‑zone normalize.
5. **Event create** (Calendar): title, attendees, agenda, links, reminders.
6. **Email send** (Gmail): subject/body with time in candidate’s TZ + fit bullets + confirmation ask.
7. **Chat recap**: show schedule, attendees, links, and (if applicable) sources.

---

## 🚀 Quick start

### 1) Clone & install

```bash
# Python 3.10+ recommended
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt  # if you maintain one
```

### 2) Environment

Create a `.env` with the following (adjust to your stack):

```ini
# LLM
OPENAI_API_KEY=sk-...

# Calendar + Gmail (OAuth 2.0 — Google Cloud Console)
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=http://localhost:8888/oauth2/callback
# Storage for tokens; path is up to you
GOOGLE_TOKEN_PATH=.secrets/google_tokens.json

# App defaults
APP_TIMEZONE=America/Los_Angeles  # user’s local tz
DEFAULT_MEETING_PLATFORM=Teams    # or Zoom/Google Meet
DEFAULT_DURATION_MIN=45
DEFAULT_SLOT_HOUR_LOCAL=10        # used when only a date is provided
```

> If you are using a hosted stack (n8n, serverless, etc.), set these in your platform’s secret store.

### 3) Google APIs setup (Calendar + Gmail)

1. Create a **Google Cloud project** and enable **Calendar API** and **Gmail API**.
2. Configure an **OAuth consent screen** (External) and create OAuth **Client ID** (Web/App).
3. Add your redirect URI(s).
4. Save credentials as environment variables; on first run, complete the OAuth flow to generate tokens.

> For corporate domains, ensure scopes & domain‑wide delegation policies allow Calendar/Gmail sending.

### 4) Run

```bash
python app.py
```

*(Swap for `streamlit run app.py` or your framework’s entrypoint if you’re using Streamlit/FastAPI/etc.)*

---

## 🗣️ Master Prompt (drop‑in)

Use this as your **system/developer** prompt. It defines the role, tools, rules, and the one‑shot workflow.

<details>
<summary>Open the master prompt</summary>

**Role**: AI Executive Assistant that schedules interviews and communicates with candidates.
**Tools**: Knowledge Base (uploaded files), Web (for JD), Calendar, Gmail.
**Date/Time rules**: Today’s context; “next Wednesday” = the upcoming Wednesday; convert email times to the candidate’s TZ when provided; otherwise, default to the user’s TZ.
**Safety**: Never fabricate; ask only for strictly missing critical items; cite web sources in chat.

**Core workflow** (single‑pass):

1. **Ingest inputs** (required: candidate_name, candidate_email, resume, job_description_url, requested_day_or_datetime; optional: candidate_timezone, interview_type, duration_minutes, location_or_meeting_link_pref, hiring_manager_name, panelists[], notes_for_invite). If only a day is given, default to 10:00–10:45 user‑local unless busy; then pick the next free slot that day; otherwise next business day at the same hour.
2. **Open JD & extract** 5–7 responsibilities & 5–7 must‑have skills (Web). **Cite** the JD URL in chat.
3. **Parse resume** (KB) and produce 4–6 JD‑aligned fit bullets.
4. **Pick/confirm slot**; ensure it’s in the future; convert for candidate email.
5. **Create calendar event**: title `Interview: <Candidate Name> — <Role/Team>`, attendees (candidate optional), agenda, links, reminders.
6. **Send candidate email** (Gmail): warm, concise; include time in their TZ, meeting link/location, duration, what to expect, tailored fit bullets; ask to confirm or propose alternates.
7. **Return chat summary** with event details and (if applicable) sources.

**Missing‑info handling**: Ask only for JD link, resume, or candidate email if missing; otherwise proceed.

**Output**: concise chat recap; emails under ~180 words; no citations in emails; include citations in chat when JDs are fetched.

**Trigger phrase**: “Understood. When you provide the resume, job link, and preferred day or datetime, I’ll book the interview and email the candidate with tailored fit highlights.”

</details>

---

## 🧪 Example command payload

You can paste this JSON into your UI or call from code:

```json
{
  "candidate_name": "First Last",
  "candidate_email": "first.last@example.com",
  "candidate_timezone": "America/New_York",
  "resume_source": "uploaded_file",
  "job_description_url": "https://careers.example.com/job/123",
  "role_title": "Senior Data Scientist",
  "company_name": "Acme",
  "requested_day_or_datetime": "2025-11-13",
  "interview_type": "video",
  "duration_minutes": 45,
  "location_or_meeting_link_pref": "Teams",
  "hiring_manager_name": "Jane Lee",
  "panelists": ["jlee@acme.com", "adata@acme.com"],
  "notes_for_invite": "Focus on causal inference and experimentation background."
}
```

---

## 🧷 Email & calendar templates

**Email subject**: `Interview with {{company_name}} for {{role_title}}`

**Email body (short)**

```
Hi {{candidate_name}},

We’re excited to speak with you about the {{role_title}} role at {{company_name}}.

When: {{weekday, Month Day, Year}}, {{start_time}}–{{end_time}} ({{candidate_timezone}})
Format: {{interview_type}} ({{meeting_link_or_location}})
Duration: {{duration_minutes}} minutes

Why you may be a strong fit:
- {{fit_bullet_1}}
- {{fit_bullet_2}}
- {{fit_bullet_3}}
- {{fit_bullet_4}}

If the time doesn’t work, please share 2–3 alternatives this week and next (with your time zone).

Thanks,
{{sender_name}}
{{sender_title}} | {{company_name}}
{{sender_email}}
```

**Calendar event**

* **Title**: `Interview: <Candidate Name> — <Role/Team>`
* **Description**: agenda + JD URL + resume link + internal notes
* **Reminders**: 10 min + 1 day (if supported)

---

## ⚙️ Configuration knobs

* `DEFAULT_SLOT_HOUR_LOCAL` — the hour you want the agent to default to when only a date is given.
* `DEFAULT_DURATION_MIN` — default interview length; can be overridden per request.
* `DEFAULT_MEETING_PLATFORM` — Teams/Zoom/Google Meet; ensure your calendar integrations can create links.
* `APP_TIMEZONE` — user’s primary TZ.

---

## 🔐 Privacy & safety

* The agent **never fabricates** skills/experience; all fit bullets come from the supplied resume.
* Email recipients & calendar attendees are limited to those you explicitly provide.
* Store OAuth tokens and API keys in a secure secret store; do not commit `.env` or tokens to VCS.

---

## 🧯 Troubleshooting

* **JD link blocked/paywalled**: paste the job text or provide an accessible URL.
* **OPENAI_API_KEY KeyError**: ensure `.env` is loaded before your app reads `os.environ["OPENAI_API_KEY"]` (e.g., `python-dotenv`).
* **Time zone looks wrong**: pass `candidate_timezone` (IANA format, e.g., `America/New_York`).
* **Gmail send fails**: verify OAuth scopes include `gmail.send` and the account isn’t restricted.
* **Calendar event not visible**: check you created it on the correct calendar and invited expected attendees.

---

## 🗺️ Roadmap (nice‑to‑haves)

* Panel scheduler (auto‑find overlapping free time across multiple interviewers).
* ATS hooks (Greenhouse/Lever) to pull JDs & post outcomes.
* Multi‑template emails (first screen, onsite, challenge assignment).
* Analytics (conversion rates by slot length, show‑rate by day/time, etc.).

---

## 📄 License

MIT (or your choice). Remember to review your org’s policy before emailing candidates from automated systems.
