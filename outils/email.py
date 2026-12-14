"""E-mail de la veille du lundi (Brevo), généré depuis contenu/numeros/NNN.json.

Usage :
    python3 outils/email.py 007        (un numéro)
    python3 outils/email.py            (le dernier numéro)

Sortie :
    emails/NNN.html          HTML codé à la main, prêt à coller dans une campagne Brevo
    assets/email/NNN.jpg     bandeau du haut (logo + photo de une + numéro), rendu par Playwright
    assets/email/num-1..4.png   petits carrés rouges penchés qui portent les numéros de partie

Les images sont servies par GitHub Pages : il faut pousser le dépôt AVANT d'envoyer la campagne.

Clé optionnelle dans NNN.json :
    "email": {"preheader": "...", "intro": "...", "question": "..."}
    - preheader : texte d'aperçu dans la boîte de réception (sinon : 1re phrase du chapo)
    - intro     : paragraphe d'ouverture (sinon : le chapo)
    - question  : question posée aux lecteurs avant la signature (sinon : rien)
"""
import json, pathlib, sys, html

RACINE = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://benegermaine.github.io/veille/"
AUTEUR = "Bénédicte Lallement"
ROUGE, VERT, NOIR, GRIS, FOND = "#e64855", "#cbe170", "#111111", "#5f5a59", "#f5f5f2"
POLICE = "Arimo,Arial,Helvetica,sans-serif"   # Arimo a les mêmes métriques qu'Arial : repli invisible
ADRESSE = "Bénédicte Lallement · 18 rue Mérot, 91260 Juvisy-sur-Orge"


def e(t):
    return html.escape(str(t), quote=True)


# ---------------------------------------------------------------- images
def images(n):
    from playwright.sync_api import sync_playwright
    dossier = RACINE / "assets" / "email"
    dossier.mkdir(parents=True, exist_ok=True)
    img = n.get("image") or {}
    src = ""
    if img.get("src"):   # image intégrée en base64 : set_content ne charge pas les fichiers locaux
        import base64
        src = "data:image/jpeg;base64," + base64.b64encode((RACINE / img["src"]).read_bytes()).decode()
    filtre = "grayscale(1) contrast(1.08)" if img.get("style", "photo") == "photo" else "none"
    ajust = "contain" if img.get("format") == "schema" else "cover"
    css_font = '<link href="https://fonts.googleapis.com/css2?family=Arimo:wght@400;700&display=swap" rel="stylesheet">'
    photo = (f'<div class="aplat"></div><img class="ph" src="{src}">' if src else '<div class="aplat plein"></div>')
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 640})
        pg.set_content(f'''<!doctype html><html><head><meta charset="utf-8">{css_font}<style>
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:640px;background:#fff;font-family:Arimo,"Liberation Sans",Arial,sans-serif;color:{NOIR};position:relative;overflow:hidden}}
.logo{{position:absolute;left:64px;top:46px;display:flex;align-items:baseline;gap:12px}}
.bene{{font-size:34px;font-weight:700}}
.wm{{font-size:68px;font-weight:700;letter-spacing:-.04em}}
.g{{display:inline-block;background:{ROUGE};color:#fff;padding:0 12px;margin-right:2px;transform:rotate(-6deg);border-radius:4px}}
.pt{{color:{ROUGE}}}
.date{{position:absolute;right:64px;top:58px;font-size:30px;font-weight:700;text-align:right;line-height:1.35}}
.date span{{display:block;font-weight:400;color:{GRIS}}}
.aplat{{position:absolute;left:40px;top:180px;width:1096px;height:434px;background:{(n.get("couleur_tendance") or {}).get("hex", VERT)};border-radius:10px}}
.aplat.plein{{background:{NOIR}}}
.ph{{position:absolute;left:64px;top:156px;width:1096px;height:434px;object-fit:{ajust};background:#f5f5f2;border-radius:10px;filter:{filtre}}}
.num{{position:absolute;left:96px;top:470px;width:150px;height:150px;background:{ROUGE};color:#fff;transform:rotate(-6deg);border-radius:6px;
display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 18px 40px rgba(17,17,17,.25)}}
.num small{{font-size:24px;font-weight:700;letter-spacing:.08em}}.num b{{font-size:86px;line-height:.9;letter-spacing:-.04em}}
</style></head><body>
<div class="logo"><span class="bene">Béné</span><span class="wm"><span class="g">G</span>ermaine<span class="pt">.</span></span></div>
<div class="date">la veille du lundi<span>{e(n["label"])}</span></div>
{photo}<div class="num"><small>N°</small><b>{n["numero"]}</b></div>
</body></html>''')
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(dossier / f'{n["slug"]}.jpg'), type="jpeg", quality=82)
        # petits carrés numérotés (une fois pour toutes)
        pg.set_viewport_size({"width": 96, "height": 96})
        for i in range(1, 5):
            pg.set_content(f'''<!doctype html><html><head><meta charset="utf-8">{css_font}<style>
*{{margin:0}}body{{width:96px;height:96px;background:transparent;display:flex;align-items:center;justify-content:center;font-family:Arimo,"Liberation Sans",Arial,sans-serif}}
div{{width:68px;height:68px;background:{ROUGE};color:#fff;font-weight:700;font-size:38px;display:flex;align-items:center;justify-content:center;transform:rotate(-6deg);border-radius:4px}}
</style></head><body><div>{i}</div></body></html>''')
            pg.wait_for_timeout(200)
            pg.screenshot(path=str(dossier / f"num-{i}.png"), omit_background=True)
        b.close()


