<!-- =============================================================================
HYDRA-UMC-EDITOR-URDF - Desktop URDF creator and editor for the model catalogue of HYDRA-UMC-STUDIO
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-EDITOR-URDF banner" width="100%">
</p>

# 🖌️ HYDRA-UMC-EDITOR-URDF

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | 🇫🇷 <b>Français</b> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🖌️ Créateur/Éditeur graphique de URDF pour le catalogue de modèles de HYDRA-UMC-STUDIO

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.12-3776AB.svg" alt="Language">
  <img src="https://img.shields.io/badge/Framework-PySide6-41CD52.svg" alt="Framework">
  <img src="https://img.shields.io/badge/Format-URDF-red.svg" alt="Format">
  <img src="https://img.shields.io/badge/Tests-743%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-established-2EA44F.svg" alt="Maturity">
</p>

---

---

**Vérification d'honnêteté - ce qui fonctionne réellement aujourd'hui :** Rien de cela n'a été vérifié sur un robot physique. Le noyau de logique pure - analyse/export URDF (`urdf/parser.py`, `urdf/writer.py`), validation de faisabilité DOF (`urdf/dof.py`), cinématique directe (`render/kinematics.py`), estimation d'inertie (`inertia_calc.py`), résolution des références de maillage et téléchargement de zipball GitHub (`source/scan.py`, `source/github_fetcher.py`, `source/local_folder.py`), le modèle en mémoire (`models.py`), la liste de la galerie (`gallery.py`) et le chargeur i18n (`i18n.py`) - est réel et couvert par 743 tests passants (`tests/`), dont aucun n'importe PySide6/PyOpenGL sauf les quelques-uns qui ouvrent sans écran l'écran DOF, le panneau de validation physique et le deck Qt Quick (ils sont ignorés là où les bibliothèques de plateforme Qt manquent). `test_github_fetcher.py` simule chaque appel réseau - un vrai téléchargement de zipball GitHub a été exécuté manuellement, jamais dans le cadre de la suite automatisée. La couche Qt/OpenGL (`render/viewport.py` et son `UrdfGLRenderer`, `render/mesh.py`, chaque panneau `ui/*`, et l'`OffscreenUrdfRenderer` du deck `--qtquick`) est du code réel et fonctionnel mais avec une couverture de test automatisée seulement pour l'écran DOF et le panneau de validation physique (sans écran) - le reste a besoin d'un vrai affichage/plugin de plateforme Qt, que la CI n'a pas, donc il est vérifié à la main, pas par une suite de tests. Le `StudioClient` de `server/client.py` (login/push/pull contre le `server.ts` de HYDRA-UMC-SERVER) est du code HTTP réel, testé contre un petit serveur local qui respecte le contrat de `server.ts` (le jeton à chaque appel, une collision de nom, le téléchargement d'un modèle, une réponse hostile). L'expansion xacro et le chargement de maillages COLLADA (`.dae`) sont des non-fonctionnalités explicites et nommées (une erreur claire, pas une mauvaise analyse silencieuse) - voir la note d'honnêteté dans l'Aperçu ci-dessous et les sections Analyse URDF/Chargement des maillages pour le pourquoi. Voir `CHANGELOG.md` pour ce qui a été livré exactement jusqu'à présent. La seule exception est facultative : avec `xacro_expand` à true dans `hydra_editor_urdf_config.json` et l'outil `xacro` installé sur la machine, un fichier xacro est expansé par cet outil (rien n'est fourni avec l'application).

> **État de la sûreté et de la cybersécurité :** cet écosystème n'est pas un système de sécurité certifié. Il n'existe pas encore de chaîne d'E-STOP matérielle, ni de limites ou de verrouillages imposés par le firmware; des commandes de mouvement n'ont déplacé de vraies machines que sur une imprimante 3D et une machine de placement (pick and place), pas sur une CNC ni un laser, et aucun arrêt ici n'est une fonction de sécurité ; les images de firmware sont contrôlées par CRC-32 et une signature Ed25519, et une compilation de version refuse les clés de développement publiées (les chargeurs d'URTC derrière le relais n'utilisent plus de clé partagée : la carte principale vérifie un enregistrement Ed25519 contre une table de clés publiques, et une carte d'extension n'installe une image que si la carte principale lui a confirmé cette image exacte) ; TLS et TLS mutuel sont optionnels et désactivés par défaut ; aucune carte propre n'a encore été assemblée ni testée. Lisez la [base de sécurité](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) et le [modèle de menaces](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) avant de vous fier à une affirmation d'ici pour la sécurité d'une personne.

---

## 📋 En un coup d'œil

| | |
|---|---|
| Version | `0.2.5` |
| Maturité | Établi |
| Tests | 743 (`python -m pytest tests -q`) |
| Technologie | Python / PySide6 / Qt6 / OpenGL |
| Cible | Le PC de la personne qui l'utilise |
| Sur matériel réel | Sans objet : rien ici ne s'exécute sur du matériel |

**Aller à :** [Présentation](#-présentation) · [Architecture](#-architecture) · [Fonctionnalités](#-fonctionnalités) · [Sécurité et protection](#-sécurité-et-protection) · [Interfaces](#-interfaces) · [Configuration](#-configuration) · [Démarrage rapide](#-démarrage-rapide) · [Tests](#-tests) · [Dépannage](#-dépannage) · [Structure du dépôt](#-structure-du-dépôt) · [Projets liés](#-projets-liés)

## 🚦 État du projet

Chaque ligne est une partie de ce dépôt et le feu dit où elle en est aujourd'hui. Elle est écrite d'après ce que le dépôt peut montrer (tests, compilations, exécutions), pas d'après ce qui est prévu.

🟢 Fait et vérifié · 🟡 Fonctionne, avec des limites connues · 🟠 À moitié fait ou pas encore vérifié · 🔴 Pas fait ou ne fonctionne pas · ⚪ Sans objet

| Domaine | État | Ce que cela veut dire ici |
|---|---|---|
| Logiciel | 🟢 | Complet pour son usage et stable ; la vérification d'honnêteté de ce README liste les limites connues |
| Tests | 🟢 | 743 tests automatiques, exécutés à chaque modification |
| Matériel réel | ⚪ | Sans objet : rien ici ne s'exécute sur du matériel |
| Déploiement | 🟠 | Publié comme release ; l'installation sur une machine propre est documentée mais non consignée |
| Langues et accessibilité | 🟡 | L'interface et son aide sont en huit langues ; l'usage au clavier et avec un lecteur d'écran n'a pas été testé |
| Documentation | 🟢 | README en huit langues, vérifié par rapport au manifeste à chaque modification |

## 🎯 Présentation

**HYDRA-UMC EDITOR-URDF** est l'outil de bureau qui transforme le fait de « porter un nouveau robot dans le catalogue de modèles de [HYDRA-UMC STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO) » - jusqu'ici une investigation manuelle, propre à chaque robot - en un flux de travail graphique et reproductible. Chaque modèle de robot réel du catalogue de STUDIO y est arrivé de la même façon par le passé : trouver un dépôt de description sur GitHub, comprendre comment ses références de maillage se résolvent, compter les degrés de liberté de sa chaîne cinématique, vérifier si STUDIO peut réellement en piloter autant, et placer le résultat à la main dans `public/models/`. Cette application automatise l'ensemble de ce processus - récupérer les fichiers source depuis une URL GitHub ou un dossier local déjà téléchargé, résoudre chaque référence `<mesh filename="...">` (URIs `package://` incluses) contre les fichiers réels présents sur le disque, valider le nombre de DDL de la chaîne par rapport à ce que la cinématique de STUDIO prend en charge aujourd'hui, éditer couleur/échelle/limites de joint/type de joint avec un aperçu 3D en direct, et pousser le résultat final directement vers un serveur STUDIO en cours d'exécution.

Construit avec **Python** et **PySide6/Qt6**, en utilisant les mêmes patrons architecturaux déjà validés dans l'autre outil de bureau de cet écosystème, [HYDRA-UMC SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE) : un espace de travail ancrable (`QDockWidget`) de style Photoshop/Fusion 360, une vue 3D OpenGL écrite à la main (`QOpenGLWidget` + shaders GLSL 3.3 en profil core, aucun chemin hérité `glBegin`/`glEnd`), et un objet contrôleur central unique qui possède l'état et que chaque panneau de l'interface écoute via des signaux Qt. Réutiliser ce patron ici - plutôt que d'explorer une nouvelle pile UI/rendu pour un outil frère du même écosystème - est un choix délibéré, pas un oubli.

**Note d'honnêteté, conforme à la même convention de documentation que le reste de cet écosystème :** cette application n'expanse pas les macros [xacro](http://wiki.ros.org/xacro), et ne charge pas les maillages COLLADA (`.dae`). Ce sont là deux limitations explicites et nommées (un message d'erreur clair, pas une analyse silencieusement erronée ou un lien manquant dans la vue 3D) plutôt qu'une tentative à moitié implémentée - voir les sections **Analyse de URDF** et **Chargement des maillages** ci-dessous pour comprendre pourquoi une véritable prise en charge de l'un ou l'autre exigerait un travail supplémentaire conséquent. La seule exception est facultative : avec `xacro_expand` à true dans `hydra_editor_urdf_config.json` et l'outil `xacro` installé sur la machine, un fichier xacro est expansé par cet outil (rien n'est fourni avec l'application).

## 🧩 Rôle dans HYDRA-UMC

**HYDRA-UMC-EDITOR-URDF** est l'outil de bureau qui transforme le portage d'un nouveau robot vers le catalogue de modèles de HYDRA-UMC-STUDIO, d'une enquête manuelle, en un flux reproductible. Il charge un URDF depuis un dépôt GitHub ou un dossier local, dit si le robot tient dans les 3 à 6 degrés de liberté que STUDIO accepte, le montre dans une vue 3D en direct où l'on peut recolorer les maillons, les mettre à l'échelle et leur donner de nouvelles limites d'articulation, et exporte l'URDF ou l'envoie à un HYDRA-UMC-SERVER.

> **Plateforme :** là où ce README dit CM5, il s'agit du banc pilote qui fonctionne aujourd'hui ; la plateforme visée par HYDRA-UMC est un NVIDIA Jetson Orin NX 16 Go, une conception ni construite ni testée.

## 🏛️ Architecture

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-EDITOR-URDF architecture" width="100%">
</p>

## 🖼️ Captures d'écran

Capturées sur un banc d'essai avec des données d'exemple fictives et sans installation réelle derrière.

<p align="center">
  <img src="images/screenshots/editor.png" alt="L'éditeur de robots" width="100%">
</p>

<p align="center"><em>Un bras d'exemple chargé depuis un fichier URDF : arbre des segments, vue 3D, curseurs des articulations et propriétés du segment sélectionné.</em></p>

<p align="center">
  <img src="images/screenshots/dof.png" alt="Contrôle des degrés de liberté" width="100%">
</p>

<p align="center"><em>Le contrôle des degrés de liberté avant d'envoyer le modèle au serveur.</em></p>

## ✨ Fonctionnalités

### Chargement de la source - GitHub ou dossier local

Deux façons de pointer l'application vers les fichiers source d'un robot, toutes deux aboutissant au même chemin d'import :

- **Depuis une URL GitHub** - accepte une URL complète `https://github.com/owner/repo` (avec ou sans `/tree/<branch>`), une URL de style SSH `git@github.com:owner/repo.git`, ou le raccourci brut `owner/repo`. Ne lance délibérément **pas** de sous-processus `git clone`, ce qui rendrait une installation `git` une dépendance d'exécution obligatoire sous Windows comme sous Linux pour quelque chose qu'un simple téléchargement HTTPS accomplit déjà : GitHub sert une archive zip de n'importe quelle branche/tag/commit depuis `codeload.github.com` sans authentification nécessaire pour un dépôt public, donc ceci utilise uniquement les modules `urllib.request` + `zipfile` de la bibliothèque standard et rien d'autre. Seuls les dépôts publics sont pris en charge - il n'y a aucune gestion de token/identifiants, et l'archive zip d'un dépôt privé renvoie un 404 comme celle d'un dépôt inexistant.
- **Depuis un dossier local** - pour un dépôt déjà téléchargé à la main, ou une copie de travail que l'opérateur est en train de modifier en dehors de cette application.
- **Depuis la Galerie** - un menu déroulant "Gallery" au-dessus du champ URL GitHub (`hydra_editor_urdf/gallery.py`) liste un petit ensemble de départ de dépôts de description de robots réels, vérifiés à la main (`universal_robot` de ROS-Industrial, `open_manipulator` de ROBOTIS). Choisir une entrée ne fait que remplir l'URL et afficher sa description - elle ne lance jamais de téléchargement seule, l'opérateur doit toujours cliquer sur Fetch, comme s'il avait saisi l'URL à la main.

Dans les deux cas, l'application trouve ensuite récursivement chaque fichier `*.urdf`/`*.xacro` sous le dossier choisi, les liste tous (un dépôt de description de robot réel en fournit souvent plus d'un - un bras nu plus une variante « avec pince » est un appariement courant), et sélectionne automatiquement le plus volumineux par taille de fichier comme choix par défaut raisonnable pour « le principal » - passer à un autre candidat ensuite se fait en un double-clic dans le panneau Source, sans nouveau téléchargement.

**La résolution des références de maillage** est le véritable travail peu glamour que chaque session passée de portage manuel de robot dans cet écosystème a fait à la main : un `<mesh filename="package://some_pkg/meshes/link1.stl"/>` d'un URDF n'est essentiellement jamais un chemin directement ouvrable une fois que le fichier se trouve dans un simple dossier téléchargé plutôt que dans un espace de travail ROS actif, où `package://` se résout via l'index de paquets ROS. Le résolveur essaie, dans l'ordre : (1) la référence comme chemin relatif au propre dossier du URDF, (2) la même référence avec un segment de nom de paquet de style `package://` initial retiré, (3) comme chemin absolu si elle en est déjà un, et (4) par simple nom de fichier de base n'importe où sous le dossier source - ce qui est ce qui prend en charge en réalité une véritable URI `package://`, puisque le schéma et le nom du paquet n'ont aucun sens en dehors d'un espace de travail ROS actif, mais le nom du fichier de maillage lui-même reste trouvable.

### Validation de faisabilité en DDL

La version automatisée du même jugement que les sessions passées propres de cet écosystème ont porté à la main pour chaque robot ajouté au catalogue de STUDIO : **la propre cinématique de STUDIO prend en charge aujourd'hui les chaînes sérielles à 3, 4, 5 et 6 DDL** (son `RobotState.joints` est une correspondance fixe `j1..j6`) - une poignée de bras candidats réels, avec licence claire, recherchés par le passé, se sont révélés avoir 7, 8 ou 9 DDL et ont été écartés exactement pour cette raison, pas hypothétiquement. À chaque import (et après chaque édition en direct susceptible de changer ce nombre - retyper un joint, par exemple), l'application parcourt le véritable graphe de joints parent/enfant et rapporte :

- **Nombre de DDL** - seuls les joints `revolute`/`continuous`/`prismatic` comptent comme un véritable degré de liberté contrôlable ; `fixed` n'en apporte aucun.
- **Types de joint non pris en charge** - un seul joint `floating` ou `planar` n'importe où dans la chaîne rend l'ensemble du robot infaisable, quel que soit le nombre de DDL, puisque le modèle de joint de STUDIO n'a de représentation pour aucun des deux.
- **Intégrité de l'arborescence** - exactement un lien racine est requis (une véritable arborescence, pas une forêt ni un cycle) ; tout lien non atteignable depuis cette racine par une chaîne de joints est signalé comme déconnecté, et tout lien référencé par aucun joint du tout comme orphelin.
- **`<limit>` manquant** - requis par la spécification URDF pour tout ce qui n'est pas un joint `continuous` ; signalé par joint si absent.

Le verdict et chaque raison qui le sous-tend s'affichent en direct dans le panneau DOF, et le panneau Upload refuse de pousser un robot infaisable vers un serveur.

### Édition en direct avec un véritable aperçu 3D

Le panneau Properties modifie le lien actuellement sélectionné dans l'arbre de liens du panneau Viewport, et chaque édition modifie le modèle chargé sur place et le revalide/re-rend via un unique signal (`EditorController.notify_tree_changed`) - aucun panneau n'a besoin de savoir comment la vue 3D ou le rapport DOF réagit à sa propre édition :

- **Recoloration** - le matériau visuel d'un lien, choisi via une boîte de dialogue de couleur standard. Un matériau partagé par nom entre plusieurs liens (une déclaration `<material name="...">` de premier niveau d'un véritable URDF, référencée par plus d'un `<visual>`) recolore ensemble tous les liens qui le partagent, conformément à ce que cette syntaxe de matériau partagé signifie réellement dans la spécification.
- **Redimensionnement** - un facteur d'échelle par axe (X/Y/Z) sur la propre transformation `<mesh scale="...">` de la géométrie d'un maillage, pas une réécriture destructrice des données de triangles du maillage lui-même - la même édition réappliquée plus tard repart à chaque fois du maillage original, non modifié.
- **Retyper et re-limiter un joint** - changer le type d'un joint (l'un quelconque des 6 que définit la spécification URDF) et sa limite inférieure/supérieure, avec le verdict du panneau DOF se mettant à jour immédiatement, puisqu'un retypage peut changer le nombre de DDL ou introduire un type non pris en charge.
- **Masse et inertie** - "Auto-calculate" remplit masse/Ixx/Iyy/Izz à partir de la géométrie du lien sélectionné avec les formules fermées à densité uniforme de `inertia_calc.py` (exactes pour Boîte/Cylindre/Sphère, une approximation par boîte englobante pour un Maillage); une masse saisie à la main l'emporte toujours sur l'estimation par densité, et sans masse saisie l'application suppose une densité générique d'aluminium (2700 kg/m³) et le signale dans une note. "Apply" applique les champs à `Link.inertial` - le même schéma en deux temps calculer-puis-appliquer que Scale/Joint ci-dessus.

Le **panneau Viewport** héberge la vraie vue 3D OpenGL ainsi qu'un curseur de mouvement (« jog ») par joint mobile, de sorte que l'opérateur puisse prévisualiser le URDF se déplaçant à travers sa propre plage réelle avant même de toucher à STUDIO. La cinématique directe (`render/kinematics.py`) est générique quel que soit l'arbre qui vient d'être importé - contrairement au propre module de cinématique de HYDRA-UMC SUITE, qui pilote un registre fixe de quelques dizaines de modèles de robots connus, vérifiés à la main, cette application doit poser un URDF arbitraire, jamais vu auparavant, elle compose donc le véritable `<origin>`/`<axis>` de chaque joint (formule de rotation de Rodrigues pour un axe revolute arbitraire, pas seulement le raccourci de direction cardinale sur lequel un registre fixe pourrait s'appuyer) en parcourant le véritable graphe parent/enfant.

**Z vers le haut, pas Y vers le haut** - la seule divergence délibérée par rapport à la propre convention de vue 3D de HYDRA-UMC SUITE : URDF est lui-même un format Z-up (la gravité est `-Z`, chaque `<origin>`/`<axis>` d'un fichier source est rédigé en partant de cette hypothèse), et le rôle de cette application est de montrer et d'éditer un URDF fidèlement dans sa propre convention, pas de le réorienter selon ce qu'une visionneuse en aval (la scène Three.js de STUDIO, la propre scène OpenGL de SUITE) préfère par ailleurs.

### Chargement des maillages

`.stl` (via `numpy-stl`) et `.obj` (un petit chargeur Wavefront écrit à la main - uniquement `v`/`vn`/`f`, les faces n-gones triangulées en éventail) sont tous deux de première classe. **COLLADA (`.dae`) n'est pas pris en charge** - c'est un format de scène-graphe XML bien plus vaste (animation squelettique, systèmes de coordonnées multiples, matériaux/textures intégrés) qui nécessiterait un véritable analyseur pour être géré honnêtement, plutôt qu'une estimation au mieux des balises qu'un `.dae` « simple » utilise par hasard ; un lien qui en référence un obtient une erreur claire et nommée plutôt que de manquer silencieusement dans la vue 3D ou de faire planter tout l'import. Chaque maillage chargé reçoit aussi la même garde défensive millimètre-contre-mètre que le propre `useRealScaleSTL()` de HYDRA-UMC STUDIO et le propre chargeur de maillage de HYDRA-UMC SUITE appliquent : un lien de plus de 5 mètres réels sur n'importe quel axe est bien plus probablement un export à l'échelle millimétrique sans métadonnées d'unité qu'une véritable pièce géante de robot, et est redimensionné automatiquement par 0,001.

---

Les chemins de maillage sont confinés : un `<mesh filename>` n'est résolu que vers un fichier `.stl`, `.obj` ou `.dae` situé dans le dossier ouvert, le dossier de l'URDF ou un dossier ajouté via « Locate Missing Meshes » ; les segments `..`, les chemins absolus et les URI `file://` menant ailleurs sont ignorés, et seuls ces fichiers sont envoyés. Les maillages vides, tronqués ou mal formés sont signalés comme non chargés au lieu d'arrêter la vue. La garde millimètres-vers-mètres redimensionne tout maillage supérieur à 5 unités avant d'appliquer le `scale` de l'URDF ; un maillage déjà mis à l'échelle par l'URDF peut donc être réduit deux fois. Les balises que l'éditeur ne modélise pas (`<dynamics>`, `<safety_controller>`, `<mimic>`, `<transmission>`, `<gazebo>`, textures de matériau) ne sont pas conservées lors de la réexportation d'un URDF.

### Analyse et export de URDF

XML pur via le propre `xml.etree.ElementTree` de la bibliothèque standard - aucune dépendance `lxml` n'est nécessaire pour un format aussi simple. Le modèle en mémoire (`hydra_editor_urdf/models.py`) est un arbre de dataclasses interne, délibérément simple et mutable, plutôt qu'une enveloppe autour d'une bibliothèque Python URDF existante telle que `urdfpy` ou `yourdfpy` : cette application a besoin d'*éditer* l'arbre de façon interactive et de re-rendre chaque changement en direct, ce pour quoi une bibliothèque d'analyse plutôt orientée lecture n'est pas conçue, et posséder le modèle en propre le garde petit, inspectable, et libre du cycle de publication propre d'une dépendance tierce. Les noms de champs et les valeurs par défaut suivent de près le véritable [schéma XML de URDF](http://wiki.ros.org/urdf/XML), de sorte que la paire analyseur/écrivain reste une correspondance XML↔objet fine et évidente.

**xacro n'est pas expansé.** [xacro](http://wiki.ros.org/xacro) est un préprocesseur de macros Python/XML doté de son propre paquet ROS et de sa propre chaîne de dépendances, et un véritable fichier xacro n'est fiablement résolvable qu'à l'intérieur du même environnement de paquet ROS contre lequel il a été rédigé (arguments de macro, inclusions de style `$(find pkg)`, etc.) - quelque chose que cette application n'a aucun moyen de reproduire honnêtement. Un fichier qui utilise des balises `<xacro:...>` ou déclare l'espace de noms xacro obtient une erreur claire expliquant la limitation et pointant vers l'outil en ligne de commande ROS `xacro` pour le prétraiter d'abord, plutôt qu'une analyse silencieusement erronée. La seule exception est facultative : avec `xacro_expand` à true dans `hydra_editor_urdf_config.json` et l'outil `xacro` installé sur la machine, un fichier xacro est expansé par cet outil (rien n'est fourni avec l'application).

**Vérifications et exports facultatifs, tous désactivés par défaut** (interrupteurs dans `hydra_editor_urdf_config.json`) : `self_collision_check` liste, en avertissements, les paires de liens dont les boîtes se chevauchent dans la pose initiale ou en déplaçant une articulation à la fois (`self_collision_steps`, `self_collision_tolerance_m` ; les boîtes contiennent les formes réelles, un frôlement peut donc être signalé mais un chevauchement n'échappe pas) ; `license_check` avertit des maillages sans fichier LICENSE, COPYING, NOTICE ou ATTRIBUTION dans leurs dossiers et des licences à conditions, et un texte ATTRIBUTION peut être produit à partir de ce qui est trouvé ; la fenêtre d'export a une case Y vers le haut qui écrit le modèle pour une scène Three.js (un lien racine tourne le monde d'un quart de tour, `y_up_scale` met les longueurs à l'échelle). Aucun ne change la faisabilité ni ce qui est écrit tant qu'il n'est pas activé.

**Vérification physique du modèle, désactivée par défaut** (`physical_check` dans `hydra_editor_urdf_config.json` ; détails dans `docs/PHYSICAL_CHECK.md`) : l'écran des DDL liste, comme avertissements, ce qu'un corps réel ne pourrait pas être - plus d'une racine, un cycle, un lien inutilisé ou inatteignable, une masse qui n'est pas supérieure à 0, un tenseur d'inertie qui n'est pas défini positif ou dont les moments principaux violent l'inégalité triangulaire (Ixx + Iyy >= Izz et les permutations), lower au-dessus de upper, effort ou velocity non supérieurs à 0, un axe nul ou non unitaire, une articulation continue avec des limites, un maillage absent ou mal mis à l'échelle, et des longueurs, angles ou masses qui ressemblent à des millimètres, degrés ou grammes. Chaque avertissement donne la règle, l'élément, la valeur, la limite et une correction suggérée qui n'est jamais appliquée. La même vérification s'exécute sans fenêtre avec `python main.py --cli physical-check FICHIER.urdf [--json]` (sortie 0 propre, 1 avertissements, 2 erreur). Testée avec des modèles générés et des cas simulés, pas sur un catalogue de robots réels.

**Un panneau à part pour ces avertissements, seulement avec l'interrupteur activé :** un panneau « Validation physique » (un dock en onglet avec l'écran DOF dans la fenêtre classique, un onglet dans le deck `--qtquick`) liste chaque avertissement avec sa gravité (erreur, avertissement ou indice, décidée par la règle), sa règle, son élément, sa valeur, sa limite et la correction suggérée ; on peut filtrer par gravité, par règle et par un texte du nom de l'élément, trier par gravité, règle ou élément ; il affiche un compteur, a un bouton « Revérifier » et copie ou exporte en JSON les lignes affichées. Il est en lecture seule et n'a volontairement pas de bouton « appliquer la suggestion » (une suggestion est une phrase avec un nombre et demande un jugement que la vérification ne peut pas faire). Avec l'interrupteur désactivé, le panneau n'existe pas et l'interface est celle qu'elle était sans lui.

L'export (`urdf/writer.py`) re-sérialise l'arbre en mémoire actuel entièrement depuis zéro plutôt que de rapiécer le texte XML source original, de sorte que chaque édition en direct - quel que soit le panneau qui l'a effectuée - se reflète exactement une fois, via un seul chemin de code, à la fois dans l'action de menu « Export URDF » et dans le payload envoyé à un serveur STUDIO.

Les éléments pour lesquels le modèle n'a pas de champ (`<transmission>`, `<gazebo>`, le `<dynamics>`, le `<safety_controller>` et le `<calibration>` d'une articulation, et le multiplicateur et le décalage d'un `<mimic>`) sont conservés sous forme de texte à la lecture d'un fichier. Le bouton **Exporter** ouvre une fenêtre qui dit combien d'éléments de ce genre le fichier contient et qui a un interrupteur, désactivé par défaut et de nouveau désactivé à chaque robot chargé, pour les réécrire comme le fichier source les avait ; ceux qui nomment une articulation ou un lien supprimé ne sont jamais réécrits.

### Espace de travail ancrable

De véritables panneaux `QDockWidget` - faites-les glisser pour les détacher, faites-les glisser en retour pour les ré-ancrer, fusionnez-les en onglets, divisez l'espace de travail - le même mécanisme et le même raisonnement que la propre fenêtre principale de HYDRA-UMC SUITE applique déjà : le propre système d'ancrage de Qt fait déjà exactement ce qu'un espace de travail de style Photoshop/Fusion 360 exige, et un système écrit à la main ne ferait que le réinventer avec plus de bugs. Cinq panneaux, disposés selon une mise en page par défaut sensée, entièrement réarrangeable ensuite :

- **Source** - saisie d'URL GitHub / de dossier local, liste des `.urdf` trouvés.
- **DOF** - le verdict de faisabilité et chaque raison qui le sous-tend.
- **Viewport** - la vue 3D en direct, l'arbre de liens, et les curseurs de mouvement (« jog »).
- **Properties** - recoloration / redimensionnement / retypage-et-relimitation pour le lien sélectionné.
- **Upload** - connexion à un serveur STUDIO, envoi (push), ou récupération (pull).

### Aller-retour avec le serveur

Communique avec le propre contrat de soumission de modèles de HYDRA-UMC-SERVER (`POST /api/models/submit`, `GET /api/models`, `GET /api/models/:category/:slug/download` dans le propre `server.ts` de ce projet, protégé derrière son propre commutateur **Config > Models > « Accept model submissions »**) en utilisant le propre `urllib.request` de la bibliothèque standard - un appel HTTP de plus ne justifiait pas d'intégrer `httpx`/`requests` pour un projet qui n'a besoin que de 4 points de terminaison, pas d'une connexion persistante en direct. Chaque appel s'exécute sur un `QThread` en arrière-plan, de sorte qu'un serveur lent ou inaccessible ne fige jamais l'interface. Ce contrat vivait autrefois à l'intérieur du propre processus de HYDRA-UMC-STUDIO, avant que ce projet ne se scinde en un frontend pur (STUDIO) plus un backend headless séparé (HYDRA-UMC-SERVER, voir **Projets liés** ci-dessous) - cette application ne fige aucun des deux noms dans le code, l'opérateur se contente de pointer les champs hôte/port du panneau **Upload** vers l'endroit où tourne réellement le backend.

- **Login** - `POST /api/login` ; seul un jeton de rôle `admin` peut réellement atteindre `POST /api/models/submit` côté serveur, donc cette application n'est réellement utilisable que contre un compte admin, comme toute autre fonctionnalité de STUDIO réservée aux admins.
- **Push** - sérialise le robot actuel en retour vers du XML URDF et encode en base64 chaque fichier de maillage que ses visuels référencent (résolu via le même résolveur de maillage construit au moment de l'import) directement dans le corps de la requête, étiqueté avec la catégorie choisie par l'opérateur (reflétant les propres catégories de Config > UI > Module Visibility de STUDIO : Robot 3-6DOF, CNC, Pick & Place, Laser, Vacuum Table, XY Table, Heated Bed, ATC Tools - un URDF n'a aucun champ propre indiquant laquelle de ces catégories il représente). Une collision de nom revient sous la forme de la propre réponse 409 du serveur ; l'opérateur décide de resoumettre avec **Overwrite** coché ou de renommer, cette application ne devine jamais.
- **Pull** - télécharge en retour le URDF + les maillages d'un modèle déjà soumis vers un dossier de travail local et le charge directement dans l'éditeur - la moitié « extraire, éditer, renvoyer » de l'aller-retour propre du but de cette application, permettant de retoucher une entrée de catalogue existante sans repartir de son dépôt source original.

### Interface multilingue

Traduction complète de l'interface en **anglais, espagnol, italien, français, allemand, chinois simplifié, japonais et portugais** (`language/*.lng`), en utilisant exactement le même mécanisme de fichier `CLÉ=Valeur` simple que tout autre outil Python de cet écosystème (URTC Flasher, URTC Tester, HYDRA-UMC SUITE) - pas réinventé ici, puisque le mécanisme lui-même ne porte aucune logique propre au projet. Un changement de langue prend effet après un redémarrage de l'application plutôt que de retraduire chaque widget déjà construit en direct, conformément à cette même convention. `language/` se trouve **à côté** de l'exécutable plutôt que d'être intégré à l'intérieur via le `--add-data` de PyInstaller, de sorte qu'un traducteur puisse modifier ou ajouter un fichier `.lng` sans reconstruction.

### Thème

La barre d'outils supérieure de l'espace de travail ancrable est un vrai
pupitre de commandes `QToolBar`/`QLabel`/`QToolButton`, pas une UI Qt
Quick/QML séparée - une version antérieure intégrée via QQuickWidget (même
moteur visuel que HYDRA-UMC-UPDATER et HYDRA-UMC-SUITE) s'affichait comme une
barre noire uniforme sans aucune erreur console une fois placée dans le vrai
`QDockWidget` de ce `QMainWindow`, elle a donc été remplacée par des widgets
classiques ; voir `CHANGELOG.md` pour l'histoire complète. Ses boutons
Source, DOF, Viewport, Properties et Upload ne font qu'afficher les docks
existants ; Export et About réutilisent les actions existantes, et Export
reste désactivé tant qu'aucun modèle n'est chargé. Après le chargement d'un
URDF (et après chaque modification de propriété en direct), sa puce de
statut affiche le nom du modèle chargé, le nombre de DOF et le verdict de
faisabilité actuel. Il ne remplace ni le viewport OpenGL, ni l'éditeur, le
parseur ou l'envoi au serveur.

Réutilise verbatim le propre `assets/qss/industrial_dark.qss` de HYDRA-UMC SUITE (même chemin relatif, même fichier) plutôt que de concevoir un nouveau thème visuel pour un outil de bureau frère du même écosystème.

### Pupitre de commandes visuel (`--qtquick`)

Cette tentative d'intégration est distincte du vrai pupitre de commandes Qt Quick que cette app possède maintenant :

~~~
python main.py --qtquick
~~~

Une `ApplicationWindow` QML totalement autonome (`qt_editor_urdf.py` + `assets/qml/EditorDeck.qml`), jamais intégrée dans le `QMainWindow` classique - le même schéma déjà éprouvé qu'utilisent HYDRA-UMC-OS-REBUILDER, HYDRA-UMC-UPDATER, URTC-TESTER, URTC-FLASHER et HYDRA-UMC-SUITE, lancée à côté du point d'entrée classique sans le remplacer. Elle reproduit fidèlement la vraie disposition de l'espace de travail ancrable classique (Source et DOF en onglets à gauche, Viewport et Properties côte à côte, Upload sur toute la largeur en bas) et toutes les fonctions réelles de ses 5 panneaux - chargement depuis GitHub/galerie/dossier local, validation DOF en direct, un aperçu 3D avec orbit/pan/zoom avec un arbre de liaisons cliquable et des curseurs de jog par articulation, édition de couleur/échelle/limites d'articulation/masse et inertie, et le véritable aller-retour connexion/envoi/récupération avec le serveur STUDIO - via le même `EditorController`, sans une seconde implémentation de tout cela. L'aperçu 3D réutilise le vrai code de rendu du viewport classique (`UrdfGLRenderer` de `render/viewport.py`) via un `OffscreenUrdfRenderer` dédié, la même vraie approche `QOpenGLContext`/`QOffscreenSurface`/framebuffer déjà utilisée par le panneau Viewport Qt Quick de HYDRA-UMC-SUITE, transmise à QML via un `QQuickImageProvider`.
* ✅ **Jeu commun de URDF de référence (tests) :** `tests/golden/` contient six petits robots et, pour chacun, l'endroit où chaque repère d'articulation doit se trouver, calculé par une référence en mathématiques simples (`tools/make_golden_urdf.py`, sans numpy ni code de l'éditeur). Les mêmes fichiers sont conservés octet pour octet dans HYDRA-UMC-EDITOR-STL et HYDRA-UMC-PHYSICS-REPLICA et y sont vérifiés aussi, de sorte que les trois lisent `origin`, `rpy`, `axis` et les types d'articulation de la même façon ; `tools/golden_sync.py --check` liste les copies qui diffèrent. *(implémenté, testé dans les trois dépôts)*
* ✅ **Contrôle des licences avant l'envoi, et `--open` (désactivé par défaut) :** avec `push_license_gate` à `warn` ou `block` dans `hydra_editor_urdf_config.json`, un envoi au serveur regarde les fichiers de licence à côté de chaque maillage. `block` refuse l'envoi tant qu'un maillage n'a pas de fichier LICENSE, COPYING, NOTICE ou ATTRIBUTION (`push_license_require_file`, vrai par défaut) ou porte une licence de `push_license_blocked` (`CC-BY-NC` par défaut) ; avec `warn` ou `block`, l'attribution des maillages voyage en commentaire au début du URDF que le serveur conserve. `main.py --open FICHIER.urdf` ouvre un modèle au démarrage de la fenêtre (l'éditeur STL l'utilise). *(implémenté, testé ; la licence est devinée à partir de phrases connues et n'est pas un avis juridique)*

## 🔒 Sécurité et protection

| Menace | Défense | Où |
|---|---|---|
| Un chemin de maillage qui sort du dossier | Un `<mesh filename>` n'est résolu que vers un fichier `.stl`, `.obj` ou `.dae` situé dans le dossier ouvert, celui de l'URDF ou un dossier ajouté avec « Localiser les maillages manquants » ; `..`, les chemins absolus et les URI `file://` qui mènent ailleurs sont ignorés, et seuls ces fichiers sont jamais envoyés | `source/scan.py`, `render/mesh.py` |
| Un maillage ou un fichier URDF cassé, vide ou hostile | Les maillages vides, tronqués ou mal formés sont signalés comme non chargés au lieu d'arrêter la visionneuse ; les fichiers qui ne sont pas en UTF-8 ou sont binaires, le texte mal formé et un cycle dans l'arbre des maillons sont refusés avec un message ; un maillage de plus de 5 unités est remis à l'échelle une fois comme des millimètres | `render/mesh.py`, `urdf/parser.py`, `tests/test_edge_cases.py` |
| Un téléchargement GitHub qui se bloque ou qui n'est pas GitHub | Seules les adresses que reconnaît le motif d'URL GitHub sont récupérées, sous forme de zipball avec un délai de 20 s par requête et sans appel à `git` ; la limite propre de GitHub de 60 requêtes par heure et par adresse s'applique | `source/github_fetcher.py` |
| Un robot que STUDIO ne peut pas exécuter, ou un modèle enregistré avec des valeurs impossibles | Le contrôle de faisabilité accepte 3 à 6 degrés de liberté et refuse les articulations flottantes et planes, les orphelins et les arbres déconnectés ou à plusieurs parents ; une vérification s'exécute avant l'enregistrement (limites d'articulation, masses) et l'export conserve une sauvegarde | `urdf/dof.py`, `urdf/save_check.py` |
| Envoyer un modèle à un serveur qui n'en veut pas | C'est le serveur qui décide : « Accepter les soumissions de modèles » doit être activé (Config > Modèles) et le compte doit être administrateur ; chaque appel a un délai de 15 s et tourne dans un fil d'arrière-plan ; un nom qui existe déjà est refusé tant que Écraser n'est pas coché | `server/client.py` |

**Ce qu'il ne fait jamais :** se connecter à un robot, en déplacer un, ni donner à qui consomme un URDF exporté la moindre garantie à son sujet. Qui utilise le fichier doit le vérifier de son côté.

## 🔌 Interfaces

| Topic ou route | Ce qu'il porte |
|---|---|
| URDF file or folder / GitHub address | ce qui s'ouvre : un dossier sur disque, ou un dépôt GitHub public téléchargé en zip ; les fichiers `.xacro` sont refusés avec une explication et les maillages `.dae` sont nommés comme non pris en charge |
| URDF export | tout l'arbre est réécrit depuis le modèle par `urdf/writer.py`, si bien que chaque modification figure exactement une fois dans le fichier ; le fichier écrasé est d'abord sauvegardé |
| `POST /api/login` | se connecte ; seul un jeton `admin` atteint la route de soumission, et le client s'adapte à un serveur qui demande une connexion même pour lister les modèles |
| `POST /api/models/submit`, `GET /api/models`, `GET /api/models/:category/:slug/download` | envoie l'URDF avec ses maillages inclus, liste le catalogue et ramène un modèle soumis dans un dossier de travail local |

## ⚙️ Configuration

Il y a un petit fichier de configuration et les dépendances figées ; rien d'autre n'est lu dans l'environnement.

| Variable | Par défaut | Ce qu'elle définit |
|---|---|---|
| `hydra_editor_urdf_config.json` | `{"language": ...}` | la langue de la fenêtre, l'un des huit fichiers `.lng` de `language/` ; le fichier se trouve à côté du programme |
| `requirements.txt` | figé | numpy 2.5.2, numpy-stl 4.0.0, PyOpenGL 3.1.10 et PySide6 6.11.1 |
| `MIN_SUPPORTED_DOF`, `MAX_SUPPORTED_DOF` | 3, 6 | les degrés de liberté que STUDIO peut exécuter, dans `urdf/dof.py` ; changez-les là si STUDIO change |

## 🚀 Démarrage rapide

Nécessite Python 3.12 ou plus récent et un pilote graphique avec OpenGL 3.3. Les paquets sont fixés dans `requirements.txt` et aucun `git` n'est nécessaire : les sources GitHub sont téléchargées en zip.

```bash
pip install -r requirements.txt  # installs PySide6, PyOpenGL, numpy and numpy-stl at the pinned versions
python main.py                   # starts the editor (run.bat or run.sh do the same inside a .venv when there is one)
python main.py --qtquick         # the separate Qt Quick command deck
python -m pytest tests -q        # runs the tests (pip install -r requirements-dev.txt first)
```

### Prérequis
- [Python](https://www.python.org/) 3.12 ou supérieur
- pip

### Installation

```bash
pip install -r requirements.txt
```

Ceci récupère le jeu de dépendances figé : **PySide6** (interface Qt6), **PyOpenGL** (rendu de la vue 3D), **numpy** / **numpy-stl** (calcul de maillage et chargement STL). Aucune installation de `git` n'est requise - le chemin de chargement de source GitHub télécharge une simple archive zip par HTTPS.

### Mode développement

```bash
python main.py
```

Ou utilisez le script pratique - `run.bat` (Windows) / `run.sh` (Linux/Mac), qui active `.venv` s'il existe à côté et transmet les arguments à `main.py`; aucun des deux ne ferme sa fenêtre de terminal tout seul en double-clic.

Démarre maximisé (pas un plein écran véritablement natif au niveau du système d'exploitation, de sorte que la barre de titre native et les contrôles de la fenêtre restent visibles) - appuyez sur **F11** pour basculer vers un véritable plein écran sans bordure et inversement.

## 🧪 Tests

743 tests automatiques s'exécutent avec `python -m pytest tests -q`. Ils n'ont besoin ni de matériel ni de rien en dehors de cette machine.

La CI exécute `HYDRA_UMC_CI=1 python tools/ci_validate.py`, qui vérifie le manifeste, les documents, les huit README et les images.

### Tests Automatisés

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

Note : la logique pure de cette application (analyse/export URDF, validation de faisabilité DOF, cinématique directe, estimation d'inertie, résolution des références de maillage, récupération GitHub, i18n) n'avait aucune couverture de tests automatisés. Corrigé : 743 vrais tests répartis sur 38 modules de test, dont tous sauf quelques-uns évitent PySide6/PyOpenGL (ces quelques-uns ouvrent sans écran l'écran DOF et le panneau de validation physique et sont ignorés là où Qt ne peut pas démarrer) - `requirements-dev.txt` installe uniquement ce dont `tests/` a réellement besoin (`numpy` + `pytest`), donc la suite s'exécute sans écran ni plugin de plateforme Qt. Plusieurs tests sont des régressions explicites pour des bugs déjà trouvés et corrigés auparavant et documentés directement dans le code source (la protection contre la boucle infinie sur un vrai cycle de `render/kinematics.py`, le conditionnement `had_scheme` de `source/scan.py`, la vérification de masse négative de `urdf/dof.py`) - une future modification ne peut plus réintroduire silencieusement l'un d'eux sans faire échouer un test. La CI (`.github/workflows/ci.yml`) exécute la même commande à chaque push.

## 🏗️ Compilation et publication

### Build de production

Compile un exécutable autonome (aucune installation de Python n'est nécessaire pour l'exécuter) via PyInstaller :

- **Windows :** exécutez `build_exe.bat` → produit `dist\HYDRA-UMC_EDITOR-URDF.exe`
- **Linux :** exécutez `./build_exe.sh` (`chmod +x build_exe.sh` une fois au préalable) → produit `dist/HYDRA-UMC_EDITOR-URDF`

Les deux scripts créent/activent leur propre `.venv`, installent `requirements.txt` plus `pyinstaller`, nettoient tout `build`/`dist` précédent, **font monter le numéro de version**, compilent, et enfin copient `README.md`, `LICENSE`, et l'intégralité du dossier `language/` à côté du binaire résultant (`language/` n'est délibérément **pas** intégré à l'intérieur de l'exécutable via `--add-data`, de sorte qu'un fichier `.lng` puisse être modifié ou ajouté ensuite sans reconstruction).

**Numérotation de version :** la version de l'application (`hydra_editor_urdf/__version__`, affichée dans la boîte de dialogue Aide → À propos) suit le schéma `MAJOR.MINOR.PATCH`. Compiler avec `build_exe.bat`/`build_exe.sh` ne la change jamais ; `python tools/hydra_project_tool.py bump` exécute `bump_version.py`, qui applique une incrémentation de type compteur kilométrique : `PATCH` augmente de 1 ; une fois que `PATCH` dépasserait 9, il revient à 0 et c'est `MINOR` qui augmente de 1 à la place (p. ex. `0.0.9` → `0.1.0`). `MAJOR` n'est jamais touché automatiquement - cela reste une décision délibérée et manuelle. Voir `CHANGELOG.md` pour l'historique des versions.

Si vous préférez exécuter les étapes équivalentes à la main plutôt que via le script - utile pour adapter le build sur une plateforme que les scripts ne couvrent pas, ou pour déboguer un indicateur PyInstaller - le processus manuel est :

```bash
# 1. Creer et activer un environnement virtuel
python -m venv .venv
# Windows: .venv\Scripts\activate.bat   |   Linux/Mac: source .venv/bin/activate

# 2. Installer les dependances + PyInstaller
pip install -r requirements.txt
pip install pyinstaller

# 3. Localiser le propre dossier d'installation de PySide6 (ses plugins Qt y vivent)
python -c "import PySide6, os; print(os.path.dirname(PySide6.__file__))"
# -> $PYSIDE_DIR ci-dessous

# 4. Compiler - seuls 4 sous-dossiers de plugins Qt sont explicitement etages
#    (platforms/styles/imageformats/iconengines), PAS --collect-all PySide6, ce qui
#    entrainerait sinon Qt6WebEngineCore.dll et d'autres composants de plusieurs
#    centaines de Mo que cette application n'utilise jamais. Le propre analyseur
#    de dependances de PyInstaller trouve les vraies DLL Qt6Core/Gui/Widgets/OpenGL
#    en suivant le veritable graphe d'import de main.py - seuls les dossiers de
#    plugins doivent etre ajoutes a la main.
#
#    Windows (les plugins vivent directement sous PySide6/plugins/):
pyinstaller --onefile --windowed --noconfirm --name "HYDRA-UMC_EDITOR-URDF" \
    --add-data "assets;assets" \
    --add-data "%PYSIDE_DIR%\plugins\platforms;PySide6\plugins\platforms" \
    --add-data "%PYSIDE_DIR%\plugins\styles;PySide6\plugins\styles" \
    --add-data "%PYSIDE_DIR%\plugins\imageformats;PySide6\plugins\imageformats" \
    --add-data "%PYSIDE_DIR%\plugins\iconengines;PySide6\plugins\iconengines" \
    --hidden-import PySide6.QtOpenGL --hidden-import PySide6.QtOpenGLWidgets \
    --hidden-import OpenGL.platform.win32 \
    main.py

#    Linux (les plugins vivent sous PySide6/Qt/plugins/ a la place - une disposition
#    differente de Windows, confirmee en lisant le propre hook d'execution de
#    PyInstaller pyi_rth_pyside6.py):
pyinstaller --onefile --noconfirm --name "HYDRA-UMC_EDITOR-URDF" \
    --add-data "assets:assets" \
    --add-data "$PYSIDE_DIR/Qt/plugins/platforms:PySide6/Qt/plugins/platforms" \
    --add-data "$PYSIDE_DIR/Qt/plugins/styles:PySide6/Qt/plugins/styles" \
    --add-data "$PYSIDE_DIR/Qt/plugins/imageformats:PySide6/Qt/plugins/imageformats" \
    --add-data "$PYSIDE_DIR/Qt/plugins/iconengines:PySide6/Qt/plugins/iconengines" \
    --hidden-import PySide6.QtOpenGL --hidden-import PySide6.QtOpenGLWidgets \
    main.py

# 5. Copier les fichiers qui doivent se trouver A COTE du binaire, pas a l'interieur
cp README.md LICENSE dist/
cp -r language dist/language
```

Sous Linux, l'exécution du binaire compilé nécessite la présence du propre runtime OpenGL du système (`libGL.so.1` - p. ex. `libgl1` sous Debian/Ubuntu, `mesa-libGL` sous Fedora, `libglvnd` sous Arch) plus `libxkbcommon-x11-0`/`xcb-util-cursor` pour le propre plugin de plateforme XCB de Qt ; `build_exe.sh` vérifie la présence de `libGL.so.1` en amont et affiche la bonne commande d'installation par distribution si elle manque, plutôt que d'échouer profondément à l'intérieur d'une exécution de PyInstaller.

## 🩺 Dépannage

| Vous voyez | Parce que | Faites |
|---|---|---|
| Une erreur qui nomme xacro, ou un maillon absent de la visionneuse | Le fichier utilise des macros `<xacro:...>`, qui ne sont pas développées, ou le maillon pointe vers un maillage `.dae`, qui n'est pas chargé | Développez d'abord le xacro avec l'outil ROS `xacro` et exportez les maillages en `.stl` ou `.obj` |
| Des maillons sans maillage après l'ouverture d'un dépôt | Les chemins des maillages ne se résolvent pas dans le dossier ouvert, ou les maillages sont vides ou mal formés | Utilisez « Localiser les maillages manquants » pour ajouter le dossier qui les contient |
| Le panneau DDL dit que le robot n'est pas faisable | Le robot a moins de 3 ou plus de 6 degrés de liberté, une articulation flottante ou plane, un maillon orphelin, ou un arbre déconnecté ou à plusieurs parents | Lisez les raisons listées sous le verdict et modifiez les types et limites d'articulation dans le panneau Propriétés |
| L'envoi est refusé : un 409, un 401 ou « les soumissions ne sont pas acceptées » | Le nom existe déjà (409), le compte n'est pas administrateur ou la session a disparu (401), ou le serveur a désactivé Accepter les soumissions de modèles | Cochez Écraser pour remplacer, connectez-vous en administrateur ou activez les soumissions dans Config > Modèles du serveur |

## 📂 Structure du dépôt

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-EDITOR-URDF" width="100%">
</p>

<details>
<summary>Version texte de l'arborescence</summary>

```text
HYDRA-UMC-EDITOR-URDF/
├── hydra_editor_urdf/
│   ├── __init__.py                  __version__ - source unique de verite, lue par la boite de dialogue A propos et reecrite par bump_version.py
│   ├── app.py                       EditorController - proprietaire unique de "ce qui est charge", signaux Qt que chaque panneau ecoute
│   ├── models.py                    Arbre d'objets URDF interne (Robot/Link/Joint/Visual/Geometry/Material/...)
│   ├── gallery.py                   Liste de depart de depots publics reels et verifies de descriptions de robots
│   ├── inertia_calc.py              Formules fermees de moment d'inertie pour les geometries primitives
│   ├── i18n.py                      Chargeur de language/*.lng, persistance de la configuration - porte depuis le propre i18n.py de HYDRA-UMC-SUITE
│   ├── urdf/                        analyseur, écrivain, DDL et vérification à l'enregistrement
│   ├── render/                      maillages, cinématique directe, vue OpenGL
│   ├── source/                      téléchargement GitHub et dossiers locaux
│   ├── server/                      le client de HYDRA-UMC-SERVER
│   └── ui/                          fenêtre, panneaux, dialogues et thème
├── assets/                          icône, thème sombre et le pupitre Qt Quick
├── images/                          Bannière et captures du README
├── language/                        english/spanish/italian/french/german/japanese/chinese/portuguese.lng - se trouve a cote de l'exe, pas integre
├── docs/                            documents du projet
├── tests/                           Vraie suite pytest (355 tests) - logique pure uniquement, aucun import de PySide6 ici
├── tools/                           outils du projet et vérifications de la CI
├── .github/                         workflow de CI et modèles de tickets
├── main.py                          Point d'entree - QApplication, theme, demarrage maximise, bascule plein ecran F11 ; --qtquick bascule vers le panneau ci-dessous
├── qt_editor_urdf.py                Interface Qt Quick - panneau de commandes `--qtquick` autonome, relie l'EditorController inchange a QML
├── run.bat / run.sh                 Script pratique - active .venv si present, lance main.py, ne se ferme pas seul
├── requirements.txt                 PySide6, PyOpenGL, numpy-stl, numpy (versions figees)
├── requirements-dev.txt             numpy + pytest seulement - ce dont tests/ a reellement besoin, sans PySide6
├── build_exe.bat / build_exe.sh     Scripts de build d'executable autonome Windows/Linux (PyInstaller) - fait d'abord monter le numero de version
├── build-test.bat / build-test.sh   Controle build/compilation sans gestion de version
├── HYDRA-UMC_EDITOR-URDF.spec       Spec PyInstaller utilisee par build_exe.bat/.sh
├── bump_version.py                  Incrément de version type compteur kilométrique (exécuté seulement par la commande `bump` explicite)
├── bump_manifest_version.py         Synchronise la version de hydra-umc.project.json avec la version native (--sync)
├── CHANGELOG.md                     Historique des versions
├── LICENSE                          GPL-3.0-or-later
├── hydra-umc.project.json           manifeste : version, maturité, famille
└── test.sh                          vérification de build sans modification
```

</details>

## 🗺️ Feuille de route et limites connues

Les macros xacro ne sont pas développées et les maillages COLLADA (`.dae`) ne sont pas chargés ; les deux donnent une erreur claire. Un robot doit tenir dans 3 à 6 degrés de liberté pour être accepté par STUDIO. L'aller-retour avec le serveur n'a été essayé que sur un serveur de test local, pas sur un vrai HYDRA-UMC-SERVER. Le pupitre Qt Quick est une fenêtre `--qtquick` séparée et ne fait pas partie de l'espace de travail ancrable.

## 🌍 Langues

Ce README et les documents du dépôt existent en huit langues : anglais, espagnol, allemand, français, italien, japonais, chinois et portugais (Portugal). Ils sont écrits ensemble et la CI vérifie que les huit fichiers ont les mêmes sections et les mêmes liens.

## 🔗 Projets liés

Ce projet fait partie de l'écosystème robotique HYDRA-UMC du même auteur (JuanenRac / Electro Hobby 3D). À connaître, car une demande pourrait en réalité concerner l'un de ceux-ci plutôt que ce dépôt.

**Projet Parent**
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — le catalogue de modèles que cet éditeur existe pour peupler ; le résultat final est envoyé directement à un serveur STUDIO en cours d'exécution via `POST /api/models/submit`.

**Directement Liés**
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — éditeur de bureau frère pour la géométrie STL brute du même catalogue de modèles, plutôt que le côté URDF/cinématique qu'édite cet outil.
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — possède le véritable endpoint `POST /api/models/submit` vers lequel cet éditeur envoie les modèles terminés.
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — consomme les modèles URDF créés ici pour piloter sa simulation physique.
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — consomme les modèles URDF créés ici pour piloter sa simulation physique.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — génère des données d'entraînement à partir des modèles créés ici.

**Également Partie de l'Écosystème**

*Noyau Matériel et Plateforme*
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — couche produit reproductible sur Raspberry Pi OS pour le CM5 : agent en lecture seule, config/profils validés, provisionnement WiFi de premier contact.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — le contrat JSON-Schema partagé et la barrière logicielle de contrôle des jobs contre laquelle chaque bridge valide ses commandes (pas une fonction de sécurité certifiée).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — registre déclaratif et validateur de manifestes d'adaptateur pour les connecteurs de machines externes ; étend la propre idée de contrat du SDK aux machines externes sans remplacer les projets de passerelle industrielle.

*Backend et Clients Principaux*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — la conception de la carte mère du bras robotique : hôte NVIDIA Jetson Orin NX + STM32H757 double cœur (la CM5 reste le banc pilote), destinée à coordonner jusqu'à 8 bras-outils via CAN-OTA/SPI-OTA (firmware à un stade précoce ; aucune carte assemblée pour l'instant).
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — centre de commande d'essaim de bureau (PySide6) pour plusieurs serveurs à la fois.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — application de contrôle Android native avec connexion biométrique et compagnon Wear OS jumelé.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — application de contrôle iOS/iPadOS (SwiftUI) avec synchronisation WebSocket en temps réel.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — interface tactile native pour l'écran DSI 7" embarqué sur la CM5 elle-même.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — frontière de coordination pour les flottes AGV/AMR via un éditeur MQTT VDA 5050 (testé uniquement contre une flotte émulée).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — coordinateur haut niveau pour cellules CNC avec accès au statut/octets de contrôle GRBL (testé uniquement contre un émulateur).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — frontière de coordination pour droïdes à pattes/humanoïdes, avec un émetteur de commandes Boston Dynamics Spot (testé uniquement contre un émulateur).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — coordinateur de cellules laser lisant 3 signaux GPIO de clé/enceinte/verrouillage (testé uniquement contre une puce simulée ; il ne peut ni armer ni tirer un laser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — coordinateur sûr de haut niveau du flux de cartes pour le pick-and-place OpenPnP.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — limite de coordination sûre pour imprimantes 3D Moonraker/Klipper, avec des commandes de travail réellement contrôlées.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordinateur avec un transport ROS 2 rclpy à importation paresseuse (pas encore exécuté contre une installation ROS 2).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — frontière de coordination pour UAV équipés de caméra, avec un émetteur de commandes MAVLink (testé uniquement contre un émulateur).

*Plateforme d'Outils URTC*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware pour la carte physique Universal Robot Tool Controller, 25+ profils d'outils sur bus CAN.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — outil de bureau avec GUI pour flasher les cartes URTC, CAN-OTA plus SWD/JTAG puce complète.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — outil de bureau de diagnostic bus CAN en direct pour cartes URTC, un panneau par profil d'outil.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — alternative dans le navigateur à URTC-TESTER via la Web Serial API, sans installation locale.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — passerelle devant le bus CAN d'URTC : liste d'identifiants autorisés, limite de débit et clé de session ; logiciel testé sur ordinateur, pas encore sur un bus réel.

*Nœud Vision IA (Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — hub d'intégration pour le pipeline vision Hailo-8, avec une véritable vérification de préparation matérielle par étape.
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — registre réel de modèles compilés avec vérification sécurisée d'architecture/somme de contrôle Hailo.
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — générateur réel de pipeline GStreamer + configuration MediaMTX avec une véritable limite d'intégration HailoRT.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — loi de correction Position-Based Visual Servoing avec autorisation conditionnée à l'état de zone ; pas encore d'estimation de pose par caméra.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — véritable vérification de franchissement de zone et demande d'arrêt d'urgence, avec exigence de calibration à jour.

*Nœud Cognitif IA (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — hub d'intégration pour le pipeline cognitif Hailo-10 (orchestration LLM/VLA/voix).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — véritable encodage/décodage de jetons d'action et génération de trajectoire pour un modèle Vision-Language-Action.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — véritable interface vocale (VAD + analyseur d'intention) avec un relais Watch borné et soumis à confirmation.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — véritable décomposition de tâches basée sur des règles et récupération sémantique d'erreurs sur les codes d'erreur du MCU.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — véritable recherche de documents TF-IDF avec seulement la stdlib sur la documentation Markdown propre de cet écosystème.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — technicien de maintenance IA local et à portes de politique pour l'écosystème lui-même - observe, diagnostique et propose des corrections ; les deux niveaux de risque les plus élevés ne sont délibérément pas encore implémentés.

*Orchestration et Essaim*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — hub d'intégration avec un véritable contrat de rapport de santé gRPC/Protobuf et machine à états de mission.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — véritable file de travaux basée sur la priorité avec déduplication, sur une véritable API HTTP.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — véritable surveillant de santé de flotte basé sur gRPC avec réessai/backoff et détection d'incohérence d'identité.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — véritable planificateur de chemin 3D basé sur RRT avec validation réelle de collision obstacle/espace de travail.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — véritable synchronisation d'état CRDT LWW-Element-Map, testée par propriétés pour la convergence multi-cellule.

*Jumeau Numérique et Simulation*
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — routeur hardware-in-the-loop avec un verrouillage logiciel de collision entre simulation et matériel réel (testé sans matériel réel).

*Données et Analytique*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — véritable entrepôt de séries temporelles sur sqlite3 avec une véritable API HTTP d'ingestion/requête.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — véritable détecteur d'anomalies par FFT + ligne de base statistique avec surveillance de dérive.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — véritable calcul OEE/disponibilité sur l'historique DATALAKE, avec export CSV reproductible.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — véritable pipeline d'ingestion CAN/WebSocket vers DATALAKE, avec déduplication par séquence.

*Passerelle Industrielle*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — hub d'intégration relayant vers des protocoles industriels, avec une véritable couche de liste blanche de commandes/contre-pression.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — véritable espace d'adressage OPC-UA, vérifié avec une véritable session client de protocole binaire.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — véritable broker MQTT avec authentification par client optionnelle et ACL de topics.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — véritables endpoints XML `/probe` et `/current` MTConnect avec sortie en mode dégradé.

*Outils Complémentaires et Opérations de l'Écosystème*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — panneaux de Résumés Intelligents et de Mise en Évidence d'Anomalies sur DATALAKE/ANOMALY-DETECTOR, avec un repli statistique honnête.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — CLI de flotte avec un véritable contrat de codes de sortie stable, un véritable client en direct de l'API propre de HYDRA-UMC-SERVER.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — application compagnon WearOS avec des motifs d'alerte haptique et un relais vocal vers le téléphone jumelé (pas encore exécutée sur une montre physique).
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware pour un rack de montage de cartes avec décodage réel d'ID d'outil et logique de préchauffage Smart Idle.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware plus un véritable compagnon de vision Python pour une tête d'inspection thermique/RGB.
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — outil administratif de bureau qui découvre, clone et met à jour chaque dépôt de cet écosystème.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — outil de bureau Windows/Linux qui construit une image de la CM5 prête à graver, préchargée avec les versions les plus actuelles de l'écosystème, avec une configuration de premier démarrage Wi-Fi/utilisateur/SSH façon Raspberry Pi Imager.
- **[HYDRA-UMC-OPS-AGENT](https://github.com/JuanenRac/HYDRA-UMC-OPS-AGENT)** — coordinateur d'incidents de maintenance : un rôle edge à faible privilège collecte un instantané d'inventaire/santé assaini, un rôle control-plane le rend en lecture seule et demande à un fournisseur d'IA de suggérer un diagnostic - n'applique jamais de correctif ni ne déploie rien.
- **[HYDRA-UMC-DEV-SERVER](https://github.com/JuanenRac/HYDRA-UMC-DEV-SERVER)** — hôte de développement reproductible (Raspberry Pi 5 / CM5) qui héberge le code source de l'écosystème et exécute des tâches de compilation/test délimitées via une file d'attente durable ; un rôle de développement dédié, explicitement distinct d'un CM5 opérationnel.

## 📚 Documentation

Où lire la suite :

* [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md) - chaque fichier source de l'éditeur avec une ligne sur son rôle
* [docs/LICENSING.md](docs/LICENSING.md) - comment le code, les documents et les maillages sont sous licence
* **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** — la structure interne propre de l'éditeur : pourquoi le parsing, la validation de faisabilité, la résolution des maillages et l'aperçu 3D sont des voies séparées, et ce que cette app ne fait délibérément **pas** (se connecter à un robot, envoyer un URDF ou commander un mouvement de son propre chef).
* **[docs/BUILD_AND_RUN.md](docs/BUILD_AND_RUN.md)** — le chemin de validation non destructif `build-test.bat`/`.sh` par rapport à un vrai paquet `build_exe.bat`/`.sh`, et ce qu'est réellement le pupitre de commandes aujourd'hui (`QToolBar`, pas Qt Quick/QML - voir la section **Thème** ci-dessus).
* **[docs/INTEGRATION_CONTRACT.md](docs/INTEGRATION_CONTRACT.md)** — ce qu'un consommateur en aval d'un fichier URDF exporté doit valider par lui-même ; ce projet ne fournit aucun point de terminaison réseau ni autorité de contrôle matériel qui lui soit propre.
* [Base de sécurité de l'écosystème](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Modèle de menaces de l'écosystème](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Journal des modifications de ce dépôt](CHANGELOG.md)
* [Licence de ce dépôt](LICENSE.md)

## 🤝 Contribuer et communauté

* Avant une pull request, exécutez `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (ou `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`) : il doit afficher `CI_VALIDATION=PASS`. N'exécutez pas `build.sh` ni `build.bat` pour cette vérification ; compiler n'est pas vérifier.
* Les huit README sont écrits à partir d'une source unique dans HYDRA-UMC-DOCS ; ne les modifiez pas à la main. Changez la source et réécrivez-les avec `tools/make_readmes.py`.
* N'affirmez pas dans un README ce qui n'a pas tourné : écrivez « simulé » ou « non essayé sur matériel » quand c'est la vérité.
* Voir [CONTRIBUTING.md](CONTRIBUTING.md), le [code de conduite](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) et [SUPPORT.md](SUPPORT.md).

## 👤 AUTEUR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENCE

GPL-3.0-or-later - [LICENSE](LICENSE).
