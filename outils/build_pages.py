"""Génère tout le site à partir des contenus : blog, spécialités, mentions légales, sitemap.
Lancé automatiquement par GitHub à chaque modification. En local : python3 outils/build_pages.py
"""
from pathlib import Path
import datetime, html, json, re, shutil, unicodedata
from specialites import SPECIALITES, URGENCE

SITE = Path(__file__).resolve().parent.parent
DOMAIN = "https://www.myriamgasparini.com"
RESALIB = "https://www.resalib.fr/praticien/104241-myriam-gasparini-hypnotherapeute-paris"
VERSION = "7"  # à augmenter à chaque changement de CSS ou JS (évite le vieux cache)
DRAFT = True  # True = noindex tant que le site est en brouillon

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]

def fr_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MOIS[int(m)-1]} {y}"

def header(root, home=False):
    """En-tête commun : menu ordi avec sous-menu Spécialités, et menu mobile."""
    a = "" if home else root
    spe = "".join(f'<a href="{root}{x["slug"]}/">{x["nom"]}</a>' for x in SPECIALITES)
    liens = f'''<a href="{a}#accompagnement">Mon approche</a>
      <a href="{a}#seances">Séances</a>
      <a href="{a}#myriam">Qui suis-je</a>
      <a href="{a}#avis">Témoignages</a>
      <a href="{root}blog/">Blog</a>'''
    return f"""<header class="site-header" id="top">
  <div class="wrap">
    <a class="brand" href="{"#top" if home else root}">Myriam Gasparini</a>
    <nav class="nav" aria-label="Navigation principale">
      <div class="nav-drop"><a href="{a}#pour-qui">Spécialités</a><div class="nav-sub">{spe}</div></div>
      {liens}
    </nav>
    <a class="btn btn-primary header-cta" href="{RESALIB}" target="_blank" rel="noopener">Rendez-vous</a>
    <details class="menu">
      <summary aria-label="Menu"><i></i><i></i></summary>
      <nav aria-label="Menu mobile">
      {spe}
      <hr>
      {liens}
      </nav>
    </details>
  </div>
</header>"""

def page(*, title, desc, path, root, body, jsonld=None, float_auto=False):
    robots = '<meta name="robots" content="noindex, nofollow">' if DRAFT else ""
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/")}</script>' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  {robots}
  <link rel="canonical" href="{DOMAIN}/{path}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{DOMAIN}/images/og-myriam-gasparini.jpg">
  <meta name="theme-color" content="#f7f3ee">
  <link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}css/style.css?v={VERSION}">
  {ld}
</head>
<body>
{header(root)}
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <span>© 2026 Myriam Gasparini · Hypnothérapeute en visio, partout en France</span>
    <nav aria-label="Liens de pied de page">
      <a href="{root}">Accueil</a>
      <a href="{root}blog/">Blog</a>
      <a href="{root}mentions-legales/">Mentions légales</a>
    </nav>
  </div>
</footer>
<div class="float-cta{"" if float_auto else " show"}"{' id="float-cta"' if float_auto else ""}>
  <a class="btn btn-light" href="{RESALIB}" target="_blank" rel="noopener">Prendre rendez-vous</a>
  <a class="btn btn-outline-light call" href="tel:+33660775761" aria-label="Appeler Myriam Gasparini">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>
  </a>
</div>
<script src="{root}js/main.js?v={VERSION}" defer></script>
</body>
</html>
"""

CTA = f"""
<aside class="article-cta">
  <h2>Vous vous reconnaissez&#8239;?</h2>
  <p>Toutes mes séances ont lieu en visio, partout en France.</p>
  <a class="btn btn-primary" href="{RESALIB}" target="_blank" rel="noopener">Prendre rendez-vous</a>
