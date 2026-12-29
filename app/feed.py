"""Radar feed: fetch public feeds once, cache, merge, de-duplicate."""
import re, time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote_plus
import httpx
from fastapi import APIRouter, Query

def news(q):
    return f"https://news.google.com/rss/search?q={quote_plus(q + ' when:14d')}&hl=en-IN&gl=IN&ceid=IN:en"

FIELDS = {
    "students": ("Students", [news("RGPV exam OR result"), news("scholarship students India last date")]),
    "jobs": ("Jobs", [news("fresher hiring data AI India"), "https://weworkremotely.com/categories/remote-programming-jobs.rss"]),
    "govt": ("Govt & bank exams", [news("bank PO recruitment notification"), news("SSC UPSC notification")]),
    "tech": ("Developers", ["https://github.com/python/cpython/releases.atom", "https://github.com/fastapi/fastapi/releases.atom"]),
    "research": ("AI research", ["https://export.arxiv.org/rss/cs.LG"]),
    "business": ("Small business", [news("MSME scheme India"), news("GST rule change")]),
}
DEADLINE = re.compile(r"last date|deadline|apply by|closes|extended|admit card|result", re.I)
CACHE = {}
router = APIRouter()

def parse(xml):
    out = []
    for node in ET.fromstring(xml).iter():
        if node.tag.rsplit("}", 1)[-1] not in ("item", "entry"):
            continue
        d = {}
        for ch in node:
            tag = ch.tag.rsplit("}", 1)[-1]
            d.setdefault(tag, (ch.text or "").strip() or ch.get("href", ""))
        link = d.get("link", "")
        if d.get("title") and link.startswith(("http://", "https://")):
            when = d.get("pubDate") or d.get("updated") or d.get("published") or ""
            out.append({"title": " ".join(d["title"].split())[:220], "link": link, "date": iso(when)})
    return out[:25]

def iso(s):
    from datetime import datetime, timezone
    from email.utils import parsedate_to_datetime
    for f in (parsedate_to_datetime, lambda x: datetime.fromisoformat(x.replace("Z", "+00:00"))):
        try:
            d = f(s)
            return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc).isoformat()
        except (ValueError, TypeError):
            pass
    return ""

def get(url):
    hit = CACHE.get(url)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    try:
        r = httpx.get(url, timeout=12, follow_redirects=True, headers={"User-Agent": "Radar/0.1"})
        r.raise_for_status()
        items = parse(r.content)
    except Exception:
        return hit[1] if hit else None
    if len(CACHE) > 300:
        CACHE.clear()
    CACHE[url] = (time.time(), items)
    return items

@router.get("/api/fields")
def fields():
    return {k: v[0] for k, v in FIELDS.items()}

@router.get("/api/feed")
def feed(fields: str = "students,jobs", topic: list[str] = Query(default=[])):
    jobs = [(k, FIELDS[k][0], u) for k in fields.split(",") if k in FIELDS for u in FIELDS[k][1]]
    jobs += [("custom", t[:60], news(t[:60])) for t in topic[:5] if t.strip()]
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda j: get(j[2]), jobs))
    seen, items, failed = set(), [], 0
    for (key, label, _), found in zip(jobs, results):
        if found is None:
            failed += 1
            continue
        for it in found:
            norm = re.sub(r"\W", "", it["title"].lower())
            if norm not in seen:
                seen.add(norm)
                items.append({**it, "field": key, "label": label, "urgent": bool(DEADLINE.search(it["title"]))})
    items.sort(key=lambda x: x["date"], reverse=True)
    return {"items": items[:120], "failed": failed, "sources": len(jobs)}
