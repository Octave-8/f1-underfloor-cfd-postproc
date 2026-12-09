# f1-underfloor-cfd-postproc

Outils Python de post-traitement aérodynamique développés dans le cadre de mon **TIPE** en école d'ingénieur généraliste, portant sur l'effet de sol sous le fond plat et le diffuseur d'une monoplace de Formule 1 (et la perte d'appui liée au marsouinage / *porpoising*).

## Contexte et état d'avancement

La géométrie 3D du fond plat est en cours de modélisation sous **SolidWorks 2026**. Ce dépôt met en place, en amont de la campagne de calculs CFD (SolidWorks Flow Simulation, SimScale ou OpenFOAM), une chaîne reproductible pour exploiter automatiquement les tableaux de forces en fonction de la garde au sol.

> **Transparence sur les données :** le fichier [ride_height_sweep_demo.csv](data_sample/ride_height_sweep_demo.csv) est un jeu de calibration synthétique servant à tester les formules physiques et les graphiques en attendant l'export des calculs 3D complets.

## Fonctionnalités actuelles

- **Import normalisé** : lecture de tableaux CSV issus d'exports CFD (gestion d'alias de colonnes FR/EN) et lecture des fichiers OpenFOAM `forceCoeffs.dat` (moyenne sur la fin de convergence).
- **Calculs aérodynamiques** : pression dynamique $q = \frac{1}{2}\rho V^2$, coefficients de déportance $C_z$ et de traînée $C_x$, finesse aérodynamique $C_z / C_x$.
- **Détection de décrochage sous effet de sol** : tri des cas par garde au sol $h$, calcul du gradient local $\frac{\Delta C_z}{\Delta h}$ et signalement d'une inversion de pente à faible hauteur (perte d'appui caractéristique du blocage du diffuseur).
- **Sorties** : tableau synthétique en ligne de commande, export JSON et génération optionnelle de courbes `matplotlib` ($C_z(h)$, $C_x(h)$ et finesse).

## Structure du dépôt

```text
f1-underfloor-cfd-postproc/
├── data_sample/
│   ├── README.md
│   └── ride_height_sweep_demo.csv
├── src/f1_underfloor/
│   ├── cli.py        # Interface en ligne de commande
│   ├── models.py     # Structures de données typées
│   ├── parsers.py    # Lecture CSV et OpenFOAM forceCoeffs.dat
│   ├── physics.py    # Calculs Cz, Cx, finesse et gradients dCz/dh
│   └── plotting.py   # Génération des courbes (optionnel, via matplotlib)
└── tests/            # Tests unitaires (pytest / unittest)
```

## Utilisation

Les calculs et la ligne de commande fonctionnent avec **Python 3.9+** sans dépendance externe obligatoire. Pour générer les figures PNG, installer `matplotlib` :

```bash
pip install -r requirements.txt
```

Lancer une analyse sur le jeu de démonstration :

```bash
PYTHONPATH=src python3 -m f1_underfloor.cli analyze data_sample/ride_height_sweep_demo.csv \
  --out outputs/sweep.png \
  --json outputs/summary.json
```

## Lancer les tests

```bash
pytest
# ou sans pytest installé :
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Feuille de route

- Extraction automatisée des profils de pression $C_p(x)$ le long des tunnels Venturi depuis des exports 3D (VTK / CSV).
- Couplage avec un modèle dynamique simplifié à 1 degré de liberté (raideur de suspension + loi $F_z(h)$) pour étudier l'apparition du marsouinage selon la vitesse.
- Scripts d'automatisation pour lancer des séries paramétriques (angle de diffuseur, assiette avant/arrière).

## Licence

Distribué sous licence MIT — voir [LICENSE](LICENSE).