</aside>
<p class="disclaimer">Cet article est informatif. L'accompagnement en hypnose et en coaching de santé ne remplace pas un suivi médical.</p>
"""

# ------------------------------------------------------------------ articles
# Un fichier JSON par article dans content/blog/, écrits par Myriam depuis Pages CMS.
def slugify(t):
    t = unicodedata.normalize("NFKD", t.replace("œ", "oe").replace("æ", "ae")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "article"

def image_web(chemin):
    """Photo de téléphone -> version légère pour le site. Renvoie le chemin à afficher."""
    src = SITE / chemin.lstrip("/")
    if not src.is_file():
        return None
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return chemin.lstrip("/")
    out = SITE / "blog" / "photos" / f"{slugify(src.stem)}-{slugify(src.suffix)}.webp"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            im = ImageOps.exif_transpose(Image.open(src))
        except Exception:  # fichier abîmé ou format inconnu : l'article sort quand même, sans la photo
            print("Photo illisible, ignorée :", chemin)
            return None
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        im.thumbnail((1400, 1400))
        im.save(out, "WEBP", quality=80)
    return out.relative_to(SITE).as_posix()

def nettoyer(texte):
    """Garde le site propre même si le texte est collé depuis Word ou un autre site."""
    t = re.sub(r"<(script|style|iframe)\b.*?</\1>", "", texte or "", flags=re.S | re.I)
    t = re.sub(r"\s(?:style|class|id|on\w+)=(\"[^\"]*\"|'[^']*')", "", t, flags=re.I)
    t = re.sub(r"<(/?)h1\b", r"<\1h2", t, flags=re.I)
    t = re.sub(r"<p>(\s|&nbsp;|<br\s*/?>)*</p>", "", t)
    def img(m):
        tag = m.group(0)
        s = re.search(r'src="([^"]*)"', tag)
        if not s or re.match(r"https?:", s.group(1)):
            return tag
        web = image_web(s.group(1))
        if not web:
            return ""
        return tag.replace(s.group(0), f'src="../../{web}" loading="lazy"')
    return re.sub(r"<img\b[^>]*>", img, t)

shutil.rmtree(SITE / "blog", ignore_errors=True)  # entièrement régénéré (un article supprimé disparaît)
ARTICLES = []
for f in sorted((SITE / "content" / "blog").glob("*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    titre = html.escape((d.get("titre") or "").strip(), quote=False)
    if not titre or d.get("en_ligne") is False:
        continue
    resume = " ".join((d.get("resume") or "").split())
    if not resume:  # résumé oublié : on prend le début du texte
        brut = html.unescape(" ".join(re.sub(r"<[^>]+>", " ", nettoyer(d.get("texte"))).split()))
        resume = brut if len(brut) <= 160 else brut[:160].rsplit(" ", 1)[0] + "…"
    ARTICLES.append({
        "slug": slugify(f.stem), "date": str(d.get("date") or datetime.date.today())[:10],
        "title": titre, "titre_brut": d["titre"].strip(),
        "seo_title": d.get("seo_titre") or d["titre"].strip() + " | Myriam Gasparini",
        "desc": d.get("seo_description") or resume, "excerpt": html.escape(resume, quote=False),
        "photo": image_web(d["photo"]) if d.get("photo") else None,
        "body": nettoyer(d.get("texte")), "old_url": d.get("ancienne_url"),
    })

ARTICLES.sort(key=lambda a: a["date"], reverse=True)

for a in ARTICLES:
    path = f"blog/{a['slug']}/"
    ld = {
        "@context": "https://schema.org", "@type": "BlogPosting",
        "headline": a["titre_brut"], "description": a["desc"],
        "datePublished": a["date"], "dateModified": a["date"],
        "author": {"@type": "Person", "name": "Myriam Gasparini", "url": DOMAIN + "/"},
        "image": f"{DOMAIN}/{a['photo'] or 'images/og-myriam-gasparini.jpg'}",
        "mainEntityOfPage": f"{DOMAIN}/{path}", "inLanguage": "fr-FR",
    }
    photo = f'<img class="article-photo" src="../../{a["photo"]}" alt="">' if a["photo"] else ""
    body = f"""
<article class="article">
  <header>
    <span class="post-meta"><a href="../" style="color:inherit">Blog</a> · <time datetime="{a['date']}">{fr_date(a['date'])}</time></span>
    <h1>{a['title']}</h1>
  </header>
  {photo}
  {a['body']}
  {CTA}
</article>"""
    out = SITE / path
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page(title=a["seo_title"], desc=a["desc"], path=path, root="../../", body=body, jsonld=ld), encoding="utf-8")

    # redirection depuis l'ancienne URL Wix
    if a.get("old_url"):
        old = SITE / a["old_url"]
        old.mkdir(parents=True, exist_ok=True)
        depth = "../" * len(Path(a["old_url"]).parts)
        (old / "index.html").write_text(f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>Redirection…</title><link rel="canonical" href="{DOMAIN}/{path}">
<meta http-equiv="refresh" content="0; url={depth}{path}"><meta name="robots" content="noindex"></head>
<body><p><a href="{depth}{path}">{a['title']}</a></p></body></html>""", encoding="utf-8")

# ------------------------------------------------------------------ pages spécialités
HOME = (SITE / "index.html").read_text(encoding="utf-8")

