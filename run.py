#!/usr/bin/env python3
"""Point d'entrée DS10 : occupation, scénarios comparés, visualisation."""
import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from flux import agregation, scenarios, visualisation


def executer(chemin_comptages, dossier_sortie):
    os.makedirs(dossier_sortie, exist_ok=True)
    lignes = agregation.charger(chemin_comptages)
    occupations, alertes = agregation.occupation(lignes)
    totaux = agregation.totaux_par_capteur(lignes)

    chemin_occupation = os.path.join(dossier_sortie, "occupation.csv")
    with open(chemin_occupation, "w", newline="", encoding="utf-8") as flux:
        ecr = csv.writer(flux)
        ecr.writerow(["tranche", "heure"] + agregation.SALLES)
        for i, ref in enumerate(occupations[agregation.SALLES[0]]):
            ecr.writerow([ref["tranche"], ref["heure"]]
                         + [occupations[s][i]["occupation"] for s in agregation.SALLES])

    bilan_scenarios = {}
    for nom in scenarios.SCENARIOS:
        transformees = scenarios.appliquer(lignes, nom)
        occ, al = agregation.occupation(transformees)
        bilan_scenarios[nom] = {
            "pic_par_salle": {s: agregation.pic(occ[s]) for s in agregation.SALLES},
            "visiteurs_batiment": agregation.totaux_par_capteur(transformees)["entree_batiment"],
            "alertes_occupation_negative": al,
        }
    with open(os.path.join(dossier_sortie, "scenarios.json"), "w", encoding="utf-8") as flux:
        json.dump(bilan_scenarios, flux, ensure_ascii=False, indent=2)
    visualisation.ecrire_html(occupations, totaux,
                              os.path.join(dossier_sortie, "flux.html"))
    return {
        "visiteurs": totaux["entree_batiment"],
        "pics_ordinaire": {s: agregation.pic(occupations[s]) for s in agregation.SALLES},
        "alertes": alertes,
        "scenarios": bilan_scenarios,
    }


def main():
    ici = os.path.dirname(os.path.abspath(__file__))
    parseur = argparse.ArgumentParser(description="Flux de visiteurs — Syntropie (DS10)")
    parseur.add_argument("--comptages", default=os.path.join(ici, "data", "comptages.csv"))
    parseur.add_argument("--output-dir", default=os.path.join(ici, "output"))
    args = parseur.parse_args()
    bilan = executer(args.comptages, args.output_dir)
    print(json.dumps(bilan, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
