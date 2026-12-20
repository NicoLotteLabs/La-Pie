# La Pie 🪶 · 0.3

Une veille GitHub locale pour qui aime fouiller les petits projets open source. La Pie propose jusqu’à trois découvertes par ronde par défaut, sans clé API ni installation des projets trouvés.

## Lancer le tableau de bord

Avec Python 3.10+ et Tkinter, dans le dossier du dépôt, lancez

```sh
python tableau.py
```

Cochez les thèmes, choisissez les priorités et les seuils puis cliquez sur **Enregistrer**. Les deux boutons de recherche enregistrent aussi vos réglages. **Lire** ouvre la dernière sélection avec des liens vers GitHub. **Rapports** ouvre le dossier des rondes.

| Réglage | Valeur initiale | Effet |
| --- | --- | --- |
| Étoiles | 5 à 999 | Bornes incluses pour la recherche normale |
| Activité | 180 jours | Dernier envoi de code selon GitHub |
| Nombre | 3 | De 1 à 6 résultats, au plus un par thème |
| Tri | Étoiles | Alternative par mise à jour récente |
| Premier thème à 0–49 étoiles | Activé | Remplace les seuils pour la première requête seulement |
| Spéciale < 50 | Sur demande | Toutes les requêtes de cette ronde visent 0 à 49 étoiles |

Les onze thèmes couvrent agents IA, synthèse et clonage vocal, vision et automatisation Windows, Android et communications, mémoire et apprentissage local, restauration photo et vidéo, sécurité et chiffrement, OVNI, reconnaissance vocale, Ollama et Godot. OVNI explore notamment le code créatif et l’art génératif. Certains thèmes alternent plusieurs mots-clés GitHub entre les rondes.

Les priorités faible, normale et haute ont un poids de 1, 2 et 3. La Pie interroge d’abord les thèmes dont le rapport entre le nombre de recherches passées plus une et le poids est le plus faible. Les thèmes décochés sont ignorés. Une recherche infructueuse compte dans la rotation.

## Classement par besoin avec Ollama

Dans **Trier par**, choisissez **Sens local** après avoir installé Ollama et téléchargé le modèle avec `ollama pull qwen3-embedding:0.6b`. La saisie libre est facultative. Chaque thème a son propre objectif si le champ reste vide.

Le mode sémantique ignore les seuils habituels et le premier créneau spécial. Il compare jusqu’à 40 résultats par thème triés par mise à jour et, dans la limite des huit requêtes, jusqu’à 40 autres à 0–4 étoiles recherchés par mots-clés dans les README. Le bouton **Spéciale < 50** conserve sa limite. Les requêtes envoyées à GitHub utilisent des mots-clés prédéfinis. Le besoin saisi sert au classement local et figure dans le rapport local.

Ollama compare le besoin au nom, à la description et aux tags de chaque projet par similarité cosinus. Ni les étoiles ni le contenu complet du README ne participent au calcul. Le classement estime la proximité du sujet, sans garantir l’originalité ou la qualité. Si le modèle local est indisponible, le rapport signale le recours au premier résultat admissible.

## Ligne de commande et programmation

```sh
python la_pie.py
python la_pie.py --pepites
python la_pie.py --sortie mon-dossier
python -m unittest -v
```

Le tableau utilise le dossier `rapports` situé à côté de son script. En ligne de commande le dossier par défaut est relatif au répertoire courant. Pour une veille hebdomadaire, programmez le script avec votre planificateur et indiquez le chemin absolu de ce même dossier avec `--sortie`. Aucune tâche système ne s’installe lors du téléchargement.

## Fonctionnement et limites

- Recherche publique sur GitHub, au plus huit requêtes par ronde et quarante résultats examinés par requête. Si le quota est atteint, réessayez plus tard.
- La licence MIT déclarée par GitHub est obligatoire. Forks, dépôts archivés et doublons sont exclus. Une ronde peut rapporter moins de liens que demandé.
- Les descriptions et les thèmes viennent des auteurs des dépôts. Les pistes de test sont génériques. Vérifiez le contenu, les licences des modèles et les dépendances avant toute intégration.
- Les rapports Markdown, les préférences (`reglages.json`), la rotation (`rotation.json`) et les projets déjà proposés (`vus.json`) restent locaux. L’historique de la version 0.1 est conservé. Un verrou empêche deux rondes simultanées dans un même dossier.
- Pour réinitialiser les paramètres, cliquez sur **Rétablir les valeurs par défaut**, puis **Enregistrer**. L’historique est conservé.

## Licence

MIT · NicoLotteLabs
