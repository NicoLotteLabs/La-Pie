# La Pie 🪶

**Trois pistes par ronde pour les curieux qui bricolent avec la voix, Ollama et Godot.**

La Pie fouille les dépôts publics de GitHub et produit un rapport Markdown en français. Elle garde les descriptions originales et propose un premier essai par thème. L'historique reste sur votre machine.

## Première ronde

Avec Python 3.10 ou plus récent, depuis le dossier du projet, lancez

```sh
python la_pie.py
```

Ouvrez le nouveau fichier Markdown dans `rapports/`. Pour changer la destination, utilisez `python la_pie.py --sortie mon-dossier`. Chaque dossier conserve son propre historique dans `vus.json`. Pour une veille hebdomadaire, programmez cette commande avec un chemin de sortie absolu dans le planificateur de votre système.

## Comment ça marche

- Trois recherches publiques via l'API GitHub, sans compte ni dépendance Python externe.
- Thèmes configurables dans `THEMES` de `la_pie.py`. Par défaut, reconnaissance vocale en Python, Ollama en Python et extensions Godot.
- Entre 5 et 999 étoiles, activité dans les 180 derniers jours, licence MIT identifiée par GitHub. Les forks et les archives sont exclus.
- Pour chaque thème, premier inédit parmi les 40 premiers résultats triés par étoiles. La sélection peut donc contenir moins de trois liens.
- Aucune installation ni exécution des projets découverts. Vérifiez le code, les licences des modèles et les dépendances avant intégration.

Les quotas GitHub et la connexion peuvent interrompre une ronde. Dans ce cas, relancez-la plus tard. Les pistes de test sont génériques et ne constituent pas une validation technique.

## Tests hors ligne

```sh
python -m unittest -v
```

## Licence

MIT · NicoLotteLabs
