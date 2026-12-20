"""Visualisation : carte de chaleur des occupations et matrice des flux."""
import html


def _couleur(valeur, maximum):
    if maximum == 0:
        return "#eef2f8"
    ratio = valeur / maximum
    # dégradé bleu Syntropie : du très clair au bleu profond
    r = int(238 - ratio * (238 - 11))
    g = int(242 - ratio * (242 - 61))
    b = int(248 - ratio * (248 - 145))
    return "rgb(%d,%d,%d)" % (r, g, b)


def ecrire_html(occupations, totaux, chemin):
    salles = list(occupations)
    maximum = max((l["occupation"] for s in salles for l in occupations[s]), default=0)
    entetes = "".join("<th>{}</th>".format(html.escape(occupations[salles[0]][i]["heure"]))
                      for i in range(0, len(occupations[salles[0]]), 2))
    lignes = []
    for salle in salles:
        cellules = "".join(
            '<td style="background:{}" title="{} : {}">{}</td>'.format(
                _couleur(occupations[salle][i]["occupation"], maximum),
                salle, occupations[salle][i]["heure"], occupations[salle][i]["occupation"])
            for i in range(0, len(occupations[salle]), 2))
        lignes.append("<tr><th>{}</th>{}</tr>".format(html.escape(salle), cellules))
    flux = "".join(
        "<tr><td>{}</td><td>{}</td></tr>".format(html.escape(c), t)
        for c, t in sorted(totaux.items()))
    page = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>Flux de visiteurs — représentation du lieu</title>
<style>body{{font-family:Georgia,serif;margin:2rem auto;max-width:70rem;color:#14213d}}
table{{border-collapse:collapse;margin:1rem 0}}td,th{{border:1px solid #9db4d0;padding:.25rem .4rem;text-align:center;font-size:.85rem}}
h1,h2{{color:#0b3d91}}</style></head><body>
<h1>Flux de visiteurs — journée ordinaire du lieu fictif</h1>
<p>Occupation par salle et par demi-heure (échantillonnage des tranches paires),
calculée depuis les seuls comptages agrégés des capteurs de porte.</p>
<table><tr><th>Salle</th>{entetes}</tr>
{lignes}</table>
<h2>Passages totaux par capteur</h2>
<table><tr><th>Capteur</th><th>Passages</th></tr>
{flux}</table>
<p>Syntropie — démonstrateur DS10, niveau représentation. Comptages synthétiques, agrégats uniquement.</p>
</body></html>""".format(entetes=entetes, lignes="\n".join(lignes), flux=flux)
    with open(chemin, "w", encoding="utf-8") as flux:
        flux.write(page)
    return chemin
