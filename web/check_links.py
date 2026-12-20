"""Check bundled web navigation and catalog links without network access."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent


def check(base, href):
    url = urlsplit(href)
    if url.netloc:
        for action in ("tree", "blob"):
            prefix = f"/random-guy-05/vec-toolkit/{action}/main/"
            if url.netloc == "github.com" and url.path.startswith(prefix):
                break
        else:
            return
        target = ROOT / unquote(url.path[len(prefix):])
    elif url.scheme or not url.path:
        return
    else:
        target = base / unquote(url.path)
    if not target.exists():
        raise FileNotFoundError(f"{base.relative_to(ROOT)} links to {href}")


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                check(self.base, value)


if __name__ == "__main__":
    pages = list(WEB.rglob("*.html"))
    for page in pages:
        parser = Links()
        parser.base = page.parent
        parser.feed(page.read_text(encoding="utf-8"))
        parser.close()
    catalog = WEB / "resource-navigator/catalog.json"
    entries = json.loads(catalog.read_text(encoding="utf-8"))
    for entry in entries:
        check(catalog.parent, entry["url"])
    print(f"Checked {len(pages)} pages and {len(entries)} catalog entries for local links.")
