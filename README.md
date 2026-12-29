# NoticeDiff
Watches official web pages (exam, scholarship, scheme notices) and shows the old text beside the new.

**Live link:** https://noticediff.onrender.com

![Home](docs/home.png)
![Changes (sample data)](docs/changes.png)

![3D comparison](docs/story.png)

*Screenshots use made-up sample data.*

## Features
- Watch HTML pages and text-based PDFs (not scanned images), checked on demand and on a timer while the server is awake
- Line-by-line before and after, with keyword-based "possibly important" tags
- Optional AI summary (Groq)
- Admin key for adding and checking pages; internal addresses are blocked
- Scroll-driven 3D comparison, a live in-browser diff demo, filters, smooth scrolling and reduced-motion support

## Stack
FastAPI, SQLAlchemy (SQLite or PostgreSQL), HTML/JavaScript, Three.js, GSAP, Lenis

## Run
```bash
pip install -r requirements.txt
ADMIN_KEY=choose-a-long-secret uvicorn app.main:app --reload
```
Open http://localhost:8000. Tests: `pip install pytest && python -m pytest`

## Deploy (Render)
New → Blueprint → select this repo. Set `ADMIN_KEY`. Set `DATABASE_URL` to a PostgreSQL URL, or data is lost on restart.
`GROQ_API_KEY` and `GROQ_MODEL` are optional.

## Not yet built
User accounts, email alerts, Scanned PDFs, pages that need JavaScript, reliable timed checks on a sleeping free server.