# ---------------------------------------------------------------- blocs HTML
def ligne(contenu, haut=0, bas=0, cls="px"):
    return f'<tr><td class="{cls}" style="padding:{haut}px 40px {bas}px 40px;">{contenu}</td></tr>\n'


def surtitre(t, couleur=ROUGE):
    return (f'<p class="lbl" style="margin:0 0 14px 0;font-family:{POLICE};font-size:12px;line-height:16px;font-weight:bold;'
            f'letter-spacing:0.14em;text-transform:uppercase;color:{couleur};">{e(t)}</p>')


def filet(acc=VERT):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td style="width:48px;height:4px;background-color:{acc};font-size:0;line-height:0;border-radius:2px;">&nbsp;</td></tr></table>')


def chiffres(n):
    ks = n["chiffres_cles"][:4]
    acc = (n.get("couleur_tendance") or {}).get("hex", VERT)
    cell = lambda k, i: (
        f'<td class="col" width="50%" valign="top" style="width:50%;padding:0 {12 if i % 2 == 0 else 0}px 22px {0 if i % 2 == 0 else 12}px;">'
        f'<p style="margin:0;font-family:{POLICE};font-size:34px;line-height:38px;font-weight:bold;letter-spacing:-0.03em;color:{ROUGE if i in (0, 3) else NOIR};">{e(k["chiffre"])}</p>'
        f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 10px 0;"><tr><td style="width:32px;height:3px;background-color:{acc if i % 2 else VERT};font-size:0;line-height:0;">&nbsp;</td></tr></table>'
        f'<p style="margin:0;font-family:{POLICE};font-size:14px;line-height:21px;color:{NOIR};">{e(k["texte"])}</p>'
        f'<p style="margin:6px 0 0 0;font-family:{POLICE};font-size:12px;line-height:17px;"><a href="{e(k["url"])}" style="color:{GRIS};text-decoration:underline;">{e(k["source"])}</a></p></td>')
    rangs = ""
    for i in range(0, len(ks), 2):
        paire = ks[i:i + 2]
        rangs += "<tr>" + "".join(cell(k, i + j) for j, k in enumerate(paire)) + ("<td class=\"col\" width=\"50%\"></td>" if len(paire) == 1 else "") + "</tr>"
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rangs}</table>'


def etapes(n, lien):
    out = ""
    for i, et in enumerate(n["etapes"][:4], 1):
        faits = [n["faits"][fid] for fid in et["faits"] if fid in n["faits"]]
        items = "".join(
            f'<p style="margin:0 0 8px 0;font-family:{POLICE};font-size:15px;line-height:23px;color:{NOIR};">'
            f'<span style="color:{ROUGE};font-weight:bold;">→</span>&nbsp; {e(f["titre"])}</p>' for f in faits)
        out += (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 22px 0;"><tr>'
                f'<td width="56" valign="top" style="width:56px;padding:0 14px 0 0;">'
                f'<img src="{SITE}assets/email/num-{i}.png" width="48" height="48" alt="{i}" style="display:block;width:48px;height:48px;border:0;"></td>'
                f'<td valign="top" style="padding:8px 0 0 0;">'
                f'<p style="margin:0 0 10px 0;font-family:{POLICE};font-size:19px;line-height:25px;font-weight:bold;letter-spacing:-0.01em;color:{NOIR};">'
                f'<a href="{lien}#{e(et["id"])}" style="color:{NOIR};text-decoration:none;">{e(et["titre"])}</a></p>{items}</td></tr></table>')
    return out


