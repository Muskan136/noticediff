# Radar
Pick your fields or type a topic and get one feed of updates. No links to paste.

![Home](docs/home.png)

## Features
- Six fields plus your own topics, from Google News RSS, job, release and research feeds
- Merged, de-duplicated feed, cached for 15 minutes
- Search, "dates and results" filter, saved items and "new" badges (kept in your browser)
- Setup questions (role, field, place, English or Hindi topic news) and a daily top-five brief
- "Why it matters" AI notes from the headline (needs `GROQ_API_KEY` and `GROQ_MODEL`)
- Deadline list with calendar-file reminders, stored in your browser
- Page and PDF change tracking at `/watch.html`
- 3D carousel and motion, with reduced-motion support

## Run
```bash
pip install -r requirements.txt
ADMIN_KEY=choose-a-long-secret uvicorn app.main:app
```

## Limits
News results are not official notices. No accounts or push alerts yet. The cache is per server process.
External feeds need checking on the deployed site.
