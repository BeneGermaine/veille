import re
"""Génère le site de la veille à partir des fichiers de contenu.

Usage : python3 outils/build.py            (génère les pages HTML)
        python3 outils/build.py --og       (génère aussi les images de partage LinkedIn, nécessite Playwright)

Entrée : contenu/numeros/NNN.json (un fichier par numéro)
Sortie : index.html (dernier numéro), numeros/NNN.html, archives.html, livre-blanc.html, assets/og/NNN.png
"""
import json, html, pathlib, sys, datetime, unicodedata

RACINE = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://benegermaine.github.io/veille/"
AUTEUR = "Bénédicte Lallement"
import hashlib as _h
CSSV = _h.md5(open(__import__("os").path.join(__import__("os").path.dirname(__file__),"..","assets","style.css"),"rb").read()).hexdigest()[:8]
CALENDLY = "https://calendly.com/benelallement/decouverte-projet"
LINKEDIN = "https://www.linkedin.com/in/benedicte-lallement"
MAIL = "benelallement@gmail.com"
# Avant le lancement officiel : on demande aux moteurs de recherche de ne pas indexer le site. Mettre "" le jour du lancement.
ROBOTS = ""  # site ouvert à l'indexation depuis le 19 octobre 2026
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Arimo:wght@400;700&display=swap">'
LIRE_ETUDE = "Lire l'étude"
# formulaire d'inscription Brevo (liste « Veille Béné Germaine », double confirmation, mail de bienvenue)
INSCRIPTION = "https://24cb74ef.sibforms.com/serve/MUIFANd7p_vAfp7q87HCAQnkAHyVEC7nthoTSX8Zp-39994pa6a52hki5X2kDXJINWiUD_KhGiNL5eFfgOc4gZXLvCxY3oYLDSdFGuMYtTJ-fdrNZw-XoVtxdn8sOUlsg09zqTcFgab5zRkRE43vgRpUT3mqLaEcpN4GSb5C1N0ph_sN6iCILFCL0-a8g9VjLank4ZXp7f-6kn-rYA=="
LIEN_INSCRIPTION = lambda txt, cls="": f'<a{(" class=" + chr(34) + cls + chr(34)) if cls else ""} href="{INSCRIPTION}" target="_blank" rel="noopener" data-goatcounter-click="inscription-veille" data-goatcounter-title="Inscription à la veille">{txt} <span aria-hidden="true">↗</span></a>'
# mesure d'audience GoatCounter (sans cookies) : https://benegermaine.goatcounter.com
GOATCOUNTER = '<script data-goatcounter="https://benegermaine.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
# apparition douce des blocs au défilement (désactivée si l'utilisateur limite les animations)
APPARITION = """<script>(function(){var d=document.documentElement;if(!("IntersectionObserver" in window)||matchMedia("(prefers-reduced-motion: reduce)").matches)return;d.classList.add("anim");
var o=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add("vu");o.unobserve(x.target);}});},{rootMargin:"0px 0px -8% 0px"});
document.querySelectorAll(".reveal,.fait,.k,.mgrid article,.cgrid article,.regard blockquote").forEach(function(el){el.classList.add("reveal");o.observe(el);});})();
(function(){var bar=document.querySelector(".collant"),som=document.querySelector(".sommaire"),haut=document.querySelector(".haut-page");
var liens=bar?[].slice.call(bar.querySelectorAll("a")):[],cibles=liens.map(function(a){return document.getElementById(a.dataset.cible);}),verrou=0;
if(bar)bar.hidden=false;
function marquer(i){liens.forEach(function(a,k){if(k===i)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");});}
function maj(){var y=window.scrollY;
 if(haut)haut.classList.toggle("visible",y>700);
 if(!bar||!som)return;
 bar.classList.toggle("visible",som.getBoundingClientRect().bottom<0);
 if(Date.now()<verrou)return;
 var actif=-1;cibles.forEach(function(el,k){if(el&&el.getBoundingClientRect().top<=140)actif=k;});
 if(window.innerHeight+y>=document.documentElement.scrollHeight-4)actif=cibles.length-1;
 marquer(actif);}
liens.forEach(function(a,k){a.addEventListener("click",function(){marquer(k);verrou=Date.now()+900;});});
var t=0;window.addEventListener("scroll",function(){if(!t){t=requestAnimationFrame(function(){t=0;maj();});}},{passive:true});maj();
if(haut)haut.addEventListener("click",function(ev){ev.preventDefault();window.scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});});})();
(function(){document.querySelectorAll(".replie").forEach(function(r){var p=r.querySelector("p");if(!p)return;r.classList.add("ferme");
 if(p.scrollHeight<=p.clientHeight+4){r.classList.remove("ferme");return;}
 var b=document.createElement("button");b.type="button";b.className="suite";b.textContent="Lire la suite";b.setAttribute("aria-expanded","false");
 b.addEventListener("click",function(){var f=r.classList.toggle("ferme");b.textContent=f?"Lire la suite":"Réduire";b.setAttribute("aria-expanded",f?"false":"true");});r.appendChild(b);});})();</script>"""
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

