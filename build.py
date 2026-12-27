"""Checks data/*.json and builds index.html + sw.js from src/.

Run after every change in data/ or src/:   python build.py
Uses only the Python standard library.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEASONS = {"podzim", "zima", "jaro", "leto"}


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def check(activities, lessons, book, art):
    errors = []
    bad = errors.append
    book_pages = {p["bookPage"]: p for p in book["pages"]}

    ids = [a["id"] for a in activities]
    for i in {i for i in ids if ids.count(i) > 1}:
        bad(f"duplicate activity id: {i}")
    for a in activities:
        where = f"activity {a['id']}"
        for key in ("title", "prompt", "hint", "answer"):
            if not a.get(key):
                bad(f"{where}: missing {key}")
        if a["kind"] not in ("quiz", "talk", "walk"):
            bad(f"{where}: unknown kind {a['kind']}")
        if not a["seasons"] or not set(a["seasons"]) <= SEASONS:
            bad(f"{where}: bad seasons {a['seasons']}")
        missing = [p for p in a["sourcePages"] if p not in book_pages]
        if missing or not a["sourcePages"]:
            bad(f"{where}: bad source pages {a['sourcePages']}")
        elif a["topic"] != book_pages[a["sourcePages"][0]]["topic"]:
            bad(f"{where}: topic {a['topic']} does not match page {a['sourcePages'][0]}")
        if a["kind"] == "quiz":
            opts = [o["id"] for o in a.get("options", [])]
            texts = [o["text"] for o in a.get("options", [])]
            if len(opts) < 2 or len(set(opts)) != len(opts) or len(set(texts)) != len(texts):
                bad(f"{where}: options must be at least two and unique")
            if a.get("correctOptionId") not in opts:
                bad(f"{where}: correctOptionId is not among the options")
        if a["kind"] == "walk" and not a.get("fallback"):
            bad(f"{where}: walk card needs a fallback")
        if a.get("art") and a["art"] not in art:
            bad(f"{where}: unknown drawing {a['art']}")

    covered = [p for l in lessons["lessons"] for p in l["pages"]]
    if sorted(covered) != sorted(book_pages):
        bad("lessons must cover every book page exactly once")
    used = [g for l in lessons["lessons"] for g in l["games"]]
    if sorted(used) != sorted(lessons["games"]):
        bad("every game must belong to exactly one lesson")
    for l in lessons["lessons"]:
        for c in l["cards"]:
            if c.get("art") and c["art"] not in art:
                bad(f"lesson {l['id']}: unknown drawing {c['art']}")
            if c["text"].count("**") % 2:
                bad(f"lesson {l['id']}: unpaired ** in: {c['text']}")
        if not any(a["kind"] != "walk" and a["sourcePages"][0] in l["pages"] for a in activities):
            bad(f"lesson {l['id']}: no questions")
    for gid, g in lessons["games"].items():
        if g["type"] == "sort":
            bins = {b["id"] for b in g["bins"]}
            words = [w for w, _ in g["items"]]
            if {b for _, b in g["items"]} != bins or len(set(words)) != len(words):
                bad(f"game {gid}: items and bins do not match")
        elif g["type"] == "pairs":
            for side in (0, 1):
                vals = [p[side] for p in g["pairs"]]
                if len(set(vals)) != len(vals):
                    bad(f"game {gid}: ambiguous pair")
    for h in lessons["herbar"]:
        if h["id"] not in art:
            bad(f"herbarium {h['id']}: missing drawing")
    if set(lessons["hledacka"]) != SEASONS:
        bad("hledacka must have all four seasons")
    return errors


def main():
    base, more = load("aktivity.json"), load("aktivity-navic.json")
    lessons, book = load("lekce.json"), load("ucebnice.json")
    activities = base["activities"] + more["activities"]
    template = (ROOT / "src" / "app.html").read_text(encoding="utf-8")
    worker = (ROOT / "src" / "sw.js").read_text(encoding="utf-8")
    block = template[template.index("const ART = {"):template.index("const art =")]
    art = set(re.findall(r"^  (\w+)\(\) \{", block, re.M))

    errors = check(activities, lessons, book, art)
    if errors:
        print("Data check failed:")
        for e in errors:
            print(" -", e)
        return 1

    data = {
        "activities": activities,
        "lessons": lessons["lessons"],
        "games": lessons["games"],
        "herbar": lessons["herbar"],
        "hledacka": lessons["hledacka"],
        # only what the parent page shows; author notes stay in data/
        "pages": [{k: p[k] for k in ("bookPage", "title", "facts", "english")} for p in book["pages"]],
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    static = b"".join(p.read_bytes() for p in sorted([ROOT / "manifest.webmanifest", *(ROOT / "icons").glob("*.png")]))
    version = hashlib.sha256((template + worker + blob).encode("utf-8") + static).hexdigest()[:8]

    html = template.replace("/*__DATA__*/", blob).replace("__VERSION__", version)
    (ROOT / "index.html").write_text(html, encoding="utf-8", newline="\n")
    (ROOT / "sw.js").write_text(worker.replace("__VERSION__", version), encoding="utf-8", newline="\n")
    kinds = {k: sum(a["kind"] == k for a in activities) for k in ("quiz", "talk", "walk")}
    print(f"OK, version {version}: {len(activities)} cards {kinds}, {len(lessons['lessons'])} lessons, "
          f"{len(lessons['games'])} games, index.html {len(html.encode('utf-8')) // 1024} kB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
