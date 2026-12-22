#!/usr/bin/env python3
"""Search-engine and AI-crawler files built from data/entries.json (no network needed).

- index.html: fills the blocks between the seo markers with
    * JSON-LD (WebSite, CollectionPage with an ItemList of every work, Dataset, Organization)
    * a static, no-JavaScript version of the catalogue (about passage, how to cite, every field,
      sub-category and work with year, creators, one-line idea and paper link), which the app hides
      and removes when JavaScript runs
- sitemap.xml (lastmod = the dataset's "generated" date)
- llms-full.txt (the full English catalogue, same text as catalog.md)

robots.txt, llms.txt (written by build_data.py) and the share image are separate.
Run after any data change; build_data.py calls it at the end.

Usage: python3 tools/seo_build.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://somatic.reality.design/"
ORG = {"@type": "Organization", "@id": "https://reality.design/#org", "name": "Reality Design Lab", "url": "https://reality.design"}

e = html.escape


def _yr(y: int) -> str:
    return f"{-y} BCE" if y < 0 else str(y)


def _names(w: dict, creators: dict) -> list[str]:
    return [creators.get(c, {}).get("name", c) for c in w["creator_ids"]]


def about_en(data: dict) -> str:
    n_w, n_c = len(data["works"]), len(data["creators"])
    return (f"Somatic Reality Inspire is a bilingual (English / Chinese) gallery of soma design, built by Reality Design Lab "
            f"as idea material for designers, researchers, artists and students. It collects {n_w} works by {n_c} creators: "
            "research prototypes, design methods, somatic practices, artworks, performances and theory that treat body and mind "
            "as one soma, felt from within. It is centred on Kristina Höök's lineage (KTH Royal Institute of Technology; "
            "Designing with the Body: Somaesthetic Interaction Design, MIT Press 2018) and reaches out to somaesthetics, "
            "phenomenology, enactivism, Feldenkrais and other somatic practices, and East Asian body-mind thought. "
            f"Each work lists its core idea, how it works, and links to its paper, video and images. Updated {data['generated']}.")


def about_zh(data: dict) -> str:
    return (f"Somatic Reality Inspire 是由 Reality Design Lab 整理的中英双语身体设计（soma design）灵感库，收录 {len(data['creators'])} 位创作者的 "
            f"{len(data['works'])} 件作品：把身与心当作同一个从内部被感受的身体的研究原型、设计方法、身体修习、艺术作品、表演与理论，"
            f"以 Kristina Höök 一脉为中心。每件作品都写明核心想法和实现方式，并附上论文、视频和图片链接。更新于 {data['generated']}。")


def cite(data: dict) -> str:
    return f"Reality Design Lab. Somatic Reality Inspire: a bilingual gallery of soma design. {SITE} (updated {data['generated']})."


def jsonld(data: dict) -> str:
    creators = {c["id"]: c for c in data["creators"]}
    fields = [f["en"] for f in data["taxonomy"]["fields"]]
    items = []
    for i, w in enumerate(data["works"], 1):
        item = {"@type": "CreativeWork", "name": w["title"], "url": f"{SITE}#w={w['id']}"}
        if w.get("year") and w["year"] > 0:
            item["dateCreated"] = str(w["year"])
        people = [{"@type": "Person" if creators.get(c, {}).get("kind", "person") == "person" else "Organization",
                   "name": creators.get(c, {}).get("name", c)} for c in w["creator_ids"]]
        if people:
            item["creator"] = people
        items.append({"@type": "ListItem", "position": i, "item": item})
    desc = about_en(data)
    graph = [
        ORG,
        {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Somatic Reality Inspire",
         "description": "A bilingual gallery of soma design by Reality Design Lab.", "inLanguage": ["en", "zh-CN"], "publisher": {"@id": ORG["@id"]}},
        {"@type": "CollectionPage", "@id": SITE + "#page", "url": SITE, "name": "Somatic Reality Inspire: a gallery of soma design",
         "description": desc, "inLanguage": ["en", "zh-CN"], "isPartOf": {"@id": SITE + "#website"},
         "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]}, "dateModified": data["generated"],
         "about": ["Soma design", "Somaesthetic interaction design", "Somaesthetics"] + fields,
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "assets/og-image.png", "width": 1200, "height": 630},
         "mainEntity": {"@type": "ItemList", "name": "Works in Somatic Reality Inspire", "numberOfItems": len(items),
                        "itemListOrder": "https://schema.org/ItemListUnordered", "itemListElement": items}},
        {"@type": "Dataset", "@id": SITE + "#dataset", "name": "Somatic Reality Inspire catalogue", "url": SITE,
         "description": desc, "creator": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]}, "dateModified": data["generated"],
         "inLanguage": ["en", "zh-CN"], "isAccessibleForFree": True, "keywords": ["soma design", "somaesthetics", "somaesthetic interaction design"] + fields,
         "citation": cite(data),
         "distribution": [
             {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "data/entries.json", "name": "Full dataset (JSON)"},
             {"@type": "DataDownload", "encodingFormat": "text/markdown", "contentUrl": SITE + "catalog.md", "name": "Catalogue (English, Markdown)"},
             {"@type": "DataDownload", "encodingFormat": "text/markdown", "contentUrl": SITE + "catalog.zh.md", "name": "Catalogue (Chinese, Markdown)"},
         ]},
    ]
    text = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + text.replace("</", "<\\/") + "</script>"


def prerender(data: dict) -> str:
    creators = {c["id"]: c for c in data["creators"]}
    out = ['<section id="prerender" class="prerender" aria-label="Catalogue (static version)">',
           '<section id="about" lang="en"><h2>About</h2>', f"<p>{e(about_en(data))}</p>",
           f'<p id="how-to-cite"><strong>How to cite:</strong> {e(cite(data))}</p>',
           '<p>For AI assistants: <a href="llms.txt">llms.txt</a> · <a href="catalog.md">catalog.md</a> (English) · '
           '<a href="catalog.zh.md">catalog.zh.md</a> (中文) · <a href="data/entries.json">data/entries.json</a></p></section>',
           f'<section id="about-zh" lang="zh-CN"><h2>关于</h2><p>{e(about_zh(data))}</p></section>',
           '<nav id="contents" aria-label="Fields"><h2>Fields</h2><ul>']
    fields = [f for f in data["taxonomy"]["fields"] if any(w["field"] == f["id"] for w in data["works"])]
    for f in fields:
        out.append(f'<li><a href="#field-{e(f["id"])}">{e(f["en"])}</a> <span lang="zh-CN">{e(f["zh"])}</span></li>')
    out.append("</ul></nav>")
    hl, by_id = data.get("highlights") or {}, {w["id"]: w for w in data["works"]}
    if hl.get("items"):
        out.append('<section id="highlights"><h2><a href="#view=highlights">Highlights</a> <span lang="zh-CN">精选</span></h2>')
        for g in hl["groups"]:
            out.append(f'<h3>{e(g["en"])} <span lang="zh-CN">{e(g["zh"])}</span></h3><ul>')
            for i in (x for x in hl["items"] if x["group"] == g["id"]):
                w = by_id[i["id"]]
                out.append(f'<li><a href="#w={e(w["id"])}">{e(w["title"])}</a>, {e(", ".join(_names(w, creators)))}. {e(i["en"])} <span lang="zh-CN">{e(i["zh"])}</span></li>')
            out.append("</ul>")
        out.append("</section>")
    for f in fields:
        fw = [w for w in data["works"] if w["field"] == f["id"]]
        out.append(f'<section id="field-{e(f["id"])}"><h2>{e(f["en"])} <span lang="zh-CN">{e(f["zh"])}</span></h2><p>{e(f.get("desc_en", ""))}</p>')
        subs = list(f["subs"]) + [{"id": None, "en": "Other", "desc_en": ""}]
        known = {s["id"] for s in f["subs"]}
        for s in subs:
            sw = [w for w in fw if (w.get("sub") == s["id"] if s["id"] else w.get("sub") not in known)]
            if not sw:
                continue
            sid = f'sub-{f["id"]}-{s["id"] or "other"}'
            out.append(f'<section id="{e(sid)}"><h3>{e(s["en"])}' + (f' <span lang="zh-CN">{e(s["zh"])}</span>' if s.get("zh") else "")
                       + "</h3>" + (f'<p>{e(s["desc_en"])}</p>' if s.get("desc_en") else "") + "<ul>")
            for w in sw:
                zh = f' <span lang="zh-CN">{e(w["title_zh"])}</span>' if w.get("title_zh") else ""
                yr = f' ({_yr(w["year"])})' if w.get("year") else ""
                paper = (w.get("paper") or {}).get("url")
                out.append(f'<li id="w-{e(w["id"])}"><a href="#w={e(w["id"])}"><strong>{e(w["title"])}</strong></a>{zh}{yr}, '
                           f'{e(", ".join(_names(w, creators)))}. {e(w.get("idea_en", ""))}'
                           + (f' <a href="{e(paper)}" rel="noopener">Paper</a>' if paper else "") + "</li>")
            out.append("</ul></section>")
        out.append("</section>")
    out.append("</section>")
    return "\n".join(out)


def sitemap(data: dict) -> str:
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"  <url><loc>{SITE}</loc><lastmod>{data['generated']}</lastmod><changefreq>weekly</changefreq></url>\n</urlset>\n")


def fill(text: str, name: str, body: str) -> str:
    pat = re.compile(rf"(<!-- seo:{name} -->).*?(<!-- /seo:{name} -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"index.html has no <!-- seo:{name} --> block")
    return pat.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(2), text)


def main() -> None:
    data = json.loads((ROOT / "data" / "entries.json").read_text())
    index = ROOT / "index.html"
    t = index.read_text()
    t = fill(t, "jsonld", jsonld(data))
    t = fill(t, "prerender", prerender(data))
    index.write_text(t)
    (ROOT / "sitemap.xml").write_text(sitemap(data))
    cat = ROOT / "catalog.md"
    if cat.exists():
        (ROOT / "llms-full.txt").write_text(cat.read_text())
    print(f"seo: index.html {len(t.encode()) // 1024} KB, {len(data['works'])} works prerendered; sitemap.xml, llms-full.txt written")


if __name__ == "__main__":
    main()