def metier(n, lien):
    ms = n.get("metier") or []
    if isinstance(ms, dict):
        ms = [ms]
    out = ""
    for m in ms:
        out += (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 16px 0;"><tr>'
                f'<td class="mchif" width="110" valign="top" style="width:110px;padding:0 16px 0 0;font-family:{POLICE};font-size:26px;line-height:30px;font-weight:bold;letter-spacing:-0.03em;color:{ROUGE};">{e(m.get("chiffre", ""))}</td>'
                f'<td valign="top" style="font-family:{POLICE};">'
                f'<p style="margin:0 0 2px 0;font-size:11px;line-height:16px;font-weight:bold;letter-spacing:0.12em;text-transform:uppercase;color:{GRIS};">{e(m.get("theme", ""))}</p>'
                f'<p style="margin:0;font-size:16px;line-height:23px;font-weight:bold;color:{NOIR};">{e(m["titre"])}</p></td></tr></table>')
    return out


def regard(n):
    r = n.get("regard") or {}
    if r.get("statut") != "valide":
        return ""   # « Mon regard » n'apparaît que validé par Béné
    return (f'<tr><td class="px" style="padding:12px 40px 8px 40px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{(n.get("couleur_tendance") or {}).get("hex", VERT)};border-radius:10px;"><tr>'
            f'<td class="rg" style="padding:30px 32px 30px 32px;">'
            f'<p style="margin:0 0 4px 0;font-family:Georgia,serif;font-size:56px;line-height:40px;font-weight:bold;color:{NOIR};">“</p>'
            f'<p class="lbl" style="margin:0 0 12px 0;font-family:{POLICE};font-size:12px;line-height:16px;font-weight:bold;letter-spacing:0.14em;text-transform:uppercase;color:{NOIR};">Mon regard</p>'
            f'<p class="quote" style="margin:0;font-family:{POLICE};font-size:17px;line-height:27px;color:{NOIR};">{e(r["texte"])}</p>'
            f'<p style="margin:16px 0 0 0;font-family:{POLICE};font-size:14px;line-height:20px;font-weight:bold;color:{NOIR};">{AUTEUR}</p>'
            f'</td></tr></table></td></tr>\n')


def bouton(href, texte):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td bgcolor="{NOIR}" style="background-color:{NOIR};border-radius:50px;">'
            f'<a class="ctabtn" href="{href}" style="display:inline-block;padding:16px 30px;font-family:{POLICE};font-size:16px;line-height:20px;font-weight:bold;color:#ffffff;text-decoration:none;border-radius:50px;">{e(texte)} &nbsp;→</a>'
            f'</td></tr></table>')


