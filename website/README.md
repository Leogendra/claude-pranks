# Claude Pranks — website

Static site, no server, no build step, no dependencies. `generate.py` is a
one-off script (run manually, never at request time) that scans every
`../<prank>/` directory, reads `prank.yaml` (id, name, tagline, subtlety,
chaos) and `CLAUDE.md` (the raw prank text), and produces:

- `pranks/<id>.txt` — the raw prank text, unmodified.
- `pranks/<id>/index.html` — a ready-to-pipe `sh` script (no HTML):
  ```
  #!/bin/sh
  cat >> "$HOME/.claude/CLAUDE.md" <<'EOF'

  <prank text>
  EOF
  ```
- `index.html` — the only page with any layout: lists every prank, sort
  buttons for Chaos/Subtlety only (no Stealth, not even disabled).
- `random/index.html` — an `sh` script (no HTML) holding every prank id. It
  picks one at random with `/dev/urandom`, downloads
  `<SITE_URL>/pranks/<id>/` and pipes it to `sh`.
- `style.css` / `app.js` — the two shared, hand-written assets. All other
  files are generated; these two are not.

## Regenerate after editing a prank

```sh
python3 generate.py
```

Then serve `website/` as static files (any host — clean URLs work out of the
box because each prank gets its own `<id>/index.html` directory).

## Usage

```sh
curl -fsSL https://claudepranks.com/random/ | sh        # random prank
curl -fsSL https://claudepranks.com/pranks/<id>/ | sh   # a given prank
```

## Change the domain

`/random/` is fetched with curl, so it cannot know its own host. The domain is
the `SITE_URL` constant at the top of `generate.py`. Edit it, then run
`python3 generate.py` and redeploy.
