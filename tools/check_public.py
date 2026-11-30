#!/usr/bin/env python3
"""Safety check that runs before every commit (see tools/hooks/pre-commit).

Everything committed here is published in a public GitHub repository, so a commit is refused if:
  - a file looks like it holds a password, token or private key
  - a file contains a personal (free-mail) email address
  - a file from a private folder (content/, internal/) is about to be committed
  - the commit would be signed with a personal email address

Run it yourself at any time:   python3 tools/check_public.py --all
"""
import os
import re
import subprocess
import sys

PRIVATE = ("content/", "internal/", "_site/", "_internal_site/")
WORDS = re.compile(r"(?i)(token|password|passwd|secret|api[ _-]?key)\b[^\n:=]{0,20}[:=]\s*[\"']?([A-Za-z0-9_\-+/=]{20,})")
KNOWN = re.compile(r"gh[opsu]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}"
                   r"|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
MAIL = re.compile(r"(?i)[\w.+-]+@(gmail|googlemail|yahoo|hotmail|outlook|live|icloud|aol|proton|protonmail)\.[a-z.]+")


def git(*args):
    return subprocess.run(("git",) + args, capture_output=True, text=True).stdout


def text_of(path, from_index):
    """The file's text as it would be committed. Pictures, videos and very large files are skipped."""
    if from_index:
        data = subprocess.run(["git", "show", ":" + path], capture_output=True).stdout
    else:
        try:
            with open(path, "rb") as f:
                data = f.read()
        except OSError:
            return ""
    if len(data) > 1000000 or b"\0" in data[:8000]:
        return ""
    return data.decode("utf-8", "ignore")


def problems(paths, from_index):
    found = []
    for path in paths:
        if path.startswith(PRIVATE):
            found.append("%s: this file is in a private folder and must not be published." % path)
            continue
        if path == "tools/check_public.py":
            continue
        for number, line in enumerate(text_of(path, from_index).split("\n"), 1):
            m = WORDS.search(line)
            if m and re.search(r"\d", m.group(2)) and re.search(r"[A-Za-z]", m.group(2)):
                found.append("%s, line %d: looks like a %s." % (path, number, m.group(1).lower()))
            elif KNOWN.search(line):
                found.append("%s, line %d: looks like an access key." % (path, number))
            if MAIL.search(line):
                found.append("%s, line %d: contains a personal email address." % (path, number))
    return found


def main():
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    everything = "--all" in sys.argv
    if everything:
        paths = [f for f in git("ls-files", "-z").split("\0") if f]
    else:
        paths = [f for f in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split("\0") if f]
    found = problems(paths, from_index=not everything)
    if not everything:
        author = re.search(r"<([^>]*)>", git("var", "GIT_AUTHOR_IDENT"))
        if author and MAIL.search(author.group(1)):
            found.append("The commit would be signed with a personal email address. Set a private one with:\n"
                         "      git config user.email YOUR-GITHUB-NOREPLY-ADDRESS")
    if found:
        print("\nNOT COMMITTED. This repository is public, and these would be published:\n")
        for item in found:
            print("  - " + item)
        print("\nRemove them (private notes belong in internal/), then try again.\n")
        sys.exit(1)
    if everything:
        print("Checked %d files: nothing private found." % len(paths))


if __name__ == "__main__":
    main()
