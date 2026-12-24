#!/usr/bin/env python3
"""
make_live.py: build the live copy of the site from the dev copy.

Run it from the DEV repository (itoo-kram-vessu-dev). It reads the code
files, changes the five dev values to the live values, checks the result, and
writes the live files into a separate folder. You then copy that folder's
files into the live repository (itoo-kram-vessu).

It never touches data/tree.json, never edits the dev files, and never writes
anything unless you add --write.

Usage (from the repository folder):

  python tools/make_live.py                 Dry run. Shows what would change. Writes nothing.
  python tools/make_live.py --write         Writes the live files into live-build/
  python tools/make_live.py --check FOLDER  Checks a folder (for example your live
                                            repository) before you push it. Writes nothing.

Options:
  --source DIR   The dev repository folder (default: the folder above tools/).
  --out DIR      Where to write the live files (default: live-build/ inside the dev folder).

Add live-build/ to .gitignore in the dev repository so it is never committed.
No keys, tokens or codes are used or needed by this script.
"""
import argparse
import os
import re
import shutil
import sys

# The text files that make up a release. data/tree.json is never part of it.
FILES = ["tree.html", "style.css", "index.html", os.path.join("worker", "worker.js"), "install.js", "manifest.webmanifest"]

# Pictures. Copied as they are (they are not text).
IMAGES = [os.path.join("icons", n) for n in ("share.jpg", "apple-touch-icon.png", "icon-192.png", "icon-512.png")]
SITE_DEV, SITE_LIVE = "aijazitou.github.io/itoo-kram-vessu-dev/", "aijazitou.github.io/itoo-kram-vessu/"

# (what dev has, what live must have). Each dev text must appear exactly once in tree.html.
SWAPS = [
    ("repo:'itoo-kram-vessu-dev'", "repo:'itoo-kram-vessu'"),
    ("itoo-suggestions-dev.nvr4getmi.workers.dev", "itoo-suggestions.nvr4getmi.workers.dev"),
    ("TOKEN_KEY='itoo-dev-admin-token'", "TOKEN_KEY='itoo-admin-token'"),
    ("KEY_KEY='itoo-dev-admin-key'", "KEY_KEY='itoo-admin-key'"),
    ("MEMBER_KEY='itoo-dev-member'", "MEMBER_KEY='itoo-member'"),
]

# Dev only colour (blue), so the dev site can't be mistaken for live. Removed from the live files.
DEV_STYLE = re.compile(r'<style id="dev-colour">[^\r\n]*?</style>')
DEV_THEME = 'name="theme-color" content="#1F66B0"'
LIVE_THEME = {"tree.html": "#C44716", "index.html": "#A53410"}

# Home screen icons: blue in icons/ for dev, orange in icons/live/ for live.
ICONS = [os.path.join("icons", n) for n in ("apple-touch-icon.png", "icon-192.png", "icon-512.png")]
def live_source(src, img):
    return os.path.join(src, "icons", "live", os.path.basename(img)) if img in ICONS else os.path.join(src, img)

# Text that must NOT remain in any live file.
FORBIDDEN = ["itoo-kram-vessu-dev", "itoo-suggestions-dev", "itoo-dev-", "dev-colour", "#1F66B0"]

# Things that look like secrets. A live file must never contain one.
SECRET_PATTERNS = [
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
]

# What the live tree.html must say, checked after building and with --check.
LIVE_LINES = [
    ("REPO repository", re.compile(r"const REPO=\{[^}]*\}"), "repo:'itoo-kram-vessu',"),
    ("WORKER_URL", re.compile(r"const WORKER_URL='[^']*'"), "https://itoo-suggestions.nvr4getmi.workers.dev/'"),
    ("TOKEN_KEY", re.compile(r"TOKEN_KEY='[^']*'"), "TOKEN_KEY='itoo-admin-token'"),
    ("KEY_KEY", re.compile(r"KEY_KEY='[^']*'"), "KEY_KEY='itoo-admin-key'"),
    ("MEMBER_KEY", re.compile(r"MEMBER_KEY='[^']*'"), "MEMBER_KEY='itoo-member'"),
]


def read(path):
    # newline='' keeps the file's own line endings (CRLF or LF) untouched.
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def verify(files):
    """files: {relative path: text}. Returns a list of problems (empty = all good)."""
    problems = []
    for rel in FILES:
        if rel not in files:
            problems.append("missing file: " + rel)
    for rel, text in files.items():
        for bad in FORBIDDEN:
            if bad in text:
                problems.append("%s still contains '%s'" % (rel, bad))
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                problems.append("%s contains something that looks like a token. Remove it." % rel)
    tree = files.get("tree.html")
    if tree is not None:
        for label, pat, must in LIVE_LINES:
            found = pat.findall(tree)
            if len(found) != 1:
                problems.append("tree.html: expected exactly one %s line, found %d" % (label, len(found)))
            elif must not in found[0]:
                problems.append("tree.html: %s is not the live value (found: %s)" % (label, found[0]))
    return problems


