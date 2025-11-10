
# Yoga Teacher Coach · Streamlit App

Interactive study and teaching companion for yoga trainees and teachers.
Ask questions about poses, sequencing, and yoga history; the app answers using your **Library documents** (vector store) and, optionally, reputable **web sources**—with clear citations and safety notes.

> 💡 Designed to prioritize your uploaded documents first, and fall back to the web when needed.

---

## ✨ Features

* **Chat UI** with memory of the conversation.
* **Source hierarchy:** Library → Web (configurable).
* **Citations** clearly marked as `Library` or `Web`.
* **Pose breakdowns** (cues, benefits, regressions/progressions, contraindications).
* **History/philosophy summaries** with references.
* **Configurable system prompt** via `prompt.txt`.
* **Env-based credentials** loaded with `python-dotenv`.

---

## 🧱 Architecture (at a glance)

* **Streamlit** front end (`app.py`)
* **Agents module** (e.g., `Agent`, `Runner`, `FileSearchTool`, `WebSearchTool`)
* **Vector store / Library** (identified by `VECTOR_STORE_ID`)
* **OpenAI API** (or compatible provider) for LLM calls
* **Prompt file**: `prompt.txt` (role & behavior instructions)

---

## ✅ Requirements

* Python 3.10+
* A virtual environment (recommended)
* Accounts/keys for:

  * `OPENAI_API_KEY` (or your chosen model provider)
  * `VECTOR_STORE_ID` (ID for your vector store / “Library”)

Suggested `requirements.txt` (adjust to your stack):

```txt
streamlit>=1.37
python-dotenv>=1.0
openai>=1.40  # or your chosen client lib
# plus whatever your `agents` module needs
```

---

## 🚀 Quickstart

1. **Clone & create env**

```bash
git clone <your-repo-url>
cd <your-repo>
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. **Create `.env`**

```env
# Required
OPENAI_API_KEY=sk-...
VECTOR_STORE_ID=vs_...

# Optional (examples)
MODEL_NAME=gpt-4o-mini
# STREAMLIT_SERVER_PORT=8501
```

> The app uses `load_dotenv(find_dotenv(), override=True)`, so it will load the **nearest** `.env` file (e.g., project root). If you keep `.env` in a subfolder (like “week 2/.env”), it will still be discovered.

3. **(Optional) Edit `prompt.txt`**
   Customize the assistant’s role, style, and tool policy.

4. **Run**

```bash
streamlit run app.py
```

Open the local URL shown in the terminal.

---

## 🧭 How to Use

* Set your **knowledge sources** in the sidebar:

  * ✅ **Library** (uses `FileSearchTool` → vector store)
  * ✅ **Web** (uses `WebSearchTool`)
* Ask questions in natural language:

  * “Break down **Trikoṇāsana**: alignment, key actions, common errors.”
  * “Summarize the **kleshas** in plain English with citations.”
  * “Give a **45-minute beginner sequence** with timings and props.”

**Citations** appear inline/at the end.

* `Source: Library — "<Document Title>", p./L#`
* `Source: Web — Site/Author, "Page Title" (Date)`

---

## ⚠️ Safety Notes (built-in)

* Educational guidance only; **no medical advice**.
* Flags contraindications (e.g., pregnancy, glaucoma, hypertension).
* Will acknowledge uncertainty or missing data instead of guessing.

---

## 🧰 Environment Variables

| Variable          | Required | Description                                           |
| ----------------- | -------- | ----------------------------------------------------- |
| `OPENAI_API_KEY`  | ✅        | API key for your LLM provider                         |
| `VECTOR_STORE_ID` | ✅        | Identifier for your Library/vector store              |
| `MODEL_NAME`      | ❌        | Model override (e.g., `gpt-4o-mini`)                  |
| others…           | ❌        | Add any additional keys your `agents` module requires |

---

## 📂 Project Structure (example)

```
.
├── app.py
├── prompt.txt
├── app.py              # your Agent, Runner, FileSearchTool, WebSearchTool, etc.
├── requirements.txt
└── .env
```

---

## 🧪 Troubleshooting

**`KeyError: 'OPENAI_API_KEY'` or “No API key found.”**

* Ensure `.env` exists and contains `OPENAI_API_KEY`.
* Verify you launched the app **from the folder that contains** (or is above) `.env`.
* The app uses `find_dotenv()` to locate the nearest `.env`. If your `.env` lives in `week 2/.env`, it should still load. If not, move `.env` to the repo root.

**“Please select at least one source.”**

* In the sidebar, enable **Library** and/or **Web**.

**`prompt.txt file not found`**

* Create a `prompt.txt` in the app directory, or adjust `load_instructions()` to a default string.

**Vector store not connecting**

* Double-check `VECTOR_STORE_ID`.
* Confirm your `FileSearchTool` is configured to use that ID and has access to your embedded docs.

---

## 🛫 Deployment

* **Streamlit Community Cloud** (quickest)
* **Docker/Cloud Run/Heroku/Azure App Service**

  * Supply environment variables as managed secrets.
  * Mount or bake `prompt.txt` into the image.
  * Ensure outbound network for web search (if enabled).

---

## 📜 License

MIT (or your preferred license)

---

## 🙏 Credits

Built with ❤️ using Streamlit, `python-dotenv`, and a custom agents toolkit.

> *Namaste — May your practice bring you peace and strength 🕉️*
