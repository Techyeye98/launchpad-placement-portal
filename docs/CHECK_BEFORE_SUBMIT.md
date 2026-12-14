# AI-604 Launchpad: submit karne se pehle check karo

## Cover page / naam
- Team: **Namya Mehta (3143)**, **Fravash Gulestan (3120)**. Guide: **Dr. Nitesh Patel**. Galat ho toh
  `docs/build/build_report.py` (MEMBERS, GUIDE) aur `docs/build/build_ppt604.py` mein badlo, phir dono script dobara chalao.
- Cover pe "(PROJECT, AI-604)", "SEMESTER VI", "YEAR 2026-27".
- College banner (`docs/build/assets/college_banner.png`) college ka official logo hai; us mein society ke sab colleges ke naam hain, use edit mat karo.

## Report content
- Hardware table (ch. 3.9) mein laptop specs (i5-13450HX, 16 GB, RTX 4050, Windows 11, Python 3.14). Demo laptop alag ho toh `content.py` mein badlo.
- Companies (Zentrix, CraftByte, Nimbus...), students aur jobs sab **demo data** hai (`seed_demo`), real nahi.
- Screenshots `docs/build/take_screenshots.py` se fresh liye gaye hain (demo data, 1440x900).
  **Roadmap aur mock interview** wale screenshots 12 Dec 2026 ke live test (Qwen 2.5 7B) ke hain, kyunki unke liye
  model chahiye. Laptop pe Ollama chala ke `python docs/build/take_screenshots.py --with-ai` se naye le sakte ho
  (phir report ka caption "before the short-answer cap" hata dena, kyunki naya score cap ke baad ka hoga).
- Job form screenshot mein "Drafted by template" dikhta hai (screenshot ke time model band tha). `--with-ai` se lo toh Qwen ka draft aayega.
- Online deploy actually kiya nahi hai, sirf steps likhe hain (ch. 8.2). Viva mein link dikhana ho toh `docs/DEPLOY.md` follow karo.
- Index, List of Figures aur List of Tables ke page numbers LibreOffice PDF se hain. **PDF hi submit karo**; Word mein kholne pe 1-2 page shift ho sakta hai.

## Demo se pehle
1. Ollama chalu ho (`ollama list` mein qwen2.5:7b dikhe).
2. `run.bat` double-click → http://127.0.0.1:8000
3. Logins (password sab ka `Demo@1234`): student **aarav**, recruiter **zentrix_hr**, TPO **tpo**.
4. Demo data reset: `.venv\Scripts\python manage.py seed_demo`
5. Sample resume: `demo_resumes\sample_resume.pdf` (Neel Kothari) profile pe upload karke parser dikhao.
6. Tests: `.venv\Scripts\python -m pytest` → **35 passed**.

## Viva ke liye yaad rakho
- Model train nahi kiya. Match score = 70% skill overlap + 30% TF-IDF similarity (explainable). LLM (Qwen) sirf roadmap, mock interview aur JD likhne ke liye.
- Live test mein 4 bugs mile aur fix kiye (report 7.3): ordering, 4-word answer ko 6/10, "N/A" skill chip, 800px topbar.
- Final review mein 6 crash (HTTP 500) cases mile aur fix hue (report 7.4, tests T31-T35).
- Poori Q&A: `docs/VIVA_QA.md`.
