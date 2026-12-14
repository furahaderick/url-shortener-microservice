from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag


def _meta(soup: BeautifulSoup, **attrs) -> str | None:
    tag = soup.find("meta", attrs=attrs)
    if not isinstance(tag, Tag):
        return None

    content = tag.get("content")
    if isinstance(content, str):
        cleaned = content.strip()
        return cleaned or None
    if isinstance(content, list):
        cleaned = " ".join(str(part) for part in content).strip()
        return cleaned or None

    return None


def parse_metadata(html: str, base_url: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    title = _meta(soup, property="og:title")
    if not title and soup.title and soup.title.string:
        title = soup.title.string.strip()

    description = _meta(soup, property="og:description") or _meta(
        soup, name="description"
    )

    favicon = None
    for link in soup.find_all("link", href=True):
        rel = link.get("rel") or []
        if isinstance(rel, str):
            rel = [rel]
        if any(r.lower() in ("icon", "shortcut") for r in rel):
            href = link.get("href")
            if isinstance(href, list):
                href = href[0] if href else None
            if href:
                favicon = urljoin(base_url, href)
                break
    if not favicon:
        favicon = urljoin(base_url, "/favicon.ico")

    return {"title": title, "description": description, "favicon": favicon}
