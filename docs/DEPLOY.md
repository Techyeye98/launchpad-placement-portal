# Launchpad (AI-604): online deploy guide (free)

Demo ke liye laptop hi kaafi hai (`setup_and_run.bat`). Online link chahiye toh yeh steps follow karo. Free hai, credit card nahi lagta.

**Stack:** GitHub (code) → Render (Django web service) → Neon (free PostgreSQL) → Gemini API (LLM).

## 1. Gemini API key
1. https://aistudio.google.com/apikey pe jao, Google account se login, **Create API key**.
2. Laptop pe pehle test karo: `.env` mein
   ```
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=apni_key
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```
   Server restart karo, ek roadmap generate karo. Chal gaya toh key sahi hai. Wapas `ollama` kar sakte ho.
3. Key kabhi GitHub pe mat daalna. `.env` already `.gitignore` mein hai.

## 2. Neon database
1. https://neon.com pe sign up, **New project** (region: Singapore / closest).
2. Dashboard → **Connect** → connection string copy karo (`postgresql://...?...sslmode=require`). Yeh `DATABASE_URL` hai.

## 3. GitHub
1. GitHub Desktop → **Add local repository** → `AI-604 Placement Portal` folder → **Publish** (private rakh sakte ho).
2. Check: `db.sqlite3`, `media/`, `.env` upload nahi hone chahiye (gitignore sambhal leta hai).

## 4. Render web service
1. https://render.com → GitHub se login → **New + → Web Service** → repo select.
2. Settings:
   - Runtime: **Python 3**
   - Build command: `./build.sh`
   - Start command: `gunicorn placement.wsgi:application`
   - Instance type: **Free**
3. **Environment variables** (Advanced):
   | Key | Value |
   |---|---|
   | `SECRET_KEY` | lamba random text (zaroori: DEBUG=False pe iske bina server start nahi hoga). Banane ke liye: `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | `launchpad-xyz.onrender.com` (apna Render URL) |
   | `CSRF_TRUSTED_ORIGINS` | `https://launchpad-xyz.onrender.com` |
   | `DATABASE_URL` | Neon wali string |
   | `LLM_PROVIDER` | `gemini` |
   | `GEMINI_API_KEY` | apni key |
   | `GEMINI_MODEL` | `gemini-3.5-flash-lite` |
   | `SEED_DEMO` | `1` (pehli baar demo data ke liye; baad mein hata do) |
   | `PYTHON_VERSION` | `3.12.8` |
4. **Create Web Service**. Build ~3-5 min. `build.sh` packages install karta hai, static files collect karta hai, migrate karta hai aur `SEED_DEMO=1` ho toh demo data daalta hai.
5. URL kholo, `aarav / Demo@1234` se login karo.

## Dhyan rakho
- Free Render service 15 min idle ke baad so jaati hai. Pehli request pe ~30-60 sec lagte hain. Viva se 2 min pehle link ek baar khol lo.
- Free Render pe disk temporary hai: **uploaded resume PDFs restart pe chale jaate hain**. Parsed skills aur resume text DB (Neon) mein safe rehte hain. Report ch. 8 mein yeh limitation likha hai.
- Live site pe HTTP apne aap HTTPS pe redirect hota hai (SECURE_SSL_REDIRECT + HSTS).
- `ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS` galat ho toh "Bad Request (400)" ya "CSRF failed" aayega. URL exact copy karo, `https://` sirf CSRF wale mein.
- Gemini quota khatam ho jaye toh bhi app chalega: har AI feature ka rule-based fallback hai.
- Gemini model naam Google badalta rehta hai. Error aaye toh https://ai.google.dev/gemini-api/docs/models pe current "flash-lite" naam dekh ke `GEMINI_MODEL` badlo.

Sources: render.com/docs/free, neon.com/docs/introduction/plans (checked Dec 2026).
