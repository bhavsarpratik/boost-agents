# docs search index

Builds `site/search-index.json`, the client-side search index for the docs
site. The site's `search.js` loads the file as-is, so its shape is a contract:
`docs[]` (id, path, slug, title, top_terms, links) and `terms` (term ->
list of `[doc_id, term_frequency]`).

    python3 build_index.py docs -o site/search-index.json
    python3 -m unittest discover -s tests

Broken internal links are reported as `WARN` lines on stderr; the docs CI job
greps for them, so keep the wording stable.

CI runs the build with a 5 minute timeout (`timeout 300 python3 build_index.py ...`).

## Notes

- Front matter is a simple `key: value` block between `---` lines. `slug`
  overrides the URL slug; otherwise it is the path with `/` replaced by `-`.
- `top_terms` is the ten most frequent terms in the doc; ties keep the order
  in which the terms first appear. `search.js` shows them as result chips.
- Stopwords are dropped before indexing.
