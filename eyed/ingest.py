"""Download the source pages listed in sources.json and save their main text as markdown in data/pages/.

Run:  python -m eyed.ingest
If a page can't be fetched (offline, site blocks bots), the retriever falls back to the
snapshot in data/snapshot/ for that page, so the app still runs on a fresh machine.
"""
import json
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "pages"
HEADERS = {"User-Agent": "Mozilla/5.0 (EyeD-assistant student project; patient-education RAG)"}


def page_to_markdown(html: str, title: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form", "noscript"]):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup
    lines = [f"# {title}"]
    for el in main.find_all(["h2", "h3", "p", "li"]):
        text = " ".join(el.get_text(" ", strip=True).split())
        if not text or len(text) < 3:
            continue
        lines.append(f"## {text}" if el.name in ("h2", "h3") else text)
    return "\n".join(lines) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sources = json.loads((ROOT / "sources.json").read_text())
    ok = 0
    for s in sources:
        try:
            r = requests.get(s["url"], headers=HEADERS, timeout=30)
            r.raise_for_status()
            md = page_to_markdown(r.text, f'{s["title"]} ({s["publisher"]})')
            if len(md.split()) < 150:
                raise ValueError("too little text extracted")
            (OUT / f'{s["id"]}.md').write_text(md, encoding="utf-8")
            ok += 1
            print(f"  ok    {s['id']}  ({len(md.split())} words)")
        except Exception as e:
            print(f"  skip  {s['id']}: {e} -> using data/snapshot/{s['id']}.md")
    print(f"Fetched {ok}/{len(sources)} pages live.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
