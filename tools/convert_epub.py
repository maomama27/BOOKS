import sys, os, json, posixpath, re, datetime
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
from markdownify import markdownify as md


def slugify(name):
    s = re.sub(r"[\\/:*?\"<>|]+", " ", name).strip()
    return re.sub(r"\s+", " ", s)


def main(epub_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    img_dir = os.path.join(out_dir, "images")
    os.makedirs(img_dir, exist_ok=True)

    book = epub.read_epub(epub_path)

    # metadata
    def meta(ns, key):
        v = book.get_metadata(ns, key)
        return v[0][0] if v else ""

    title = meta("DC", "title") or os.path.splitext(os.path.basename(epub_path))[0]
    creator = meta("DC", "creator")
    language = meta("DC", "language")

    # map href -> item
    href_map = {}
    for it in book.get_items():
        href_map[it.get_name()] = it

    # reading order from spine
    docs = []
    for entry in book.spine:
        idref = entry[0] if isinstance(entry, tuple) else entry
        it = book.get_item_with_id(idref)
        if it is not None and it.get_type() == ebooklib.ITEM_DOCUMENT:
            docs.append(it)
    if not docs:
        docs = [it for it in book.get_items() if it.get_type() == ebooklib.ITEM_DOCUMENT]

    saved_imgs = {}
    img_counter = [0]

    def save_image(img_item):
        href = img_item.get_name()
        if href in saved_imgs:
            return saved_imgs[href]
        base = posixpath.basename(href)
        img_counter[0] += 1
        name = "{:03d}_{}".format(img_counter[0], slugify(base))
        with open(os.path.join(img_dir, name), "wb") as f:
            f.write(img_item.get_content())
        saved_imgs[href] = name
        return name

    def process_doc(item):
        raw = item.get_content().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(raw, "lxml")
        doc_name = item.get_name()
        doc_dir = posixpath.dirname(doc_name)
        for img in soup.find_all("img"):
            src = img.get("src", "")
            if not src or src.startswith("data:"):
                continue
            target = posixpath.normpath(posixpath.join(doc_dir, src))
            img_item = href_map.get(target)
            if img_item is None:
                # try basename match
                bn = posixpath.basename(src)
                for h, itm in href_map.items():
                    if posixpath.basename(h) == bn:
                        img_item = itm
                        break
            if img_item is not None:
                name = save_image(img_item)
                img["src"] = "images/" + name
            if not img.get("alt"):
                img["alt"] = ""
        body = soup.body if soup.body else soup
        text_html = str(body)
        text = md(text_html, heading_style="ATX", bullets="-")
        text = re.sub(r"\n{3,}", "\n\n", text).strip()

        # chapter title: first heading
        chap_title = ""
        for tag in ("h1", "h2", "h3", "title"):
            el = soup.find(tag)
            if el and el.get_text(strip=True):
                chap_title = el.get_text(" ", strip=True)
                break
        if not chap_title:
            chap_title = "Section"
        return chap_title, text

    parts = ["# {}\n".format(title)]
    if creator:
        parts.append("> 作者：{}".format(creator))
    if language:
        parts.append("> 语言：{}".format(language))
    parts.append("> 由 EPUB 直转生成：{}\n".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M")))
    parts.append("---\n")

    chapters = []
    for idx, item in enumerate(docs, start=1):
        chap_title, text = process_doc(item)
        if not text.strip():
            continue
        # avoid duplicate top-level title line duplication: keep as-is
        parts.append("\n<!-- chapter {} : {} -->\n".format(idx, item.get_name()))
        parts.append(text)
        parts.append("\n\n---\n")
        chapters.append({
            "order": len(chapters) + 1,
            "title": chap_title,
            "doc": item.get_name(),
            "chars": len(text),
            "images": len(re.findall(r"!\[", text)),
        })

    raw_path = os.path.join(out_dir, "raw.md")
    with open(raw_path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))

    with open(os.path.join(out_dir, "chapters.json"), "w", encoding="utf-8") as f:
        json.dump(chapters, f, ensure_ascii=False, indent=2)

    with open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump({
            "title": title,
            "author": creator,
            "language": language,
            "source_epub": epub_path,
            "converted_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "chapters": len(chapters),
            "images": len(saved_imgs),
            "raw_md": "raw.md",
        }, f, ensure_ascii=False, indent=2)

    print("OK title:", title)
    print("chapters:", len(chapters), "images:", len(saved_imgs))
    print("raw chars:", sum(c["chars"] for c in chapters))
    for c in chapters:
        print("  {:>3}. [{} chars] {}".format(c["order"], c["chars"], c["title"][:70]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
