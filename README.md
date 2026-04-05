# 🌸 Japanese Resume Builder
### 100% Free · AI-Powered · Bilingual · No Credit Card

---

## 🆓 Get Your FREE API Key (30 seconds)

1. Go to → **https://aistudio.google.com/app/apikey**
2. Sign in with any Google account
3. Click **"Create API Key"**
4. Copy it → paste into your `.env` file

**That's it. No credit card. No billing. 1500 free calls/day.**

---

## 🚀 Setup (5 commands)

```bash
cd japanese_resume_builder

# 1. Create virtual environment
python -m venv venv

# 2. Activate it
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Install packages
pip install -r requirements.txt

# 4. Add your free Gemini key
cp .env.example .env
# Open .env in notepad/VS Code and paste your key

# 5. Run!
python app.py
```

Open **http://localhost:5000** 🎉

---

## 📁 Project Structure

```
japanese_resume_builder/
├── app.py                    ← Flask routes
├── requirements.txt          ← Dependencies
├── .env.example              ← Copy → .env, add Gemini key
│
├── utils/
│   ├── ai_processor.py       ← Gemini AI calls (FREE)
│   └── pdf_generator.py      ← PDF export
│
├── templates/
│   ├── index.html            ← Landing page
│   ├── form.html             ← 5-step form
│   ├── processing.html       ← Loading screen
│   ├── preview.html          ← EN ↔ JP bilingual view
│   └── resume_pdf.html       ← PDF layout
│
└── static/
    ├── css/base.css
    ├── css/form.css
    ├── css/preview.css
    ├── js/main.js
    └── js/form.js
```

---

## 🆓 Free Tier Limits (Gemini)

| Item | Free Limit |
|------|-----------|
| Requests per minute | 15 |
| Requests per day | 1,500 |
| Cost | ₹0 forever |
| Credit card needed | ❌ No |

1500 calls/day = **~150 full resumes per day** for free.

---

## 🐛 Troubleshooting

**`GEMINI_API_KEY not set` error**
→ Make sure you copied `.env.example` to `.env` and added your key.

**PDF shows boxes instead of Japanese**
→ Install fonts: `sudo apt-get install fonts-noto-cjk` (Linux)
→ On Windows/Mac Japanese fonts are built-in.

**WeasyPrint error**
→ The app falls back to HTML. Open it in Chrome and press Ctrl+P to save as PDF.

**Port in use**
→ Change `PORT=5001` in your `.env` file.