e = lambda s: html.escape(str(s), quote=True)


def cle_theme(t):
    """« Communication » -> « communication », pour colorer l'étiquette du thème."""
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if c.isalnum() and not unicodedata.combining(c))


# ---------- morceaux de page ----------
def tete(titre, description, chemin, image=None, base=""):
    og = f'<meta property="og:image" content="{SITE}{image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="627"><meta name="twitter:card" content="summary_large_image">' if image else ""
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titre)}</title><meta name="description" content="{e(description)}"><meta name="author" content="{AUTEUR}">{ROBOTS}
<link rel="canonical" href="{SITE}{chemin}">
<meta property="og:type" content="article"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="Béné Germaine · la veille du lundi de {AUTEUR}">
<meta property="og:title" content="{e(titre)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{SITE}{chemin}">{og}
{FONTS}<link rel="stylesheet" href="{base}assets/style.css?v={CSSV}"><link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml"></head><body>'''


def barre(base, actif):
    def l(href, txt, cle, cls=""):
        cur = ' aria-current="page"' if cle == actif else ""
        return f'<a href="{base}{href}"{cur}{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>{txt}</a>'
    return f'''<header class="site wrap"><div class="max"><a class="logo" href="{base}index.html" aria-label="Béné Germaine, la veille du lundi de {AUTEUR} : accueil"><span class="l-bene">Béné</span><span class="l-wm"><span class="gsq">G</span>ermaine<span class="pt">.</span></span></a>
<nav aria-label="Navigation du site">{l("qui-suis-je.html","Qui suis-je","qui")}{l("archives.html","Archives","archives")}{l("livre-blanc.html","Le livre blanc","lb")}</nav></div></header>'''


def pied(base):
    return f'''<footer class="pied wrap"><div class="max"><p>Chaque lundi, une veille IA, marketing, communication et design, datée et sourcée. Préparée avec un agent IA, relue et validée par {AUTEUR}. Chaque fait est vérifié, mais une erreur reste possible : signalez-la et elle sera corrigée. {LIEN_INSCRIPTION("Recevoir la veille chaque lundi")}</p></div></footer><a class="haut-page" href="#" aria-label="Remonter en haut de la page">↑</a>{GOATCOUNTER}{APPARITION}</body></html>'''


def photo(base, img, cls="photo"):
    """Insère une image seulement si le fichier existe dans le dépôt (sinon rien).
    style "photo" : passée en noir et blanc avec un aplat de couleur décalé (effet collage), la couleur revient au survol.
    style "collage" : image déjà colorée, affichée telle quelle."""
    if not img or not (RACINE / img["src"]).exists():
        return ""
    cap = f'<figcaption>{e(img["legende"])}</figcaption>' if img.get("legende") else ""
    style = "nb" if img.get("style", "photo") == "photo" else "collage"
    if img.get("format") == "schema":
        style += " schema"
    acc = " acc-vert" if img.get("accent") == "vert" else ""
    src = f'<source media="(min-width:861px)" srcset="{base}{e(img["cote"])}">' if img.get("cote") else ""
    balise = f'<img src="{base}{e(img["src"])}" alt="{e(img.get("alt", ""))}" loading="lazy">'
    if src:
        style += " cote"
        balise = f"<picture>{src}{balise}</picture>"
    return f'<figure class="{cls} {style}{acc} reveal">{balise}{cap}</figure>'