def avis(nom):
    """Reprend l'avis exact publié sur l'accueil (une seule source)."""
    m = re.search(r'<p class="review-text">([^<]*)</p>\s*<footer>' + re.escape(nom) + "</footer>", HOME)
    if not m:
        raise SystemExit(f"Avis introuvable : {nom}")
    return m.group(1)

def fine(t):  # espace fine insécable avant ? ! : ;
    return re.sub(r" ([?!;:])", "\u202f\\1", t)

for x in SPECIALITES:
    path = f"{x['slug']}/"
    signes = "".join(f"<li>{t}</li>" for t in x["signes"])
    derriere = "".join(f"<p>{fine(t)}</p>" for t in x["derriere"])
    faq = "".join(f"<details><summary>{fine(q)}</summary><p>{fine(r)}</p></details>" for q, r in x["faq"])
    autres = "".join(f'<a href="../{o["slug"]}/">{o["nom"]}</a>' for o in SPECIALITES if o is not x)
    lien_article = f'<p><a href="../blog/{x["article"][0]}/">{fine(x["article"][1])}</a></p>' if any(a["slug"] == x["article"][0] for a in ARTICLES) else ""
    urgence = f'<p class="urgence">{URGENCE}</p>' if x["urgence"] else ""
    body = f"""
<section class="page-hero">
  <div class="wrap">
    <h1>{x['h1']}</h1>
    <p class="lead">{x['lead']}</p>
    <a class="btn btn-primary" href="{RESALIB}" target="_blank" rel="noopener">Prendre rendez-vous</a>
  </div>
</section>
<section class="section section-alt">
  <div class="wrap">
    <h2 class="section-title">Ce que vous vivez <em>peut-être</em></h2>
    <ul class="signs">{signes}</ul>
  </div>
</section>
<section class="section">
  <div class="wrap prose-c">
    <h2>Ce qui se joue <em>derrière</em></h2>
    {derriere}
  </div>
</section>
<section class="section section-alt">
  <div class="wrap">
    <h2 class="section-title">Comment je vous <em>accompagne</em></h2>
    <div class="pillars">
      <div class="pillar"><h3>Hypnose intégrative®</h3><p>{fine(x['hypnose'])}</p></div>
      <div class="pillar"><h3>PNL</h3><p>{fine(x['pnl'])}</p></div>
      <div class="pillar"><h3>Coaching de santé</h3><p>{fine(x['coaching'])}</p></div>
    </div>
    <p class="practical">En <strong>visio</strong>, partout en France · Séance de <strong>1h à 1h30</strong> · <strong>80&nbsp;€</strong></p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <blockquote class="temoin"><p>« {avis(x['avis'])} »</p><footer>{x['avis']}</footer></blockquote>
  </div>
</section>
<section class="section section-alt">
  <div class="wrap">
    <h2 class="section-title">Vos <em>questions</em></h2>
    <div class="faq">{faq}</div>
    {urgence}
    <p class="disclaimer">Mon accompagnement est complémentaire à la médecine. Je ne pose pas de diagnostic et ne prescris aucun traitement.</p>
  </div>
</section>
<section class="section">
  <div class="wrap suite">
    <h2>Pour aller <em>plus loin</em></h2>
    {lien_article}
    <div class="chips">{autres}</div>
  </div>
</section>
<section class="contact" id="contact">
  <div class="wrap">
    <img class="contact-photo" src="../images/myriam-gasparini-pyrenees-500.webp" width="500" height="625" alt="Myriam Gasparini" loading="lazy">
    <h2>Et si c'était le moment de <em>souffler</em>&#8239;?</h2>
    <div class="contact-actions">
      <a class="btn btn-light" href="{RESALIB}" target="_blank" rel="noopener">Prendre rendez-vous</a>
      <a class="btn btn-outline-light" href="tel:+33660775761">06 60 77 57 61</a>
    </div>
  </div>
</section>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": f"Accompagnement en visio : {x['nom'].lower()}", "description": x["desc"],
         "url": f"{DOMAIN}/{path}", "areaServed": {"@type": "Country", "name": "France"},
         "provider": {"@type": "Person", "@id": DOMAIN + "/#myriam", "name": "Myriam Gasparini"},
         "offers": {"@type": "Offer", "price": "80", "priceCurrency": "EUR"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in x["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": x["nom"], "item": f"{DOMAIN}/{path}"}]},
    ]}
    out = SITE / path
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page(title=x["seo_title"], desc=x["desc"], path=path, root="../", body=body, jsonld=ld, float_auto=True), encoding="utf-8")

# accueil : on y injecte l'en-tête commun et le numéro de version
HOME = re.sub(r'<header class="site-header".*?</header>', lambda m: header("", home=True), HOME, count=1, flags=re.S)
HOME = re.sub(r'(css/style\.css|js/main\.js)(\?v=\w+)?"', lambda m: f'{m.group(1)}?v={VERSION}"', HOME)
(SITE / "index.html").write_text(HOME, encoding="utf-8")

# ------------------------------------------------------------------ blog index
cards = "\n".join(f"""
  <a class="post-card" href="{a['slug']}/">{f'<img src="../{a["photo"]}" alt="" loading="lazy">' if a["photo"] else ""}
    <time datetime="{a['date']}">{fr_date(a['date'])}</time>
    <h2>{a['title']}</h2>
    <p>{a['excerpt']}</p>
    <span class="more">Lire →</span>
  </a>""" for a in ARTICLES)
blog_body = f"""
<section class="page-hero">
  <div class="wrap">
    <h1>Comprendre, <em>pour mieux s'apaiser.</em></h1>
  </div>
