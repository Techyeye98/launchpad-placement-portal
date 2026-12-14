# AI-604 Launchpad: submit karne se pehle check karo

Yeh cheezein maine assume ki hain ya Sem 5 report se copy ki hain. Ek baar verify kar lo.

## Cover page / naam
- Team: **Namya Mehta (3143)**, **Fravash Gulestan (3120)**. Sahi naam, roll no aur 3rd member (agar hai) daal do (report cover + PPT slide 1 + Thank You slide).
- Guide: **Dr. Nitesh Patel**. AI-604 ka guide alag ho toh badlo.
- Cover pe "(PROJECT, AI-604)", "SEMESTER VI", "YEAR 2026-27".
- Logos, society ka naam aur footer "SASCMA English Medium College, Surat" Sem 5 report se copy hai.
- Project ka naam **Launchpad** maine rakha hai. Badalna ho toh bata dena, report/PPT/app sab mein ek saath badal dunga.

## Report content
- Hardware table (ch. 3.6) mein laptop specs (i5-13450HX, 16 GB, RTX 4050, Windows 11). Demo kisi aur laptop pe ho toh badlo.
- Python "3.14" likha hai (laptop wala). Demo laptop alag ho toh `python --version` dekh lo.
- Companies (Zentrix, CraftByte, Nimbus...), students aur jobs sab **demo data** hai (`seed_demo`), real nahi. Infosys/TCS naam sirf sample ke liye; guide ko problem lage toh fake naam kar dunga.
- Screenshots 12 Dec 2026 ke live test ke hain (Qwen 2.5 7B). Approvals screenshot ke liye Nimbus ko dobara "unapproved" kiya tha (sirf screenshot copy mein).
- Online deploy actually kiya nahi hai, sirf steps likhe hain (ch. 8.2). Viva mein link dikhana ho toh `docs/DEPLOY.md` follow karo.
- Index page numbers Word mein khol ke check karo (LibreOffice se bana hai, Word mein 1-2 page shift ho sakta hai).
- References real docs/papers hain; guide ka preferred format check kar lo.

## Demo se pehle
1. Ollama chalu ho (`ollama list` mein qwen2.5:7b dikhe).
2. `run.bat` double-click → http://127.0.0.1:8000
3. Logins (password sab ka `Demo@1234`): student **aarav**, recruiter **zentrix_hr**, TPO **tpo**.
4. Demo data reset karna ho: `python manage.py seed_demo` (purana demo data hata ke fresh daalta hai).
5. Sample resume: `demo_resumes\sample_resume.pdf` (Neel Kothari) profile pe upload karke parser dikhao.
6. Tests: `python -m pytest` → **30 passed**.

## Viva ke liye yaad rakho
- Model train nahi kiya. Match score = 70% skill overlap + 30% TF-IDF similarity (explainable). LLM (Qwen) sirf roadmap, mock interview aur JD likhne ke liye.
- Live test mein 4 bugs mile aur fix kiye (report 7.3): ordering, 4-word answer ko 6/10, "N/A" skill chip, 800px topbar.
- Poori Q&A: `docs/VIVA_QA.md`.
