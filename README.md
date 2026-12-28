# Tavenrox Packaging Machinery Website

Static website (HTML/CSS/JS, no backend) for GitHub Pages.
Brand: Tavenrox · Email: jaxmo@tavenrox.com · WhatsApp/Tel: +86 158 1185 4803

## Pages
index / products / filling-machines / capping-machines / labeling-machines /
packaging-lines / about / contact (inquiry form opens WhatsApp or email pre-filled)

## Deploy to GitHub Pages (free)
1. Create a GitHub repository, e.g. `tavenrox-site` (public).
2. Upload **all files in this folder** to the repository root (index.html must be at root).
3. Repository → Settings → Pages → Source: **Deploy from a branch** → Branch: `main`, folder `/ (root)` → Save.
4. Wait 1–2 minutes; site goes live at `https://<your-github-username>.github.io/tavenrox-site/`.

## Custom domain (tavenrox.com)
1. In your domain DNS: add A records for `@` → 185.199.108.153 / 185.199.109.153 /
   185.199.110.153 / 185.199.111.153, and CNAME `www` → `<your-github-username>.github.io`.
2. Repository → Settings → Pages → Custom domain: `www.tavenrox.com` (or `tavenrox.com`) → Save,
   then enable **Enforce HTTPS** once the certificate is issued.
3. Replace `example.com` in `sitemap.xml` and `robots.txt` with the real domain.

## Editing content
- Quick edits: edit the `.html` files directly.
- Structured edits: edit `build.py` and run `python3 build.py` to regenerate all pages
  (keeps header/footer/contact consistent). Do not edit both ways for the same change.
- Product photos: put images in `assets/img/` and reference them in the page HTML.
- Contact details live in `build.py` (EMAIL / PHONE_DISPLAY / WA) and `assets/js/main.js`.
