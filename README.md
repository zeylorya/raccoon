# Raccoon

A dark glass start page and app hub in one HTML file (`raccoon.html`).

## Use it online (GitHub Pages)
`index.html` is `raccoon.html` with a doctype so it renders correctly on a static host. Everything works there except the AI chat, which needs the relay below.

## Run it locally with the AI chat
1. Put `raccoon.html` and `relay.py` in the same folder.
2. Run `python relay.py` (or `python3 relay.py`).
3. Open http://127.0.0.1:8787

## Updating the Pages copy
`index.html` must be rebuilt from `raccoon.html` whenever `raccoon.html` changes: prepend the doctype/meta header lines that are at the top of `index.html`.
