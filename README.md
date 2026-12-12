# ROBO DEPOT — INF444 Intelligence artificielle

Université Galatasaray — Çağatay Akkaya, Rabia Güneyli, Mehmet Danyıldız, Selin Özen.

Simulation interactive de planification multi-agents (MAPF) sur grille. Python 3.11 recommandé. Aucun serveur, compte ou fichier graphique externe nécessaire. Une session graphique locale est nécessaire pour Pygame.

## 1. Installation et lancement

Extraire le ZIP, ouvrir un terminal dans le dossier `robo-depot` (celui qui contient `main.py`). Installer Python 3.11 si nécessaire. Une connexion Internet est nécessaire pour installer les dépendances.

### Linux / macOS

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Si `py` est absent, utiliser `python` après avoir vérifié sa version. L'activation de l'environnement n'est pas nécessaire. Pour les commandes suivantes, remplacer `python` par `.venv/bin/python` (Linux/macOS) ou `.\.venv\Scripts\python.exe` (Windows), ou activer l'environnement dans son terminal.

## 2. Démonstration

Au démarrage, le mode multi-ordre est sélectionné. Appuyer sur Tab une fois pour passer à A* indépendant, puis Entrée pour calculer et animer. Observer les quatre conflits de la carte initiale. Appuyer sur Tab pour sélectionner la priorité fixe, puis Entrée : zéro conflit, makespan 20, SOC 80. Les robots se déplacent simultanément ; les priorités déterminent l'ordre de planification, non l'ordre des mouvements.

| Commande | Action |
|---|---|
| Entrée | Calcul et animation |
| Tab | Changer de méthode |
| Espace | Pause / reprise |
| Gauche / droite | Reculer / avancer d'un pas |
| Haut / bas | Accélérer / ralentir |
| R | Retour au début de l'animation |
| M | Changer de carte prédéfinie |
| C | Comparer les métriques à A* indépendant (puis Entrée) |
| P | Afficher / masquer les trajectoires |
| 1–4 | Sélectionner un robot |
| Clic gauche | Ajouter / retirer un obstacle intérieur |
| Clic milieu / droit | Déplacer le départ / la destination du robot sélectionné |
| Échap | Quitter |

## 3. Vérification du moteur

```bash
python -m unittest discover -s tests -v
```

14 tests attendus. Le moteur est indépendant de Pygame.

## 4. Reproduction des expériences

Les résultats finaux sont déjà inclus dans `results/`. Il n'est pas nécessaire de relancer les campagnes pour utiliser l'application. Pour une vérification rapide (180 exécutions par commande) :

```bash
python benchmark.py --repeats 1 --output verification/time.csv
python benchmark.py --repeats 1 --memory --output verification/memory.csv
python plot_results.py --time verification/time.csv --memory verification/memory.csv --output verification/graphs
```

Pour reproduire les deux campagnes du rapport sans écraser les données originales :

```bash
python benchmark.py --repeats 30 --output verification/full_time.csv
python benchmark.py --repeats 30 --memory --output verification/full_memory.csv
python plot_results.py --time verification/full_time.csv --memory verification/full_memory.csv --output verification/full_graphs
```

Chaque campagne comporte 5 400 exécutions (1 080 scénarios × 5 méthodes). La campagne mémoire peut prendre plusieurs dizaines de minutes. Les temps et allocations dépendent de la machine. Les graines sont déterministes. La mémoire est le pic d'allocations Python, non la RAM totale.

Pour reproduire les 600 comparaisons complémentaires avec BFS et le contrôle de connexité des résultats fournis :

```bash
python audit.py
```

Cette commande régénère `results/exact.csv` et affiche les statistiques de validation. Pour les graphiques des campagnes fournies :

```bash
python plot_results.py
```

Les nouveaux graphiques sont écrits dans `results/graphs/`. Les CSV principaux restent intacts.

## 5. Modèle et résultats

Grille 2D, obstacles statiques, mouvements cardinaux et attente, temps discret. Les robots restent à leur destination après leur arrivée définitive. A* indépendant est la référence non coordonnée. A* spatio-temporel utilise des réservations de sommets et d'arêtes ; les quatre stratégies coordonnées sont fixe, distance décroissante, distance croissante et multi-ordre. Manhattan est l'heuristique. Multi-ordre minimise lexicographiquement le makespan puis le SOC parmi les solutions valides essayées. La planification priorisée à horizon fini ne garantit ni complétude ni optimalité globale.

Sur 1 080 scénarios, multi-ordre résout 873 cas (80,83 %). 201 scénarios sont nécessairement insolubles car au moins un départ est déconnecté de sa destination. Sur les 879 scénarios individuellement connexes, 873 réussissent (99,32 %), sans preuve de solvabilité conjointe des six autres. Sur 120 petites cartes, BFS identifie 111 cartes solubles ; multi-ordre atteint le makespan optimal dans 110 cas.

## 6. Organisation

- `main.py` : interface interactive.
- `engine.py` : modèle, recherche, réservations et validation.
- `benchmark.py` : campagnes expérimentales.
- `audit.py` : BFS exacte, connexité et statistiques complémentaires.
- `plot_results.py` : graphiques à partir des CSV.
- `tests/` : 14 tests unitaires.
- `results/benchmark_time.csv`, `results/benchmark_memory.csv` : campagnes originales.
- `results/exact.csv`, `results/audit.txt`, `results/tests.txt` : validation complémentaire.
- `results/environment.txt` : environnement des campagnes originales.
- `AI_USAGE.md` : déclaration d'utilisation des outils d'IA.

En cas de `ModuleNotFoundError`, réinstaller les dépendances avec le même interpréteur que celui utilisé pour lancer le programme. En cas d'erreur SDL liée à l'affichage, utiliser un ordinateur avec une session graphique locale plutôt qu'un terminal distant sans écran.
