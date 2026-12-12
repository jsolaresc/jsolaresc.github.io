# jsolaresc.github.io

Portfolio of Joaquín Solares Costa, served by GitHub Pages. Static HTML, CSS and JS, no framework.

- `index.html`, `project/<slug>/index.html`, `404.html`: generated pages (don't edit by hand)
- `data/home.json`: home content (intro, project cards and filters, experience, skills)
- `content/<slug>.json`: case study content, imported once from the old Framer site
- `assets/`: CSS, JS, fonts and optimized images
- `tools/build.py`: generates the pages: `python3 tools/build.py` (needs Pillow and ffmpeg)
- `tools/cv/render.py`: generates the CV in English and Spanish (`python3 tools/cv/render.py`, needs Playwright); copy the PDFs from `tools/cv/out/` to `cv/`
- `tools/import.mjs`: one-time import from jsolaresc.framer.ai (run by `.github/workflows/import.yml`)

## Custom domain

Add a `CNAME` file with the domain (for example `jsolaresc.com`), point the domain's DNS to GitHub Pages, and turn on "Enforce HTTPS" in Settings → Pages.