def build(src):
    """Returns ({relative path: live text}, [change messages]). Stops with an error if anything is odd."""
    files = {}
    for rel in FILES:
        path = os.path.join(src, rel)
        if not os.path.isfile(path):
            sys.exit("Stopped: %s not found in %s" % (rel, src))
        files[rel] = read(path)

    tree = files["tree.html"]
    changes = []
    for dev, live in SWAPS:
        n = tree.count(dev)
        if n != 1:
            sys.exit(
                "Stopped: expected the dev text %r exactly once in tree.html, found %d.\n"
                "Either tree.html is not the dev version, or the line was edited. "
                "Nothing was written." % (dev, n)
            )
        tree = tree.replace(dev, live)
        changes.append((dev, live))
    files["tree.html"] = tree

    # worker.js holds a copy of code from tree.html (for the Daily quiz), with the browser key names.
    rel = os.path.join("worker", "worker.js")
    for dev, live in SWAPS:
        if dev in files[rel]:
            files[rel] = files[rel].replace(dev, live)
            changes.append((dev + " in " + rel, live))

    for rel in ("tree.html", "index.html"):
        if files[rel].count(SITE_DEV) != 1:
            sys.exit("Stopped: expected one preview picture address in %s. Nothing was written." % rel)
        files[rel] = files[rel].replace(SITE_DEV, SITE_LIVE)
        changes.append(("picture address in " + rel, "live address"))
    tree = files["tree.html"]
    for img in IMAGES:
        if not os.path.isfile(live_source(src, img)):
            sys.exit("Stopped: %s not found. Nothing was written." % img)

    for rel, colour in LIVE_THEME.items():
        text = files[rel]
        if len(DEV_STYLE.findall(text)) != 1 or text.count(DEV_THEME) != 1:
            sys.exit("Stopped: the dev colour lines in %s are missing or edited. Nothing was written." % rel)
        files[rel] = DEV_STYLE.sub("", text).replace(DEV_THEME, 'name="theme-color" content="%s"' % colour)
        changes.append(("dev colour in " + rel, "live colour"))
    tree = files["tree.html"]

    name = "manifest.webmanifest"
    for key, colour in (("background_color", "#A53410"), ("theme_color", "#C44716")):
        dev = '"%s":"#1F66B0"' % key
        if files[name].count(dev) != 1:
            sys.exit("Stopped: the dev colour in %s is missing or edited. Nothing was written." % name)
        files[name] = files[name].replace(dev, '"%s":"%s"' % (key, colour))
        changes.append((key + " in " + name, "live colour"))

    # Count the lines that differ from the dev file. The 5 values sit on 3 lines, the colour on 2 more.
    old_lines = read(os.path.join(src, "tree.html")).split("\n")
    new_lines = tree.split("\n")
    changed = sum(1 for a, b in zip(old_lines, new_lines) if a != b)
    if len(old_lines) != len(new_lines) or changed != 6:
        sys.exit("Stopped: expected exactly 6 changed lines in tree.html, got %d. Nothing was written." % changed)
    return files, changes


def cmd_build(src, out, do_write):
    files, changes = build(src)
    problems = verify(files)
    print("Dev folder : %s" % src)
    print("Live folder: %s" % out)
    print()
    print("Changes (5 values in tree.html, and the colour):")
    for dev, live in changes:
        print("  %s\n    -> %s" % (dev, live))
    print("The other files and the icons folder are copied unchanged.")
    print("data/tree.json is not copied.")
    print()
    if problems:
        print("PROBLEMS FOUND. Nothing was written:")
        for p in problems:
            print("  - " + p)
        return 1
    print("All checks passed on the live files.")

    if not do_write:
        print()
        print("Dry run only: nothing was written. Add --write to create the files.")
        return 0

    # Only overwrite a folder that holds nothing but our own files.
    if os.path.isdir(out):
        known = set(FILES) | set(IMAGES)
        for root, _dirs, names in os.walk(out):
            for n in names:
                rel = os.path.relpath(os.path.join(root, n), out)
                if rel not in known:
                    print("Stopped: %s already holds other files (%s). Use an empty folder with --out." % (out, rel))
                    return 1
    for rel, text in files.items():
        write(os.path.join(out, rel), text)
    for img in IMAGES:
        os.makedirs(os.path.dirname(os.path.join(out, img)), exist_ok=True)
        shutil.copyfile(live_source(src, img), os.path.join(out, img))
    print()
    print("Written to %s" % out)
    print("Next: copy everything in that folder (keeping the folders) into the live repository, run")
    print("  python tools/make_live.py --check <live repository folder>")
    print("and only then commit and push the live repository.")
    print("If worker/worker.js changed, paste it into the live Worker in Cloudflare and deploy it first.")
    return 0


def cmd_check(folder, src):
    files = {}
    for rel in FILES:
        path = os.path.join(folder, rel)
        if os.path.isfile(path):
            files[rel] = read(path)
    problems = verify(files)
    for img in IMAGES:
        if not os.path.isfile(os.path.join(folder, img)):
            problems.append("missing file: " + img)
        elif img in ICONS:
            with open(os.path.join(folder, img), "rb") as a, open(live_source(src, img), "rb") as b:
                if a.read() != b.read():
                    problems.append(img + " is not the live icon")
    print("Checking %s" % folder)
    if problems:
        print("PROBLEMS FOUND:")
        for p in problems:
            print("  - " + p)
        print("Do not push this folder.")
        return 1
    print("OK: the five live values are correct, no dev text, dev colour or token was found in the text files.")
    print("This does not look at data/tree.json.")
    return 0


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description="Build the live files from the dev files.")
    ap.add_argument("--write", action="store_true", help="write the live files (default is a dry run)")
    ap.add_argument("--check", metavar="FOLDER", help="check a folder, for example the live repository")
    ap.add_argument("--source", default=os.path.dirname(here), help="the dev repository folder")
    ap.add_argument("--out", default=None, help="folder to write the live files into")
    a = ap.parse_args()

    if a.check:
        sys.exit(cmd_check(os.path.abspath(a.check), os.path.abspath(a.source)))

    src = os.path.abspath(a.source)
    out = os.path.abspath(a.out) if a.out else os.path.join(src, "live-build")
    if os.path.normcase(out) == os.path.normcase(src):
        sys.exit("Stopped: the output folder must not be the dev folder.")
    sys.exit(cmd_build(src, out, a.write))


if __name__ == "__main__":
    main()
