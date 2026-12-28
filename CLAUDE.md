# Jeu d'avion (Godot 4.8, GDScript)

Jeu de course sans fin en 2D, dans l'esprit des jeux d'arcade mobile façon Jetpack Joyride, avec des personnages, noms et images à nous. Ne jamais reprendre les images, sons, noms ou logos de Jetpack Joyride.

## Le jeu
- Maintenir (doigt, clic gauche, espace) : monter. Relâcher : descendre. L'avion tire tout seul vers l'avant.
- Le décor défile sans fin et accélère petit à petit. Le sol et le plafond ne tuent pas.
- Danger : arcs électriques (verticaux, horizontaux, en diagonale, puis tournants), missiles annoncés par une alerte au bord de l'écran, avions ennemis.
- On change d'univers en route : hangar secret, océan, ville du futur, espace, désert. Un boss à la fin de chaque univers.
- Pièces, bonus (tir triple, aimant, bouclier), missions.
- À débloquer : avions, armes, skins, améliorations. Le héros de départ pilote une luge volante.
- Plateformes : téléphone à l'horizontale et ordi. Une seule main suffit.

## Style
- Pixel art détaillé et éclairé. Résolution interne 480 x 270, agrandie. Filtre de texture : Nearest partout.
- `references/` : 5 maquettes du rendu visé. `fonds/` : les mêmes décors sans personnages. `sprites/` : images transparentes à l'échelle 1:1.
- `fonds/plans/` : les décors du jeu, en 4 plans de 960 px qui bouclent (Parallax2D), dessinés par `generateur/plans.py`. Les boss viennent de `generateur/boss.py`. Un univers = un fichier dans `univers/`. Les images fixes de `fonds/` ne servent plus que de modèle. `generateur/` demande numpy, scipy, pillow.
- À faire en jeu, pas dans les images : hélice, flammes, fumée, explosions, lueurs, tremblement d'écran, petite pause à l'impact.

## Réglages du projet
- Fenêtre 480 x 270, stretch mode `canvas_items`, aspect `expand`, orientation paysage.
- Moteur de rendu `Compatibility` au départ (téléphones et export web).
- Toutes les valeurs dans une seule ressource `res://reglages.tres`. Valeurs de départ, à ajuster en jouant : montée 875 px/s², chute 675 px/s², vitesse verticale max 215 px/s, défilement 150 px/s puis jusqu'à 290, 6,5 tirs par seconde, un boss tous les 2000 m.

## Organisation
- `scenes/` et `scripts/` : jeu, joueur, balle, arc, missile, ennemi, boss, piece, bonus, menu, boutique, fin.
- `articles/` : un fichier par objet de la boutique (prix, effets), listés dans `scripts/catalogue.gd`. Les missions sont dans `scripts/missions.gd`, l'allure des boutons dans `theme.tres`.
- `sons/` : tous fabriqués par `generateur/sons.py` (demande aussi ffmpeg), volumes dans `scripts/sons.gd`. `sprites/heros/` et le logo viennent de `generateur/heros.py`.
- `apparition.gd` place les obstacles par motifs. Il doit toujours rester un passage.
- `sauvegarde.gd` (autoload) écrit dans `user://` : pièces, record, avions, missions.
- Réutiliser les balles, pièces et explosions au lieu de les recréer.

## Exports
- Réglages dans `export_presets.cfg` (Windows, Linux, Web, Android), résultat dans `exports/` (pas dans git). Exemple : `godot --headless --path . --export-release Web`. Il faut les modèles d'export de Godot 4.8.
- Android demande en plus le SDK Android, Java et une clé de signature, à ne jamais mettre dans git. Augmenter `version/code` à chaque nouvelle version. Le nom `com.nezzeur.turbozinc` ne pourra plus changer une fois le jeu sur le Play Store.
- `itch/` : texte, couverture (`generateur/couverture.py`) et captures pour la page itch.io.
- Tout nouveau dossier qui ne sert pas au jeu doit être ajouté à `exclude_filter`. Les icônes viennent de `generateur/icone.py`.

## Méthode
Avancer par étapes. À la fin de chacune, lancer le projet, corriger les erreurs, puis demander à Noa de tester avant de continuer.
1. L'avion qui vole et le décor qui défile. Régler les sensations jusqu'à ce que ce soit agréable.
2. Arcs, missiles, collisions, écran de fin, rejouer.
3. Tirs, ennemis, explosions, tremblement d'écran.
4. Pièces, bonus, score, sauvegarde.
5. Les 5 univers et leurs transitions, puis un boss.
6. Menu, boutique, missions, sons.
7. Exports : Windows, Linux, web, Android, puis iPhone (il faut un Mac).

Vérifier sans ouvrir l'éditeur : `godot --headless --path . --import`, puis `godot --headless --path . --quit-after 300`. Vérifier l'API dans la doc de Godot 4.8, ne pas écrire de code Godot 3.
Noa parle français : répondre simplement, en tutoyant.