def une_bloc(n, base):
    """Titre, chapô et visuel d'ouverture. Avec une version « cote » (portrait) du visuel,
    le titre et le chapô passent à gauche et le visuel occupe la colonne de droite sur grand écran."""
    h1 = f'<h1>{e(n["titre"])}</h1>'
    chapo = f'<div class="chapo">{"".join(f"<p>{e(x)}</p>" for x in n["chapo"])}</div>'
    img = n.get("image") or {}
    if img.get("cote"):
        t = re.sub(r"(\w+(?:-\w+)+)", r'<span class="insec">\1</span>', e(n["titre"]).replace(" :", "\u00a0:").replace(" ?", "\u00a0?"))
        h1 = f"<h1>{t}</h1>"
        return f'<div class="une-grille une-cote"><div>{h1}{chapo}</div>{photo(base, img, "hero")}</div>'
    return f'{h1}\n  <div class="une-grille">{chapo}{photo(base, n.get("image"), "hero")}</div>'


def lien_out(url, label, petit=""):
    p = f" <small>{e(petit)}</small>" if petit else ""
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(label)}{p} <span aria-hidden="true">↗</span></a>'


def bloc_fait(f):
    c = f.get("chiffre", ["", ""])
    note = f'<span class="tag b2c">{e(f["note"])}</span>' if f.get("note") else ""
    sources = "".join(lien_out(s[2], "Lire l'article complet", s[0] + (", " + s[1] if s[1] else "")) for s in f["sources"])
    return f'''<article class="fait">
  <div><div class="tags">{"".join(f'<span class="tag t-{cle_theme(t)}">{e(t)}</span>' for t in f["themes"])}{note}</div>
    <h3>{e(f["titre"])}</h3><div class="replie"><p>{e(f["resume"])}</p></div><div class="out">{sources}</div></div>
  <div><div class="fig"><small>Le chiffre</small><strong>{e(c[0])}</strong><span>{e(c[1])}</span></div>
  <div class="chg"><h4>Ce que ça change pour une équipe marketing B2B</h4><p>{e(f["impact"])}</p></div></div>
</article>'''


def date_fr(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day if d.day > 1 else '1er'} {MOIS[d.month - 1]} {d.year}"


