"""Refresh the README from available feeds, keeping the last list during outages."""
import html
import re
import xml.etree.ElementTree as ET
from itertools import zip_longest
from pathlib import Path
from http.client import HTTPException
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

FEEDS = {
    "r/funny": ("https://www.reddit.com/r/funny/.rss", "reddit.com"),
    "r/memes": ("https://www.reddit.com/r/memes/.rss", "reddit.com"),
    "9GAG": ("https://9gagrss.com/feed/", "9gag.com"),
}
START, END = "<!-- MEMES:START -->", "<!-- MEMES:END -->"


def posts(url, domain):
    request = Request(url, headers={"User-Agent": "jrzvnn-profile/1.0 (+https://github.com/jrzvnn/jrzvnn)"})
    with urlopen(request, timeout=15) as response:
        root = ET.fromstring(response.read(2_000_000))
    items = root.findall(".//{*}entry") + root.findall(".//{*}item")
    for item in items:
        title = " ".join(item.findtext("{*}title", "").split())
        link = item.find("{*}link")
        if not title or link is None:
            continue
        href = (link.get("href") or link.text or "").strip()
        parsed = urlsplit(href)
        if parsed.scheme not in ("http", "https") or parsed.hostname not in (domain, "www." + domain):
            continue
        if parsed.netloc != parsed.hostname or re.search(r'[\s<>()\\]', href):
            continue
        label = re.sub(r'([\\\[\]*_`~])', r'\\\1', html.escape(title))
        yield title.casefold(), parsed._replace(scheme="https").geturl(), label


def refresh(path):
    feeds = []
    for name, (url, domain) in FEEDS.items():
        try:
            entries = list(posts(url, domain))
            if not entries:
                raise ValueError("no usable posts")
            feeds.append(entries)
        except (OSError, HTTPException, ValueError, ET.ParseError, LookupError) as error:
            print(f"::warning::{name} unavailable ({error})")

    links, titles = {}, set()
    for group in zip_longest(*feeds):
        for entry in group:
            if entry:
                title, url, label = entry
                if title not in titles and url not in links:
                    links[url] = f"- [{label}]({url})"
                    titles.add(title)
    if not links:
        print("Keeping the previous meme links.")
        return
    text = path.read_text()
    before, section = text.split(START)
    _, after = section.split(END)
    path.write_text(before + START + "\n" + "\n".join(list(links.values())[:5]) + "\n" + END + after)


if __name__ == "__main__":
    refresh(Path("README.md"))
