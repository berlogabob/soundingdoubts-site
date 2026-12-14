# soundingdoubts.pt

Source of the Sounding Doubts website, built with [Hugo](https://gohugo.io) (extended, v0.140.2).
Plain HTML and CSS: no JavaScript, no animation. Self-hosted fonts (Cardo, Inter; OFL licences in `static/fonts/`).

- Live: https://soundingdoubts.pt (FTP deploy on every push to `main`)
- Preview: https://berlogabob.github.io/soundingdoubts-site/ (GitHub Pages, `noindex`, includes drafts and preview-only features)

Read **[HANDOFF.md](HANDOFF.md)** first: history, what is live, what waits for approval, open questions.

## Run locally

```sh
hugo server                                   # what goes live
hugo server --buildDrafts --environment preview   # what the preview shows
```

## Layout

| Path | What |
|---|---|
| `hugo.toml` | Site config: contacts, footer tools, team cascade (live) |
| `config/preview/hugo.toml` | Overrides for the preview build (team member pages on) |
| `content/` | Pages. `team/<name>/index.md` + `photo.jpg` per member, `projects/<name>/index.md` + `icon.png` |
| `layouts/` | Templates (`_default`, `team`, `projects`, partials, `robots.txt`) |
| `assets/css/main.css` | All styles |
| `static/` | Fonts, `logo.svg` (the one logo), favicons, Google verification file |
| `tools/` | Python that writes `static/logo.svg` (`sd_symbols.py`, `squircle.py`; needs shapely) |
| `design/` | `logo.figcraft` (the logo, page "logo"), `logo.png` preview, `build_logo.py`; `exports/logo-{1024,512,256,128,64}.png` (icons, avatars; `rsvg-convert -w N -h N static/logo.svg`); earlier rounds in `design/archive/` |
| `.github/workflows/` | `deploy.yml` (FTP to live), `pages.yml` (preview) |
