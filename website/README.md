# Claude Pranks — website

Static site, no server, no build step, no dependencies. `generate.py` is a
one-off script (run manually, never at request time) that scans every
`../<prank>/` directory, reads `prank.yaml` (id, name, tagline, subtlety,
chaos) and `CLAUDE.md` (the raw prank text), and produces:

- `pranks/<id>.txt` — the raw prank text, unmodified.
- `pranks/<id>/index.html` — plaintext-style page (black background, white
  text, shared `style.css`/`app.js`) whose only payload is the raw text as
  JSON; `app.js` wraps it in the bash heredoc and renders it:
  ```
  #!/bin/sh
  cat >> "$HOME/.claude/CLAUDE.md" <<'EOF'

  <prank text>
  EOF
  ```
- `index.html` — the only page with any layout: lists every prank, sort
  buttons for Chaos/Subtlety only (no Stealth, not even disabled).
- `random/index.html` — client-side random redirect (`Math.random` over the
  id list) to `/pranks/<id>/`.
- `style.css` / `app.js` — the two shared, hand-written assets. All HTML
  pages are generated; these two are not.

## Regenerate after editing a prank

```sh
python3 generate.py
```

Then serve `website/` as static files (any host — clean URLs work out of the
box because each prank gets its own `<id>/index.html` directory).
