# bm - tiny bookmark manager

    bm add https://example.com --title "Example" --tag work --tag reading
    bm list
    bm list --tag work              # only bookmarks tagged "work" (repeat --tag to AND)
    bm rm https://example.com
    bm export > bookmarks.html      # Netscape format, imports into any browser

Bookmarks live in `~/.bm.json` (override with `BM_FILE=/path/to/file`).

`bm list` prints one `url<TAB>title` line per bookmark, oldest first, so it
pipes cleanly into fzf / awk / cut. Please keep that stable; people script it.

## The bookmarks file

Most people keep `~/.bm.json` in Dropbox/iCloud and use it from several
machines, which are not always on the same bm release. bm refuses to open a
file whose `version` is newer than it understands (rather than rewriting it
and losing data), so think twice before changing the file format.

* v1 (bm 1.x): a JSON list of URL strings.
* v2 (bm 2.0+): `{"version": 2, "bookmarks": [{"url", "title", "added"}]}`.
  Since bm 2.4 an entry may also carry an optional `"tags": [...]` list. It is
  only written for tagged bookmarks. bm 2.0-2.3 can still read these files but
  drops the tags if it rewrites the file (add/rm), so upgrade every machine
  that shares the file before relying on tags.

v1 files are read transparently and rewritten as v2 on the next change.

## Development

    python3 -m unittest discover -s tests
