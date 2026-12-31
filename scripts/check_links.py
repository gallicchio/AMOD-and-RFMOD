#!/usr/bin/env python3
"""Does every link and picture in the Markdown pages lead somewhere?  Files, folders and #anchors inside this repository;
web addresses are only counted.  An anchor is a heading's, made as GitHub makes it, or an <a id="...">.

    python3 scripts/check_links.py [page.md ...]        default: README.md, docs/*.md, revA/README.md and the other READMEs
"""
import glob, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def anchors(path, seen={}):                                                      # noqa: B006    a cache
    if path not in seen:
        out, count = set(), {}
        text = re.sub(r"```.*?```", "", open(path, encoding="utf-8").read(), flags=re.S)
        for h in re.findall(r"^#{1,6}\s+(.+?)\s*#*$", text, re.M):
            h = re.sub(r"<[^>]+>", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h)).replace("`", "").replace("*", "")
            a = re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")
            n = count.get(a, 0); count[a] = n + 1
            out.add(a if not n else "%s-%d" % (a, n))
        seen[path] = out | set(re.findall(r'<a\s+(?:id|name)="([^"]+)"', text))
    return seen[path]


def main():
    tracked = set(subprocess.run(["git", "-C", ROOT, "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True).stdout.split("\n"))
    pages = [os.path.abspath(p) for p in sys.argv[1:]] or [os.path.join(ROOT, p) for p in sorted(tracked) if p.endswith("README.md") or re.fullmatch(r"docs/[^/]+\.md|[A-Z_]+\.md", p)]
    bad, inside, web = [], 0, 0
    for page in pages:
        if not os.path.exists(page):
            continue
        text = re.sub(r"```.*?```", "", open(page, encoding="utf-8").read(), flags=re.S)
        text = re.sub(r"`[^`\n]*`(?!\])", "", text) if "](" in text else text
        for link in re.findall(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", text) + re.findall(r'(?:href|src)="([^"]+)"', text):
            if re.match(r"[a-z]+:", link):
                web += 1
                continue
            inside += 1
            f, _, a = link.partition("#")
            to = os.path.normpath(os.path.join(os.path.dirname(page), f)) if f else page
            rel = os.path.relpath(to, ROOT)
            if not os.path.exists(to):
                bad.append("%s: %s: no such file" % (os.path.relpath(page, ROOT), link))
            elif os.path.isfile(to) and rel not in tracked and not rel.startswith(".."):
                bad.append("%s: %s: git ignores the file, so it is missing on GitHub" % (os.path.relpath(page, ROOT), link))
            elif a and to.endswith(".md") and a not in anchors(to):
                bad.append("%s: %s: no such heading" % (os.path.relpath(page, ROOT), link))
    print("\n".join(sorted(set("  " + b for b in bad))))
    print("LINKS %s: %d pages, %d links inside the repository, %d broken; %d web addresses not tried" % ("BROKEN" if bad else "OK", len(pages), inside, len(set(bad)), web))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
