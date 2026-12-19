import datetime as dt
import json
import os
import urllib.request
from urllib.parse import quote
from zoneinfo import ZoneInfo

import feedparser

WEBHOOK_URL = os.environ["WEBHOOK_URL"]
NEWS_QUERY = os.getenv("NEWS_QUERY", "").strip()
MAX_ITEMS = 8


def feed_url() -> str:
    if NEWS_QUERY:
        return (
            "https://news.google.com/rss/search?q="
            f"{quote(NEWS_QUERY)}&hl=ja&gl=JP&ceid=JP:ja"
        )
    return "https://news.google.com/rss?hl=ja&gl=JP&ceid=JP:ja"


def main():
    entries = feedparser.parse(feed_url()).entries[:MAX_ITEMS]
    now = dt.datetime.now(ZoneInfo("Asia/Tokyo"))
    title = f"📰 ニュース {now:%m/%d %H:%M}"
    if NEWS_QUERY:
        title += f"({NEWS_QUERY})"
    lines = []
    for e in entries:
        source = e.get("source", {}).get("title", "")
        suffix = f" - {source}" if source else ""
        lines.append(f"・[{e.title}]({e.link}){suffix}")
    desc = "\n".join(lines) or "ニュースを取得できませんでした。"
    payload = {"embeds": [{"title": title, "description": desc[:4000], "color": 0x3498DB}]}
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "news-webhook/1.0"},
    )
    urllib.request.urlopen(req)


if __name__ == "__main__":
    main()
