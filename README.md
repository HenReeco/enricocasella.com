# enricocasella.com

A static website. You edit small text files in `entries/`; a script turns them into the pages.

## Everyday edits

Each item is one file. To add one, copy the `_template.md` in that folder, rename it, and fill it in.

| To add or change | Folder |
|---|---|
| A publication | `entries/publications/` |
| A news item | `entries/news/` |
| A lab member or alumnus | `entries/people/` |
| A course | `entries/teaching/` |
| A research project page | `entries/research/` |
| Your bio, headline, contact text, profile links | `entries/site.md` |
| Research themes | `entries/topics.md` |
| The clips and cards on the home page | `entries/home.md` |

Rules for every file:

- Fields go between the two `---` lines, one per line, as `field: value`.
- Lines starting with `#` are notes and are ignored.
- Several values in one field are separated by semicolons (authors, topics).
- To remove an item, delete its file.

You can do all of this on github.com: open the folder, choose **Add file**, paste the template, and
commit. The site rebuilds in about a minute. If a field is missing or a file name is misspelled, the
build stops and the **Actions** tab shows a message naming the file and the problem; the live site
stays as it was.

## Photos and video

Put originals anywhere outside this folder, then make web-sized copies:

    python3 tools/prepare_media.py ~/Desktop/photo.jpg news
    python3 tools/prepare_media.py ~/Desktop/clip.mov research --start 12 --length 20

This resizes, compresses, removes sound, and strips location data. It prints the name to use in an
entry, for example `news/photo.webp`. It needs Pillow (`pip install pillow`) and, for video, ffmpeg.

### Example: add a news item

    cd /Users/ebc5564/Sites/enricocasella
    cp entries/news/_template.md entries/news/2027-03-new-paper.md
    open -e entries/news/2027-03-new-paper.md     # fill in the title, date and text, then save

Then follow "Publishing an update from your computer" below. Publications, people, courses and
research projects work the same way with the template in their own folder.

## The home page

The home page media is set in `entries/home.md`:

- `hero` is the large panel under the headline: one clip or picture, or several written as
  `file | what it shows; file | what it shows`. Several clips play one after another, and dots
  under the panel show progress and let visitors jump to any clip.
- Each line starting with `##` begins a row of cards that scrolls sideways.
- Under it, one line per card:

      ![What it shows](folder/file.mp4 "Label | Headline")           a large card with text
      ![What it shows](folder/file.webp "Label | Headline | light")  the same on white, for drawings
      ![What it shows](folder/file.mp4)                              a small square, no text

- Videos play silently in a loop with no player, and only while they are on screen.
- The text in `[ ]` is not shown; it is read out to people who cannot see the picture.
- To add, remove or reorder cards or rows, add, delete or move lines. Use clips of 20 seconds or less.

Visitors get a "Pause videos" button in the corner. For visitors whose device is set to reduce
motion, the clips stay still until they press it.

To show a picture or clip beside a paper on the Publications page, add `media:` and `media_alt:`
to that publication's entry.

The headline and the three "For researchers / students / industry" boxes are in `entries/site.md`.

## Slides

Export the slides you want to share as a PDF (PowerPoint: File > Export > PDF), put the file in
`assets/slides/`, and add `slides: file-name.pdf` to a research entry. A "Slides for this project"
button appears on that project page. Check the slides for unpublished results and third-party
images before sharing them.

## Publishing an update from your computer

After adding or changing files, run these in Terminal:

    cd /Users/ebc5564/Sites/enricocasella
    python3 tools/build.py        # checks everything; fix any message it prints
    git add -A
    git commit -m "Add news item about the new paper"
    git push

The live site updates about a minute after `git push`. Useful extras:

    git status                    # what has changed since the last update
    git pull                      # run first if you also edited on github.com
    git restore entries/news/x.md # throw away your changes to one file

## Preview on your computer

    python3 tools/build.py --serve

Then open http://localhost:8000. Only Python 3 is needed.

## Clickable home page tiles and publication filters

