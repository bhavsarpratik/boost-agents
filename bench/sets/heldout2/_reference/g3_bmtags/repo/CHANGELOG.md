# Changelog

## 2.4.0 - unreleased
- Tags: `bm add URL --tag work --tag reading`, `bm list --tag work`;
  `bm export` writes them as the TAGS attribute. Stored as an optional `tags`
  field in the v2 format; bm 2.0-2.3 reading a shared file will drop tags when
  it rewrites it.

## 2.3.0 - 2026-09-14
- `bm export` writes Netscape bookmark HTML.

## 2.2.1 - 2026-06-02
- Atomic writes: a crash mid-save no longer truncates the file.

## 2.2.0 - 2026-04-20
- `bm rm` accepts several URLs.

## 2.0.0 - 2025-11-03
- New v2 file format with titles and added dates. v1 files are upgraded on
  the next write. bm now refuses files from a newer format version.