</section>
<div class="wrap"><div class="posts">{cards}
</div></div>"""
(SITE / "blog").mkdir(exist_ok=True)
(SITE / "blog" / "index.html").write_text(page(
    title="Blog hypnose, anxiété et suradaptation | Myriam Gasparini",
    desc="Articles de Myriam Gasparini, hypnothérapeute en visio : stress, anxiété, angoisses, burn-out, dépression, suradaptation, douleurs chroniques.",
    path="blog/", root="../", body=blog_body,
    jsonld={"@context": "https://schema.org", "@type": "Blog", "name": "Blog de Myriam Gasparini", "url": DOMAIN + "/blog/"}),
    encoding="utf-8")

# ------------------------------------------------------------------ mentions légales
legal = """
<div class="legal">
  <h1>Mentions légales</h1>
  <h2>Éditeur du site</h2>
  <p>Myriam Gasparini, entrepreneur individuel (micro-entreprise)<br>
  3 quater rue de Cambrai, 75019 Paris<br>
  Téléphone : 06 60 77 57 61<br>
  E-mail : <a href="mailto:gasparinimyriam@gmail.com">gasparinimyriam@gmail.com</a><br>
  SIRET : 891 474 231 00026<br>
  Directrice de la publication : Myriam Gasparini</p>

  <h2>Hébergement</h2>
  <p>GitHub, Inc.<br>88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis<br>github.com</p>

  <h2>Conception</h2>
  <p>Caza Comm</p>

  <h2>Propriété intellectuelle</h2>
  <p>L'ensemble du contenu de ce site (textes, images, graphismes, logo) est la propriété exclusive de Myriam Gasparini, sauf mention contraire. Toute reproduction, même partielle, est interdite sans accord écrit préalable.</p>

  <h2>Données personnelles</h2>
  <p>Ce site ne collecte aucune donnée personnelle via formulaire et n'utilise pas de cookies publicitaires ni de mesure d'audience. La prise de rendez-vous s'effectue sur la plateforme Resalib, soumise à sa propre politique de confidentialité.</p>
  <p>Conformément au RGPD et à la loi « Informatique et Libertés », vous disposez d'un droit d'accès, de rectification et de suppression de vos données : <a href="mailto:gasparinimyriam@gmail.com">gasparinimyriam@gmail.com</a>.</p>

  <h2>Avertissement</h2>
  <p>Les accompagnements proposés (hypnose, PNL, coaching de santé) sont complémentaires à la médecine. Ils ne remplacent en aucun cas un diagnostic, un traitement ou un suivi médical.</p>

  <h2>Médiation de la consommation</h2>
  <p>Conformément au Code de la consommation, vous pouvez recourir gratuitement au médiateur de la consommation :<br>CM2C, 49 rue de Ponthieu, 75008 Paris<br>01 89 47 00 14<br><a href="https://www.cm2c.net/declarer-un-litige.php" target="_blank" rel="noopener">cm2c.net</a> · litiges@cm2c.net</p>
</div>"""
(SITE / "mentions-legales").mkdir(exist_ok=True)
(SITE / "mentions-legales" / "index.html").write_text(page(
    title="Mentions légales | Myriam Gasparini", desc="Mentions légales du site de Myriam Gasparini, hypnothérapeute.",
    path="mentions-legales/", root="../", body=legal), encoding="utf-8")

# ------------------------------------------------------------------ sitemap + robots
urls = [""] + [f"{x['slug']}/" for x in SPECIALITES] + ["blog/"] + [f"blog/{a['slug']}/" for a in ARTICLES] + ["mentions-legales/"]
(SITE / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{DOMAIN}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
print("OK :", len(ARTICLES), "articles et", len(SPECIALITES), "pages de spécialité générés")