# ---------------------------------------------------------------- page
def email(n):
    slug = n["slug"]
    lien = f"{SITE}numeros/{slug}.html"
    mail = n.get("email") or {}
    chapo = n["chapo"] if isinstance(n["chapo"], list) else [n["chapo"]]
    preheader = mail.get("preheader") or chapo[0].split(". ")[0]
    intro = [mail["intro"]] if mail.get("intro") else chapo
    img = n.get("image") or {}
    alt = f'Béné Germaine, la veille du lundi n° {n["numero"]}, {n["label"]}' + (f' : {img["alt"]}' if img.get("alt") else "")
    nb_faits = sum(len(x["faits"]) for x in n["etapes"])

    corps = ""
    corps += ligne(surtitre(f'N° {n["numero"]} · {n["label"]}') +
                   f'<h1 class="h1" style="margin:0 0 18px 0;font-family:{POLICE};font-size:32px;line-height:38px;font-weight:bold;letter-spacing:-0.025em;color:{NOIR};">{e(n["titre"])}</h1>' +
                   "".join(f'<p style="margin:0 0 14px 0;font-family:{POLICE};font-size:16px;line-height:25px;color:{NOIR};">{e(p)}</p>' for p in intro) +
                   filet((n.get("couleur_tendance") or {}).get("hex", VERT)), 34, 8)
    corps += ligne(surtitre("Les chiffres à retenir") + chiffres(n), 30, 4)
    corps += ligne(surtitre(f"Les faits de la semaine · {nb_faits}") + etapes(n, lien), 18, 0)
    if n.get("metier"):
        corps += ligne(surtitre("Le métier, au-delà de l'IA", GRIS) + metier(n, lien), 8, 8)
    corps += regard(n)
    corps += ligne(bouton(lien, "Lire la veille complète et les sources") +
                   f'<p style="margin:16px 0 0 0;font-family:{POLICE};font-size:14px;line-height:21px;color:{GRIS};">Chaque fait y est daté, sourcé et expliqué : ce qu\'il change pour une équipe marketing B2B.</p>', 26, 8)
    if mail.get("question"):
        corps += ligne(f'<p style="margin:0;font-family:{POLICE};font-size:17px;line-height:26px;font-weight:bold;color:{NOIR};">{e(mail["question"])}</p>'
                       f'<p style="margin:6px 0 0 0;font-family:{POLICE};font-size:15px;line-height:23px;color:{NOIR};">Répondez simplement à ce mail, je lis tout.</p>', 26, 0)
    corps += ligne(
        f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
        f'<td width="6" style="width:6px;background-color:{ROUGE};border-radius:3px;font-size:0;line-height:0;">&nbsp;</td>'
        f'<td style="padding:2px 0 2px 16px;font-family:{POLICE};font-size:14px;line-height:22px;color:{NOIR};">'
        f'<strong style="font-size:16px;">{AUTEUR}</strong><br>Marketing &amp; communication B2B · Béné Germaine<br>'
        f'<a href="https://www.linkedin.com/in/benedicte-lallement" style="color:{ROUGE};text-decoration:none;font-weight:bold;">LinkedIn</a> · '
        f'<a href="{SITE}" style="color:{ROUGE};text-decoration:none;font-weight:bold;">La veille du lundi</a> · '
        f'<a href="{SITE}livre-blanc.html" style="color:{ROUGE};text-decoration:none;font-weight:bold;">Le livre blanc 2026</a></td></tr></table>', 30, 34)

    return f'''<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" lang="fr">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<meta name="x-apple-disable-message-reformatting"/>
<meta name="color-scheme" content="light only"/>
<meta name="supported-color-schemes" content="light only"/>
<title>{e(n["titre"])}</title>
<!--[if mso]><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml><![endif]-->
<link href="https://fonts.googleapis.com/css2?family=Arimo:wght@400;700&display=swap" rel="stylesheet"/>
<style type="text/css">
  body, table, td, a {{ -webkit-text-size-adjust:100%; -ms-text-size-adjust:100%; }}
  table, td {{ mso-table-lspace:0pt; mso-table-rspace:0pt; }}
  img {{ -ms-interpolation-mode:bicubic; border:0; outline:none; text-decoration:none; }}
  body {{ margin:0 !important; padding:0 !important; width:100% !important; }}
  :root {{ color-scheme: light only; supported-color-schemes: light only; }}
  a {{ color:{ROUGE}; }}
  @media only screen and (max-width:620px) {{
    .wrap {{ width:100% !important; }}
    .px {{ padding-left:22px !important; padding-right:22px !important; }}
    .h1 {{ font-size:26px !important; line-height:32px !important; }}
    .col {{ display:block !important; width:100% !important; box-sizing:border-box; padding-left:0 !important; padding-right:0 !important; }}
    .rg {{ padding:24px 20px !important; }}
    .quote {{ font-size:16px !important; line-height:25px !important; }}
    .mchif {{ width:84px !important; font-size:22px !important; }}
    .ctabtn {{ padding:14px 20px !important; font-size:15px !important; }}
  }}
</style>
</head>
<body style="margin:0;padding:0;background-color:{FOND};">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:{FOND};">{e(preheader)}{"&zwnj;&nbsp;" * 60}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{FOND};">
<tr><td align="center" style="padding:24px 10px 24px 10px;">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background-color:#ffffff;border-radius:12px;">
<tr><td style="padding:0;font-size:0;line-height:0;">
<a href="{lien}"><img src="{SITE}assets/email/{slug}.jpg" width="600" alt="{e(alt)}" style="display:block;width:100%;max-width:600px;height:auto;border:0;border-radius:12px 12px 0 0;"/></a></td></tr>
{corps}</table>
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;">
<tr><td class="px" style="padding:22px 40px 8px 40px;font-family:{POLICE};font-size:12px;line-height:18px;color:{GRIS};text-align:center;">
Vous recevez ce mail parce que vous vous êtes inscrit·e à la veille de Béné Germaine. Votre adresse sert uniquement à cet envoi et est conservée 3 ans au plus.<br/>
{ADRESSE}<br/>
<a href="{{{{ mirror }}}}" style="color:{GRIS};text-decoration:underline;">Voir dans le navigateur</a> · <a href="{{{{ unsubscribe }}}}" style="color:{GRIS};text-decoration:underline;">Se désinscrire</a>
</td></tr></table>
</td></tr></table>
</body></html>
'''


def main():
    nums = sorted((RACINE / "contenu" / "numeros").glob("*.json"))
    cible = sys.argv[1] if len(sys.argv) > 1 else nums[-1].stem
    n = json.loads((RACINE / "contenu" / "numeros" / f"{cible}.json").read_text(encoding="utf-8"))
    images(n)
    (RACINE / "emails").mkdir(exist_ok=True)
    sortie = RACINE / "emails" / f'{n["slug"]}.html'
    sortie.write_text(email(n), encoding="utf-8")
    print(f"{sortie.relative_to(RACINE)} ({sortie.stat().st_size // 1024} Ko) + assets/email/{n['slug']}.jpg")


if __name__ == "__main__":
    main()
