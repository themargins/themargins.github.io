# themargins.github.io

Personal site. Static, no framework. Needs `pandoc`, `python3` and `make`.

## The home page

The intro at the top comes from `home.md`: edit it and run `make`. Below it,
"Lately" lists the newest six things across Writing, Projects and the Gallery
(gallery pieces need a date in their file name to appear there).

## Music

The home page has a music section, "On repeat": a few words (from `music.md`),
your songs, and a small "Recommend a song" form.

Songs live in `music.txt`, newest at the top, one per line as `Artist — Song`.
Put an optional note on the next line, indented. Add `| <link>` after a song
to choose where it links (otherwise Apple Music). Run `make`: the first time a
song appears, its cover, year and 30-second preview (tap the cover to play) are
looked up and saved in `music/`, so later builds don't need the internet. If it
picks the wrong song, delete its entry in `music/songs.json` and run `make` again.

Recommendations go wherever `recommend_to:` in `music.md` says: your email
address (the visitor's email app opens, addressed to you) or a form service
address like `https://formspree.io/f/...`. Leave it empty to hide the form.

## Books

The home page has a books section, "On the shelf". Books live in `books.txt`,
one per line as `Author — Title`, in the order you want them shown. Put an
optional note on the next line, indented; `[links](/writing/x.html)` work there.
Add `| <link>` after a book to choose where its title links (otherwise Open Library).
Start a line with `now:` for what you're reading at the moment: it moves to the front
with a small "Reading now" label. Delete the `now:` when you finish it.
The first 9 books sit on the shelf; any more fold away under an "All N books" link
(change `SHOWN` in `build_books.py` for a different number).
Lines starting with `early:` are the books you grew up on: they appear as one line of
text under the shelf, "Where it started: …", with no covers.
Run `make`: the first time a book appears, its cover is looked up on
Open Library and saved in `books/covers/`. If no cover is found, `make` leaves a grey
placeholder there named after the book (e.g. `books/covers/albert-camus-the-stranger.png`):
save the right image over it with the same name and run `make` again. To replace a wrong
cover, save your own image as that same `.png` name; it wins over the downloaded one.

## Writing a piece

1. Add `content/your_title.md` with frontmatter:

   ```
   ---
   title: Your Title
   description: One sentence.
   date: February 9, 2026
   category: Essay
   ---
   ```

   Add `draft: true` to keep it off the site's lists while you work on it.

2. Run `make`. Each `content/*.md` becomes `writing/*.html`, and the lists on
   `/writing/` and the home page are rebuilt from the dates, newest first.

For poems, start each line with `| ` to keep the line breaks.

## Margin notes

Inside a paragraph, write `<span class="marginnote">A side remark.</span>`. On wide screens it sits in the margin; on narrow ones it drops below the paragraph.

## Adding to the Gallery

1. Drop an image into `art/images/`, named with the date and a title:
   `2026-10-07-morning-light.jpg` shows as *Morning light*, Oct 7, 2026.
   The date is optional; it's shown under the title.
2. Optional caption: a text file with the same name,
   `2026-10-07-morning-light.txt`. A blank line starts a new paragraph.
   `[links](https://...)` work there.
3. Run `make`.

The Gallery shows pieces newest upload first. `art/uploaded.txt` remembers the order
they were added (`make` adds new ones itself); move a line there to change where a
piece sits.

`art/groups.txt` arranges the page into groups, each with a heading, a short
introduction and a layout. New pieces go under Photographs by themselves; to put
one somewhere else, add its file name to that group.

Use .jpg, .png, .gif or .webp. Photos straight from an iPhone (.heic) are fine:
`make` turns each one into a .jpg of the same name, 2000px on the long side, with
the GPS location removed. The .heic stays in the folder but is never committed.
It uses the Mac's built-in `sips`; `pip3 install pillow pillow-heif` is optional.

Other images are published as they are, so export them at about 2000px on the
long side; `make` warns about files over 1.5 MB.

## Projects

Each project is a folder: `projects/mimic/index.md`, with its photos and videos
next to it. `make` builds `index.html` in the same folder and lists every project
on `/projects/` (ongoing ones first, then by `updated`). Frontmatter:

   ```
   ---
   title: MIMIC
   description: One sentence.
   status: ongoing
   started: September 2026
   updated: October 15, 2026
   ---
   ```

Add `draft: true` to keep it off the list. To update a project, add a dated
line under its `## Updates` heading and change `updated:`.

In the text:

- `![Caption](photo.jpg)` is a photo (.heic is converted, like the Gallery).
- `![Caption](clip.mov)` is a video. `make` converts .mov to a small .mp4 that
  every browser plays, removes the location and other metadata, and grabs a
  poster frame. The .mov stays in the folder but is never committed.
  Needs ffmpeg: `brew install ffmpeg`.
- `![Caption](clip.mov){.loop}` is a silent, autoplaying loop.
- `![Caption](https://youtu.be/...)` embeds a YouTube (or Vimeo) video. Use this
  for anything long; `make` warns when a clip gets big.
- `::: todo` ... `:::` makes a dashed reminder box, and `[text]{.tbd}` greys out
  a note to fill in later. Handy while drafting.

## Preview

`make serve`, then open http://localhost:8000. Paths start with `/`, so opening files directly from disk won't load the styles.
