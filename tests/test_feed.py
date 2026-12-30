from app import feed

RSS = b"<rss><channel><item><title>Exam last date</title><link>https://x.in/1</link><pubDate>Mon, 28 Dec 2026 10:00:00 GMT</pubDate></item><item><title>Bad</title><link>javascript:alert(1)</link></item></channel></rss>"


def test_parse_and_dedupe(monkeypatch):
    monkeypatch.setattr(feed, "get", lambda u: feed.parse(RSS))
    out = feed.feed(fields="students,jobs", topic=[])
    assert len(out["items"]) == 1 and out["items"][0]["urgent"]
    assert out["items"][0]["date"].startswith("2026-12-28")


def test_why_rejects_unknown_links():
    import pytest
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as e:
        feed.why(feed.Ask(link="https://evil.example/x"))
    assert e.value.status_code == 404
