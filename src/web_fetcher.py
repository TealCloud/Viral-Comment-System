from __future__ import annotations

from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

_TIMEOUT = 15
_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}


def fetch_post_content(url: str) -> dict:
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=_TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
    except Exception:
        return {"title": "", "body": "", "image_urls": [], "platform": _infer_platform(url), "published_at": ""}

    title = _extract_title(soup)
    body = _extract_body(soup)
    image_urls = _extract_images(soup)
    published_at = _extract_date(soup)
    platform = _infer_platform(url)

    return {
        "title": title,
        "body": body,
        "image_urls": image_urls,
        "platform": platform,
        "published_at": published_at,
    }


def _extract_title(soup: BeautifulSoup) -> str:
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        return og["content"].strip()
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return ""


def _extract_body(soup: BeautifulSoup) -> str:
    og_desc = soup.find("meta", property="og:description")
    meta_desc = soup.find("meta", attrs={"name": "description"})

    article = soup.find("article")
    container = article if article else soup.find("main") or soup.body

    if container:
        for tag in container.find_all(["script", "style", "nav", "header", "footer", "aside"]):
            tag.decompose()
        paragraphs = container.find_all("p")
        text = "\n".join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))
        if len(text) > 100:
            return text[:5000]

    if og_desc and og_desc.get("content"):
        return og_desc["content"].strip()
    if meta_desc and meta_desc.get("content"):
        return meta_desc["content"].strip()
    return ""


def _extract_images(soup: BeautifulSoup) -> list[str]:
    urls = []
    og_img = soup.find("meta", property="og:image")
    if og_img and og_img.get("content"):
        urls.append(og_img["content"])
    return urls


def _extract_date(soup: BeautifulSoup) -> str:
    for prop in ["article:published_time", "datePublished", "og:updated_time"]:
        tag = soup.find("meta", property=prop) or soup.find("meta", attrs={"name": prop})
        if tag and tag.get("content"):
            return tag["content"].strip()[:10]
    return ""


def _infer_platform(url: str) -> str:
    domain = urlparse(url).netloc.lower()
    if "reddit" in domain:
        return "Reddit"
    if "twitter" in domain or "x.com" in domain:
        return "X"
    if "weibo" in domain:
        return "Weibo"
    if "zhihu" in domain:
        return "Zhihu"
    if "xiaohongshu" in domain:
        return "Xiaohongshu"
    return domain.replace("www.", "").split(".")[0].capitalize()
