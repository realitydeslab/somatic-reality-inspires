#!/usr/bin/env python3
"""Tell IndexNow search engines (Bing, Yandex, Seznam, Naver…) about every URL in the live sitemap.xml.
Run after a publish is live. Stdlib only.

Usage: python3 tools/indexnow.py [https://somatic.reality.design]
"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

KEY = "3270cca7e9ed6df965bbdca2cbdec689"
SITE = (sys.argv[1] if len(sys.argv) > 1 else "https://somatic.reality.design").rstrip("/")
UA = {"User-Agent": "indexnow-submit/1.0"}


def main() -> None:
    host = urlparse(SITE).netloc
    with urllib.request.urlopen(urllib.request.Request(f"{SITE}/sitemap.xml", headers=UA), timeout=30) as r:
        root = ET.fromstring(r.read())
    urls = [loc.text.strip() for loc in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if loc.text]
    body = json.dumps({"host": host, "key": KEY, "keyLocation": f"https://{host}/{KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                 headers={**UA, "Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    print(f"IndexNow: HTTP {status}, {len(urls)} URLs sent")
    sys.exit(0 if status in (200, 202) else 1)


if __name__ == "__main__":
    main()
