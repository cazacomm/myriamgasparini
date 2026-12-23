# Myriam Gasparini, site vitrine (brouillon)

Hypnothérapeute intégrative® et coach de santé, en visio partout en France.
Réalisé par Caza Comm. HTML/CSS/JS statique, hébergé sur GitHub Pages.

- `index.html` : la page d'accueil
- `content/blog/` : les articles, un fichier par article, écrits depuis Pages CMS (réglages dans `.pages.yml`)
- `outils/` : `build_pages.py` génère le blog, les pages de spécialité, les mentions légales et le sitemap
- `.github/workflows/site.yml` : à chaque modification, GitHub régénère le site et le met en ligne

En local : `python3 outils/build_pages.py`

**Avant la mise en ligne sur myriamgasparini.com** : retirer la balise `noindex` de index.html,
passer `DRAFT = False` dans build_pages.py, régler le domaine dans les paramètres Pages, puis pointer le DNS.
