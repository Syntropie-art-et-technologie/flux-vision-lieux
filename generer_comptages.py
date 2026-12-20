#!/usr/bin/env python3
"""Génère les comptages synthétiques de passages aux portes du lieu fictif.

La simulation fait circuler des visiteurs anonymes dans trois salles
(itinéraires d'une à trois salles, durées de visite variables) et ne
conserve que des **comptages agrégés par capteur et par quart d'heure** :
aucune trajectoire individuelle, aucun identifiant, aucune image. C'est
l'anonymisation par construction que la méthode DS10 pose en principe —
le capteur compte des passages, le système ne connaît que des nombres.

Capteurs : entrée et sortie du bâtiment, entrée et sortie de chaque
salle (Salle A, Salle B, Atelier). Journée type 10h00–19h30, 38 tranches
de 15 minutes ; arrivées jusqu'à 18h00, sorties forcées à la fermeture.
Graine fixe : les comptages sont reproductibles à l'identique.
"""
import csv
import os
import random

GRAINE = 20270306
TRANCHES = 38  # 10h00 → 19h30
DERNIERE_ARRIVEE = 31  # 17h45
SALLES = ["salle_a", "salle_b", "atelier"]
PROFIL_ARRIVEES = [
    6, 9, 12, 14, 15, 14, 12, 11, 10, 11, 12, 13, 12, 11, 12, 14,
    16, 17, 16, 14, 12, 11, 10, 9, 9, 10, 10, 9, 8, 7, 6, 5,
]


def simuler():
    rng = random.Random(GRAINE)
    compteurs = {}  # (capteur, tranche) -> passages

    def noter(capteur, tranche):
        compteurs[(capteur, tranche)] = compteurs.get((capteur, tranche), 0) + 1

    for tranche_arrivee in range(DERNIERE_ARRIVEE + 1):
        for _ in range(PROFIL_ARRIVEES[tranche_arrivee]):
            noter("entree_batiment", tranche_arrivee)
            itineraire = rng.sample(SALLES, rng.choice([1, 2, 2, 3]))
            courant = tranche_arrivee
            for salle in itineraire:
                noter("entree_" + salle, courant)
                duree = rng.randint(2, 6)
                sortie = min(courant + duree, TRANCHES - 1)
                noter("sortie_" + salle, sortie)
                courant = min(sortie + 1, TRANCHES - 1)
            noter("sortie_batiment", min(courant, TRANCHES - 1))
    lignes = []
    capteurs = (["entree_batiment", "sortie_batiment"]
                + ["entree_" + s for s in SALLES]
                + ["sortie_" + s for s in SALLES])
    for capteur in capteurs:
        for tranche in range(TRANCHES):
            lignes.append({
                "tranche": tranche,
                "heure": "%02dh%02d" % (10 + tranche // 4, (tranche % 4) * 15),
                "capteur": capteur,
                "passages": compteurs.get((capteur, tranche), 0),
            })
    return lignes


def main():
    ici = os.path.dirname(os.path.abspath(__file__))
    chemin = os.path.join(ici, "data", "comptages.csv")
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    lignes = simuler()
    with open(chemin, "w", newline="", encoding="utf-8") as flux:
        ecr = csv.DictWriter(flux, fieldnames=["tranche", "heure", "capteur", "passages"])
        ecr.writeheader()
        ecr.writerows(lignes)
    total = sum(l["passages"] for l in lignes if l["capteur"] == "entree_batiment")
    print("comptages ecrits :", chemin, "-", total, "visiteurs simules")


if __name__ == "__main__":
    main()