def page_numero(n, prec, suiv, base):
    et = []
    for i, x in enumerate(n["etapes"]):
        faits = "".join(bloc_fait(n["faits"][fid]) for fid in x["faits"])
        enc = ""
        if x.get("encart"):
            encs = x["encart"] if isinstance(x["encart"], list) else [x["encart"]]
            enc = "".join(f'<details class="encart"><summary>{e(c["titre"])}</summary><p>{e(c["texte"])}</p></details>' for c in encs)
        et.append(f'''<section class="etape wrap {(("ton-aqua", "ton-rouge", "ton-aqua", "ton-vert") if n.get("couleur_tendance") else ("ton-rouge", "ton-vert", "ton-rouge", "ton-vert"))[i % 4]}" id="{x["id"]}" aria-labelledby="h-{x["id"]}"><div class="max">
  <div class="etape-tete"><span class="rang gsq" aria-hidden="true">{i + 1:02d}</span><div><p class="kicker">Le fil de la semaine</p><h2 id="h-{x["id"]}">{e(x["titre"])}</h2></div></div>
  {photo(base, x.get("image"))}{faits}{enc}</div>
</section>''')
    entrees = [(x["id"], f"{i + 1:02d}", x["titre"]) for i, x in enumerate(n["etapes"])]
    if n.get("outils"): entrees.append(("outils", "+", "La boîte à outils"))
    if n.get("metier"): entrees.append(("metier", "+", "Le métier, au-delà de l'IA"))
    if n.get("contexte"): entrees.append(("contexte", "+", "Le contexte"))
    if (n.get("regard") or {}).get("texte"): entrees.append(("regard", "+", "Mon regard"))
    sommaire = "".join(f'<li><a href="#{a}"><b>{b}</b><span>{e(c)}</span></a></li>' for a, b, c in entrees)
    collant = "".join(f'<a href="#{a}" data-cible="{a}">{b if b != "+" else e(c.split(",")[0])}</a>' for a, b, c in entrees)
    cles = "".join(f'<div class="k"><strong>{e(k["chiffre"])}</strong><p>{e(k["texte"])}</p><a href="{e(k["url"])}" target="_blank" rel="noopener">{e(k["source"])} ↗</a></div>' for k in n["chiffres_cles"])
    reg = n.get("regard") or {}
    regard = ""
    if reg.get("texte"):
        tag = '<span class="brouillon">Proposition de texte, à réécrire par Bénédicte</span>' if reg.get("statut") == "proposition" else ""
        regard = f'<section class="regard wrap" id="regard" aria-labelledby="t-reg"><div class="etroit"><p class="kicker" id="t-reg">Mon regard</p><blockquote><p>{e(reg["texte"])}</p><footer>{AUTEUR}</footer></blockquote>{tag}</div></section>'
    metier = ""
    if n.get("metier"):
        cartes = "".join(f'''<article>{photo(base, m.get("image"), "photo carte")}<div class="tags"><span class="tag t-{cle_theme(m["theme"])}">{e(m["theme"])}</span></div><strong class="n">{e(m["chiffre"])}</strong>
<h3>{e(m["titre"])}</h3><div class="replie"><p>{e(m["texte"])}</p></div><div class="chg"><h4>Ce que ça change</h4><p>{e(m["impact"])}</p></div>
<div class="out">{"".join(lien_out(s[2], "Lire l'article complet", s[0] + (", " + s[1] if s[1] else "")) for s in m["sources"])}</div></article>''' for m in n["metier"])
        metier = f'<section class="section wrap" id="metier" aria-labelledby="t-met"><div class="max"><p class="kicker">Au-delà de l\'IA</p><h2 id="t-met">Le métier</h2><p class="lede">Marketing, communication, design : ce qui bouge dans nos métiers, IA ou pas.</p><div class="mgrid">{cartes}</div></div></section>'
    # boîte à outils : nouveautés d'outils faciles à adopter (clé optionnelle "outils" : nom, quoi, texte, source, url)
    outils = ""
    if n.get("outils"):
        outils = '<section class="section aussi outils wrap" id="outils" aria-labelledby="t-out"><div class="max"><p class="kicker">À tester cette semaine</p><h2 id="t-out">La boîte à outils</h2><p class="lede">Des nouveautés faciles à adopter, à essayer en quelques minutes.</p><ul>' + "".join(
            f'<li><strong>{e(o["nom"])}</strong>{(" (" + e(o["quoi"]) + ")") if o.get("quoi") else ""} : {e(o["texte"])} <a href="{e(o["url"])}" target="_blank" rel="noopener">{e(o["source"])} ↗</a></li>' for o in n["outils"]) + "</ul></div></section>"
    ctx = ""
    if n.get("contexte"):
        ctx = '<section class="section wrap" id="contexte" aria-labelledby="t-ctx"><div class="max"><p class="kicker">Pour prendre du recul</p><h2 id="t-ctx">Le contexte</h2><p class="lede">Ce qui éclaire la semaine, au-delà de ses sept jours.</p><div class="cgrid">' + "".join(
            f'<article><h3>{e(c["titre"])}</h3><p>{e(c["texte"])}</p><div class="out">{lien_out(c["url"], LIRE_ETUDE, c["source"])}</div></article>' for c in n["contexte"]) + "</div></div></section>"
    tend = f'<section class="tendance wrap"><div class="max"><p class="kicker">La tendance de fond</p><p>{e(n["tendance"])}</p></div></section>' if n.get("tendance") else ""
    aussi = ""
    if n.get("aussi"):
        aussi = '<section class="section aussi wrap" aria-labelledby="t-aussi"><div class="max"><h2 id="t-aussi">À surveiller aussi</h2><p class="lede">En bref, avec le lien vers l\'article.</p><ul>' + "".join(
            f'<li>{e(a["texte"])} <a href="{e(a["url"])}" target="_blank" rel="noopener">Lire sur {e(a["source"])} ↗</a></li>' for a in n["aussi"]) + "</ul></div></section>"
    p = f'<a href="{base}numeros/{prec["slug"]}.html">← N° {prec["numero"]} · {e(prec["label"])}</a>' if prec else '<span class="vide">Premier numéro</span>'
    s = f'<a href="{base}numeros/{suiv["slug"]}.html">N° {suiv["numero"]} · {e(suiv["label"])} →</a>' if suiv else f'<a href="{base}archives.html">Tous les numéros →</a>'
    ct = n.get("couleur_tendance")
    style_ct = (f'<style>.ton-aqua{{--acc:{ct["hex"]};--acc-doux:{ct["doux"]}}}.kgrid .k:nth-child(odd) strong::after{{background:{ct["hex"]}}}'
                f'.regard blockquote{{border-left-color:{ct["hex"]};border-left-width:6px}}.tendance .kicker{{color:{ct["hex"]}}}'
                f'.une .meta .num{{background:{ct["hex"]};color:#111;padding:2px 8px;border-radius:4px}}</style>') if ct else ""
    return style_ct + f'''<div class="bienvenue wrap"><div class="max"><p><strong>Bienvenue dans la veille de {AUTEUR}.</strong> Chaque lundi, ce qui a bougé dans l'IA, le marketing, la communication et le design B2B : quelques faits datés et sourcés, et ce qu'ils changent concrètement pour une équipe marketing. <a href="{base}archives.html">Voir tous les numéros</a> · {LIEN_INSCRIPTION("Recevoir la veille par e-mail")}</p></div></div>
<nav class="collant" aria-label="Parties de ce numéro" hidden><div class="max">{collant}</div></nav>
<div class="une wrap"><div class="max">
  <div class="meta"><span class="num">N° {n["numero"]}</span><span>{e(n["label"])}</span></div>
  {une_bloc(n, base)}
</div></div>
<div class="wrap"><div class="max"><nav class="sommaire" aria-labelledby="t-som"><h2 id="t-som">Au sommaire</h2><ol>{sommaire}</ol></nav></div></div>
<section class="chiffres wrap" aria-labelledby="t-k" style="margin-top:clamp(48px,7vw,88px)"><div class="max"><h2 id="t-k">Les chiffres à retenir</h2><div class="kgrid">{cles}</div></div></section>
{"".join(et)}
{outils}{metier}{ctx}{tend}{regard}{aussi}{encart_auteur(base)}
<nav class="pager wrap" aria-label="Numéros"><div class="max">{p}{s}</div></nav>'''