Each tile in `entries/home.md` (and `internal/entries/home.md`) can end with `->` and where it goes:

    ![What it shows](hens/boxes.webp) -> paper: 2026-molins-turkey-hens-bodyweight
    ![What it shows](drone/behavior.mp4 "Behavior | Headline") -> publications: technology=drones, phenotype=behavior
    ![What it shows](tools/calfnet.mp4 "Open science | Headline") -> page: research/open-source
    ![What it shows](lidar/chute.mp4) -> wip

`paper:` opens the paper, `publications:` opens the publication list with those filters chosen, `page:` opens a
page on this site, and `wip` shows "Work in progress: not yet published." where the tile was clicked.

The Publications page filters by animal, technology and phenotype. The options are listed in
`entries/categories.md`; tag each publication with the `animal:`, `technology:` and `phenotype:` lines in its
file. Any filtered view can be shared as a link, for example `publications/?animal=turkeys&phenotype=behavior`.

## Public site and internal preview

The public site's project pages and results cover published work only. Its home page also shows a
few chosen clips and pictures from newer work, without results. Unpublished projects, preliminary
results and concept drawings live in `internal/`, which is never uploaded:

- `internal/entries/` has the same layout as `entries/`. A file there is added to the internal
  preview; a file with the same name as a public one replaces it there.
- `internal/media/` holds the media for those entries
  (`python3 tools/prepare_media.py FILE FOLDER --internal` saves into it).

      python3 tools/build.py --internal --serve     # internal preview at http://localhost:8001
      python3 tools/build.py --serve                # what the public sees, at http://localhost:8000

To publish a project once its paper is out: move its file from `internal/entries/research/` to
`entries/research/`, move its media from `internal/media/` to `assets/media/`, set
`status: published`, then publish as usual.

`internal/` exists only on this computer, so keep a backup of it. Never put passwords or API
tokens in any file outside `internal/` and `content/`: the GitHub repository is public.

## Safety check before every commit

The GitHub repository is public, so anything committed can be read by anyone. A check runs
automatically on every `git commit` and refuses it if a file looks like it holds a password or
token, contains a personal email address, or comes from a private folder (`content/`, `internal/`).
It prints the file and line; fix that and commit again. To run it by hand:

    python3 tools/check_public.py --all

The check is switched on for this folder. After cloning the repository on another computer, switch
it on there with `git config core.hooksPath tools/hooks`, and set the private commit address with
`git config user.email` (GitHub shows yours under Settings > Emails).

Test changes in the internal preview first (`python3 tools/build.py --internal --serve`), then look
at the public build (`python3 tools/build.py --serve`) before pushing.

## Where the site lives

- **Code and content:** https://github.com/HenReeco/enricocasella.com (public). Every `git push`
  rebuilds and publishes the site; the Actions tab there shows each build.
- **Archive:** `HenReeco/enricocasella.com-archive` is a private copy of the first version,
  kept out of public view. It can be deleted.
- **Address:** https://enricocasella.com (`www.enricocasella.com` redirects to it).
- **Domain:** registered at Name.com, using Name.com's own nameservers. Its DNS records are four `A`
  and four `AAAA` records for the root pointing at GitHub Pages, and a `CNAME` for `www` pointing
  to `henreeco.github.io`. Leave those in place.
- **Keeping it running:** renew the domain at Name.com (auto-renew is on; it expires in October
  2027 otherwise). GitHub Pages itself is free and needs no renewal.

To publish from another computer, install the GitHub command-line tool (`brew install gh`), run
`gh auth login`, then `gh repo clone HenReeco/enricocasella.com`.

## What is private

`content/` holds working notes, unpublished abstracts and original video. It is listed in
`.gitignore` and is never uploaded. Do not remove that line. Only `assets/media/` is published.

## How it is put together

- `entries/` the text you edit
- `assets/` stylesheet, script, and web-sized media
- `tools/build.py` and `tools/sitebuild/` the build script (Python standard library only)
- `internal/` unpublished entries and media, and the scripts that imported them (not uploaded)
- `_site/` the built site (created by the script, not uploaded)
