# Flux et vision des lieux — représenter les circulations d'un espace d'exposition

*Un projet du laboratoire public de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com*

---

## Français

### Ce que démontre ce projet

La méthode **DS10 (jumeaux numériques de lieux culturels)** du chantier « Science des données × Ingénierie de systèmes » de Syntropie, à son **niveau représentation** : une cartographie des flux de visiteurs d'un lieu fictif — trois salles, des capteurs de porte, une journée de 10h00 à 19h30 — construite à partir de **comptages agrégés par capteur et par quart d'heure**, et trois scénarios de fréquentation comparables qui transforment la représentation en instrument de décision.

L'anonymisation tient par construction : le fichier d'entrée compte quatre colonnes — tranche, heure, capteur, passages. Aucune trajectoire individuelle, aucun identifiant, aucune image ne traverse le système ; un test vérifie ce schéma. La simulation qui génère les comptages fait circuler 357 visiteurs anonymes (graine fixe, journée reproductible) et ne conserve que les nombres de passages. L'occupation de chaque salle se calcule par cumul des entrées et sorties ; le scénario « vernissage » injecte une vague d'arrivées du soir déclarée dans le code et porte le pic de soirée de la Salle A de 41 à 62 personnes ; le scénario « pluie » creuse la matinée et reporte le public sur l'après-midi. La visualisation livre la carte de chaleur des occupations et la matrice des passages par capteur.

### Le service vendable

Le niveau initial de DS10 : modèle fonctionnel du lieu, cartographie des espaces et des flux, hypothèses de fréquentation explicites, scénarios comparés et rapport de limites — l'étude qui précède tout jumeau connecté et qui sert déjà les décisions de programmation, d'ouverture de salles et de renfort d'accueil. La part vendable des jumeaux numériques pour une structure comme Syntropie se situe dans cette couche de préparation, de données et de protocoles de cohérence entre le terrain et le modèle.

### Phasage

- **Phase 1 — Jackson Cardoso Leite + IA (ce démonstrateur).** Représentation du lieu, comptages agrégés, occupation par salle, scénarios documentés, visualisation des flux : la couche de conception et de lecture, adossée au travail de Jackson sur l'espace, la scénographie et la sculpture.
- **Phase 2 — Brendon Lucas Pereira da Silva, data scientist senior, dans le cadre d'un service contracté à rémunération garantie.** Ses compétences portent la fidélité quantitative : **vision par ordinateur** et comptage automatisé à partir de caméras (son terrain au Centro de Operações Rio : détection et comptage par YOLO, suivi opérationnel en temps réel), estimation des paramètres de flux, modèles temporels, calibration du modèle sur les observations, **industrialisation** des pipelines de comptage — chaque traitement d'images précédé de l'analyse des finalités, de la nécessité et des bases légales, et conçu pour ne conserver que des agrégats. Son intervention démarre à la signature du contrat de service.

### Architecture

```
flux-vision-lieux/
├── generer_comptages.py      # simulation anonymisée, comptages agrégés (graine fixe)
├── data/comptages.csv        # tranche, heure, capteur, passages — agrégats uniquement
├── src/flux/
│   ├── agregation.py         # occupation par salle, pics, totaux, alertes de cohérence
│   ├── scenarios.py          # ordinaire, vernissage (vague du soir déclarée), pluie
│   └── visualisation.py      # carte de chaleur HTML + matrice des flux
├── run.py                    # occupation, bilan des scénarios, visualisation
├── tests/                    # 4 tests : schéma d'agrégats, occupation, conservation, scénarios
└── output/                   # occupation.csv, scenarios.json, flux.html
```

### Utilisation

```bash
python generer_comptages.py
python run.py
python -m unittest discover -s tests -v
```

### Licence

MIT — voir `LICENSE`. Comptages synthétiques ; le système ne manipule que des agrégats, aucune donnée personnelle.