def encart_auteur(base):
    """Petit encadré « Qui écrit cette veille ? » en fin de numéro."""
    return (f'<aside class="auteur wrap" aria-labelledby="t-aut"><div class="max auteur-in">'
            f'<img src="{base}assets/img/portrait.jpg" alt="Portrait de {AUTEUR}" width="96" height="96">'
            f'<div><p class="kicker" id="t-aut">Qui écrit cette veille ?</p>'
            f'<p><strong>{AUTEUR}</strong>, responsable communication et marketing B2B depuis seize ans. '
            f'Je pose les fondations de marque avant de brancher les outils, et je cherche aujourd\'hui une équipe où les construire dans la durée.</p>'
            f'<p><a href="{base}qui-suis-je.html">Mon parcours et mon CV</a> · <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn ↗</a></p></div></div></aside>')


def page_qui():
    cv = '<a class="btn" href="assets/cv/Benedicte-Lallement-CV.pdf" target="_blank" rel="noopener" data-goatcounter-click="cv-fr" data-goatcounter-title="Téléchargement du CV">Télécharger mon CV (PDF) <span aria-hidden="true">↗</span></a>'
    cv_en = '<a class="btn btn-sec" href="assets/cv/Benedicte-Lallement-CV-EN.pdf" target="_blank" rel="noopener" lang="en" data-goatcounter-click="cv-en" data-goatcounter-title="CV in English">English CV <span aria-hidden="true">↗</span></a>'
    blocs = [
        ("Marque et positionnement", "Plateforme de marque, rebranding, identité : rendre une entreprise lisible, cohérente et reconnaissable.",
         "Chez Etrali, deux rebrandings après deux rachats successifs, sur 12 filiales, avec une agence à Londres et l'équipe marketing de New York. Chez Jordenen, la refonte complète de la plateforme de marque et du site."),
        ("Contenus et communication", "Ligne éditoriale multicanal, newsletters, marketing de l'offre, communication interne et marque employeur.",
         "Chez Jordenen, une ligne éditoriale construite avec les commerciaux, de nouvelles offres B2B lancées avec le comité de direction, un site interne et un parcours d'accueil des collaborateurs."),
        ("L'IA au service de la marque", "Intégrer l'IA dans les pratiques d'une équipe sans perdre la voix ni la maîtrise éditoriale.",
         "Certification EDHEC « Stratégie & Innovation face à la révolution IA » (2026), un webinaire « L'IA au quotidien » devant 60 professionnels, et cette veille, préparée chaque semaine avec un agent IA, relue et signée par moi."),
    ]
    b = "".join(f'<article><h3>{e(t)}</h3><p>{e(d)}</p><p class="preuve"><strong>En pratique :</strong> {e(pr)}</p></article>' for t, d, pr in blocs)
    parcours = [
        ("Depuis 2025", "Consultante indépendante", "Communication et marque B2B pour des PME et des agences : unification de marque, calendrier éditorial, landing page événementielle."),
        ("2019 – 2024", "Responsable Communication Marketing · Jordenen", "Agence de communication par l'objet, 18 M€ de CA. Marque, contenus, offres, communication interne ; équipe communication, budget de 100 k€, membre du leadership team."),
        ("2018", "External Communication Manager · Sodexo BRS (devenu Pluxee)", "Programme de contenu externe, ligne éditoriale, blog, filiales internationales."),
        ("2013 – 2017", "Communication Manager · IPC Systems / Etrali", "Solutions voix et data pour les marchés financiers. Deux rebrandings, 12 filiales, Londres et New York."),
        ("2012", "Chef de projet · Agence Evolve", "Agence de communication à Montreuil. Rebranding print « Below the Line » d'Altergaz sous la marque eni ; animation et suivi de 9 séminaires de formation réunissant plus de 400 partenaires commerciaux."),
        ("2007 – 2011", "Assistante Communication & Office Manager · CW Investors", "Fonds d'investissement immobilier, à Paris et à Londres. Séminaire annuel et événements clients, relations presse, communication interne, participation à la refonte du site internet."),
        ("2001 – 2007", "Assistante projets et ressources humaines", "Diverses sociétés."),
    ]
    tl = "".join(f'<li><span class="quand">{e(q)}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for q, t, d in parcours)
    offres = [("Diagnostic 360°", "audit de la communication et plan d'action à 90 jours"),
              ("Direction marketing externalisée", "pilotage mensuel de la stratégie et des contenus"),
              ("Brand & Comm externalisée", "ligne éditoriale et contenus, chaque mois"),
              ("Starter IA", "intégrer l'IA dans les pratiques de communication de l'équipe")]
    of = "".join(f'<li><strong>{e(t)}</strong> : {e(d)}</li>' for t, d in offres)
    corps = f'''<main class="qui">
<section class="qui-hero wrap"><div class="max qui-grid"><div>
<p class="kicker">Qui suis-je</p>
<h1>Je rends lisible et désirable une entreprise dont le produit ne se raconte pas tout seul.</h1>
<p class="lede">Je suis {AUTEUR}, responsable communication et marketing B2B depuis seize ans, dans des univers techniques et de niche : marchés financiers, industrie, communication par l'objet.</p>
<div class="actions">{cv} {cv_en}</div></div>
<figure class="portrait"><img src="assets/img/portrait.jpg" alt="Portrait de {AUTEUR}" width="600" height="600"></figure></div></section>
<section class="chiffres wrap" aria-label="En quelques chiffres"><div class="max"><div class="kgrid">
<div class="k"><strong>16 ans</strong><p>d'expérience en communication et marketing B2B</p></div>
<div class="k"><strong>12 filiales</strong><p>et deux rebrandings menés après deux rachats successifs</p></div>
<div class="k"><strong>3</strong><p>certifications IA obtenues en 2026 : EDHEC, Google, Duke University</p></div>
<div class="k"><strong>60</strong><p>professionnels au webinaire « L'IA au quotidien », avril 2026</p></div>
</div></div></section>
<section class="section wrap" aria-labelledby="t-fais"><div class="max"><h2 id="t-fais">Ce que je fais</h2><p class="lede">La méthode avant l'outil : d'abord une marque claire, une ligne éditoriale tenue et des preuves, ensuite les outils pour accélérer.</p><div class="mgrid">{b}</div></div></section>
<section class="section wrap" aria-labelledby="t-cherche"><div class="max cherche"><div>
<p class="kicker">Ce que je cherche</p><h2 id="t-cherche">Une équipe et un projet à porter dans la durée</h2>
<p>Je cherche un poste de <strong>responsable ou directrice marketing et communication B2B</strong>, en CDI, en Île-de-France : une entreprise dont la marque mérite d'être construite, une équipe à faire grandir, un comité de direction avec qui arbitrer.</p>
<p>Anglais courant : un an aux États-Unis, un an à Londres, et l'anglais comme langue de travail sur la plupart de mes postes.</p>
<div class="actions"><a class="btn" href="mailto:{MAIL}">Recruteurs, dirigeants : parlons-en</a> <a class="btn btn-sec" href="{LINKEDIN}" target="_blank" rel="noopener">Mon profil LinkedIn <span aria-hidden="true">↗</span></a></div></div>
<div class="missions"><p class="kicker">Et en attendant</p><h3>J'accompagne aussi des entreprises en mission</h3><ul>{of}</ul>
<p><a href="{CALENDLY}" target="_blank" rel="noopener">Prendre rendez-vous pour en parler <span aria-hidden="true">↗</span></a></p></div></div></section>
<section class="section wrap" aria-labelledby="t-parc"><div class="max"><h2 id="t-parc">Mon parcours</h2><ol class="frise">{tl}</ol>
<p class="formation"><strong>Formation :</strong> CELSA Paris-Sorbonne, Master 1 Communication (2012) · EDHEC, Stratégie & Innovation face à la révolution IA (2026) · Google, IA Prompting Essentials (2026) · Duke University / Coursera, AI for Productivity (2026).</p>
<div class="actions">{cv} {cv_en}</div></div></section>
<section class="tendance wrap"><div class="max"><p class="kicker">Pourquoi cette veille</p><p>Chaque lundi, je publie des faits datés, sourcés et vérifiés, et ce qu'ils changent pour une équipe marketing B2B. C'est ma façon de rester à jour, et la meilleure preuve de ma méthode : chercher, vérifier, trier, puis signer.</p></div></section>
</main>'''
    (RACINE / "qui-suis-je.html").write_text(tete(f"Qui suis-je · {AUTEUR}, marketing et communication B2B", f"{AUTEUR}, responsable communication et marketing B2B depuis seize ans : marque, contenus, communication interne et IA. CV en français et en anglais.", "qui-suis-je.html", "assets/img/portrait.jpg") + barre("", "qui") + corps + pied(""))


def description(n):
    return f'N° {n["numero"]}, {n["label"]} : {n["titre"]} {n["chapo"][0]}'


def construire(og=False):
    nums = sorted((json.loads(p.read_text()) for p in (RACINE / "contenu" / "numeros").glob("*.json")), key=lambda x: x["numero"])
    (RACINE / "numeros").mkdir(exist_ok=True)
    for i, n in enumerate(nums):
        prec = nums[i - 1] if i > 0 else None
        suiv = nums[i + 1] if i + 1 < len(nums) else None
        img = f'assets/og/{n["slug"]}.png'
        titre = f'{n["titre"]} · La veille n° {n["numero"]}'
        corps = page_numero(n, prec, suiv, "../")
        (RACINE / "numeros" / f'{n["slug"]}.html').write_text(tete(titre, description(n), f'numeros/{n["slug"]}.html', img, "../") + barre("../", "") + corps + pied("../"))
    der = nums[-1]
    (RACINE / "index.html").write_text(
        tete(f'{der["titre"]} · La veille de {AUTEUR}', description(der), "", f'assets/og/{der["slug"]}.png') + barre("", "index") + page_numero(der, nums[-2] if len(nums) > 1 else None, None, "") + pied(""))
    # archives
    themes = sorted({t for n in nums for t in n["themes"]})
    lis = "".join(f'''<li data-themes="{e(",".join(n["themes"]))}"><a href="numeros/{n["slug"]}.html"><span class="n">{n["numero"]}</span>
<div><h2>{e(n["titre"])}</h2><p>{e(" · ".join(x["titre"] for x in n["etapes"]))}</p></div><span class="d">{e(n["label"])}</span></a></li>''' for n in reversed(nums))
    boutons = '<button type="button" aria-pressed="true" data-t="">Tous</button>' + "".join(f'<button type="button" aria-pressed="false" data-t="{e(t)}">{e(t)}</button>' for t in themes)
    archives = f'''<main class="arch wrap"><div class="max"><h1>Archives</h1><p class="lede">Tous les numéros de la veille, du plus récent au plus ancien. {len(nums)} numéro{"s" if len(nums) > 1 else ""} à ce jour.</p>
<div class="filtres" role="group" aria-label="Filtrer par thème">{boutons}</div><ul class="liste" id="liste">{lis}</ul></div></main>
<script>
document.querySelector(".filtres").addEventListener("click",ev=>{{const b=ev.target.closest("button");if(!b)return;
document.querySelectorAll(".filtres button").forEach(x=>x.setAttribute("aria-pressed",x===b));
document.querySelectorAll("#liste li").forEach(li=>{{li.hidden=!!b.dataset.t&&!li.dataset.themes.split(",").includes(b.dataset.t);}});}});
</script>'''
    (RACINE / "archives.html").write_text(tete(f"Archives · La veille de {AUTEUR}", "Tous les numéros de la veille IA, marketing, communication et design.", "archives.html") + barre("", "archives") + archives + pied(""))
    # livre blanc
    lb_meta = RACINE / "contenu" / "livre-blanc.json"
    lb = json.loads(lb_meta.read_text()) if lb_meta.exists() else {}
    dispo = bool(lb.get("pdf"))
    bouton = f'<a class="btn" href="{e(lb["pdf"])}" target="_blank" rel="noopener" data-goatcounter-click="telechargement-livre-blanc" data-goatcounter-title="Téléchargement du livre blanc">Télécharger le livre blanc (PDF) <span aria-hidden="true">↗</span></a>' if dispo else '<span class="btn" aria-disabled="true">Bientôt disponible</span>'
    couv_img = lb.get("couverture")
    a_photo = bool(couv_img) and (RACINE / couv_img).exists()
    couv = (f'<div class="couv" aria-hidden="true">' + (f'<img src="{e(couv_img)}" alt="">' if a_photo else "") +
            f'<div class="titre"><strong>Ce qui a changé en 2026</strong><span>IA · Marketing · Com · Design</span></div></div>')
    if not a_photo:
        couv = couv.replace('class="couv"', 'class="couv sans-photo"')
    page_lb = f'''<main class="lb-page wrap"><div class="max lb-grid"><div>
<p class="kicker">Le livre blanc</p>
<h1>{e(lb.get("titre", "IA, marketing, communication, design : ce qui a changé en 2026"))}</h1>
<p class="lede">{e(lb.get("accroche", ""))}</p>
<ul>{"".join(f"<li>{e(x)}</li>" for x in lb.get("sommaire", []))}</ul>
{bouton} {LIEN_INSCRIPTION("Recevoir la veille chaque lundi", "btn btn-sec")}</div>
{couv}</div></main>'''
    (RACINE / "livre-blanc.html").write_text(tete(f"Le livre blanc · La veille de {AUTEUR}", "IA, marketing, communication, design : ce qui a changé de janvier à septembre 2026.", "livre-blanc.html") + barre("", "lb") + page_lb + pied(""))
    page_qui()
    (RACINE / ".nojekyll").write_text("")
    if og:
        images_og(nums)
    print(f"{len(nums)} numéro(s) générés.")


def images_og(nums):
    from playwright.sync_api import sync_playwright
    (RACINE / "assets" / "og").mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 627})
        for n in nums:
            k = n["chiffres_cles"][0]
            pg.set_content(f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:627px;background:#e64855;color:#111;font-family:Arimo,"Liberation Sans",Arial,sans-serif;padding:56px 64px;position:relative;overflow:hidden}}
.s{{font-size:24px;font-weight:700}}h1{{font-size:88px;line-height:.92;letter-spacing:-.045em;margin-top:30px;max-width:12.5ch}}
.b{{position:absolute;left:64px;bottom:52px;display:flex;gap:14px}}.b span{{background:#cbe170;font-weight:700;font-size:24px;padding:10px 16px}}.b em{{font-style:normal;font-size:24px;font-weight:700;background:#111;color:#f5f5f2;padding:10px 16px}}
.k{{position:absolute;right:64px;top:150px;width:300px;background:#111;color:#f5f5f2;padding:26px}}.k b{{display:block;font-size:80px;line-height:1;color:#cbe170;letter-spacing:-.03em}}.k p{{font-size:21px;margin-top:10px}}
</style></head><body><div class="s">La veille de {AUTEUR} · N° {n["numero"]} · {e(n["label"])}</div><h1>{e(n["titre"])}</h1>
<div class="k"><b>{e(k["chiffre"])}</b><p>{e(k["texte"])}</p></div><div class="b"><span>IA · MARKETING · COM · DESIGN</span><em>{sum(len(x["faits"]) for x in n["etapes"])} faits · {len(n["chiffres_cles"])} chiffres clés</em></div></body></html>''')
            pg.screenshot(path=str(RACINE / "assets" / "og" / f'{n["slug"]}.png'))
        b.close()


if __name__ == "__main__":
    construire(og="--og" in sys.argv)
