# Phero Portfolio

A responsive, semantic single-page portfolio built with HTML, CSS, and light JavaScript. It includes a hero area, about section, skills/services cards, project overlays, a validated contact form, and mobile navigation.

## Files

- `index.html` — page structure and accessible section content.
- `styles.css` — responsive layout, design tokens, alternating themes, hover states, and media queries.
- `script.js` — hamburger navigation, hero typing effect, and contact-form validation.
- `assets/` — SVG background, profile, and project artwork.
- `vercel.json` — Vercel rewrite configuration for serving the static app from `/index.html`.
- `deploy.py` — optional helper to upload build files, including assets to `Siddik73/phero` and deploy the project to Vercel when credentials are available.

## Preview locally

```bash
python3 -m http.server 4173
```

Open <http://127.0.0.1:4173/index.html> in a browser.

## Deploy

The deployment helper follows the requested GitHub + Vercel flow. It defaults to `/home/oai/share/phero` when that directory exists, otherwise it uses the current working directory.

```bash
export GITHUB_TOKEN="<github-token>"
export VERCEL_TOKEN="<vercel-token>"
python3 deploy.py
```

You can override the build directory with:

```bash
PROJECT_DIR=/path/to/build python3 deploy.py
```
