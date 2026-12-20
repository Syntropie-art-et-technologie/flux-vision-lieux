"""Agrégation des comptages : occupation par salle, pics, totaux.

L'occupation d'une salle à une tranche est le cumul de ses entrées moins
ses sorties depuis l'ouverture. Une occupation calculée négative révèle
un défaut de capteur ou de comptage : elle est ramenée à zéro et
comptée comme alerte, jamais laissée silencieuse.
"""
import csv

SALLES = ["salle_a", "salle_b", "atelier"]


def charger(chemin):
    lignes = []
    with open(chemin, newline="", encoding="utf-8") as flux:
        for ligne in csv.DictReader(flux):
            lignes.append({
                "tranche": int(ligne["tranche"]),
                "heure": ligne["heure"],
                "capteur": ligne["capteur"],
                "passages": int(ligne["passages"]),
            })
    return lignes


def occupation(lignes):
    """Renvoie (occupation par salle et par tranche, nombre d'alertes)."""
    par_capteur = {}
    heures = {}
    for l in lignes:
        par_capteur.setdefault(l["capteur"], {})[l["tranche"]] = l["passages"]
        heures[l["tranche"]] = l["heure"]
    tranches = sorted(heures)
    resultat = {salle: [] for salle in SALLES}
    alertes = 0
    niveaux = {salle: 0 for salle in SALLES}
    for tranche in tranches:
        for salle in SALLES:
            niveaux[salle] += par_capteur.get("entree_" + salle, {}).get(tranche, 0)
            niveaux[salle] -= par_capteur.get("sortie_" + salle, {}).get(tranche, 0)
            if niveaux[salle] < 0:
                alertes += 1
                niveaux[salle] = 0
            resultat[salle].append({
                "tranche": tranche, "heure": heures[tranche],
                "occupation": niveaux[salle],
            })
    return resultat, alertes


def totaux_par_capteur(lignes):
    totaux = {}
    for l in lignes:
        totaux[l["capteur"]] = totaux.get(l["capteur"], 0) + l["passages"]
    return totaux


def pic(occupation_salle):
    return max((l["occupation"] for l in occupation_salle), default=0)
