# Raccoon

A dark glass start page and app hub in one HTML file (`raccoon.html`).

## Run it on Render (page and AI chat together)
1. On render.com choose **New > Blueprint** (or **New > Web Service**) and pick this repo.
   Blueprint reads `render.yaml`. For a manual Web Service use: Runtime **Python**, Build `pip install -r requirements.txt`, Start `python relay.py`, Health check `/healthz`.
2. Optional: add `KEY_CRAX` and `KEY_HMS` under Environment so the keys stay on the server. If you skip this, the page's own keys are used.
3. Open the address Render gives you. The page and the AI chat both work there with no other setup.

The free plan sleeps after about 15 minutes idle, so the first request afterwards takes up to a minute.

## GitHub Pages page + Render relay
Pages only serves the page. To get the AI chat on the Pages copy, put your Render address in `RELAY_DEFAULT` near the top of the AI code in `raccoon.html` (for example `https://raccoon.onrender.com`), rebuild `index.html` (see below) and push. Make sure `ALLOW_ORIGINS` on Render includes your Pages address.

## Run it locally
Put `raccoon.html` and `relay.py` in one folder, run `python relay.py`, open http://127.0.0.1:8787

## Updating index.html
`index.html` is `raccoon.html` with these lines in front (doctype and meta so static hosts render it correctly):

    <!doctype html>
    <html lang="en">
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
    <style>:root{color-scheme:dark}html,body{margin:0;background:#07070d}[hidden]{display:none!important}img{max-width:100%}</style>
