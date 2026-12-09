"""French translations. Keys are the English source strings used with ``tr()``.

``tests/unit/test_i18n.py`` checks completeness and matching placeholders for every catalog.
"""

CATALOG: dict[str, str] = {
    "Σ descendant GPU action times, which may overlap.": (
        "Σ des temps GPU des actions descendantes, avec chevauchements possibles."
    ),
    "GPU timeline": "Chronologie GPU",
    "Render passes": "Passes de rendu",
    "Import timestamped queue events or a profiler trace.": (
        "Importez des événements de file horodatés ou une trace de profilage."
    ),
    "Import trace…": "Importer une trace…",
    "Frame window": "Fenêtre de trame",
    "Entire trace": "Trace entière",
    "Timeline zoom": "Zoom de la chronologie",
    "Timeline position": "Position dans la chronologie",
    "Filter by queue, process or event": "Filtrer par file, processus ou événement",
    "Showing {shown} of {total} intervals · {ms} ms": "{shown} intervalles sur {total} · {ms} ms",
    "{track} · {pct}% interval coverage": "{track} · {pct} % de couverture",
    "Capture a frame in RenderDoc, then open its local capture file.": (
        "Capturez une trame dans RenderDoc, puis ouvrez le fichier de capture local."
    ),
    "Open RenderDoc…": "Ouvrir RenderDoc…",
    "Import capture…": "Importer une capture…",
    "Action or marker": "Action ou marqueur",
    "GPU replay (ms)": "Relecture GPU (ms)",
    "Outputs": "Sorties",
    "{api} · {n} actions": "{api} · {n} actions",
    "Capture display limit reached": "Limite d’affichage de la capture atteinte",
    "Choose an installed RenderDoc executable": "Choisir un exécutable RenderDoc installé",
    "RenderDoc could not be opened.": "Impossible d’ouvrir RenderDoc.",
    "Open timeline trace": "Ouvrir la trace de chronologie",
    "Open RenderDoc capture": "Ouvrir une capture RenderDoc",
    "Reading {file}…": "Lecture de {file}…",
    "Trace import failed. Check the format and size.": "Échec de l’importation. Vérifiez le format et la taille.",
    "Capture replay failed. Check RenderDoc and the capture API.": (
        "Échec de la relecture. Vérifiez RenderDoc et l’API de la capture."
    ),
    # --- hotkey modifiers
    "Ctrl": "Ctrl",
    "Shift": "Maj",
    # --- preference kinds
    "Windows default": "Valeur par défaut de Windows",
    "Power saving": "Économie d'énergie",
    "High performance": "Hautes performances",
    "specific GPU": "GPU spécifique",
    # --- overlay: values
    "{size} reserved · shared memory": "{size} réservés · mémoire partagée",
    "shared memory": "mémoire partagée",
    "no load": "aucune charge",
    "unknown": "inconnu",
    "GPU overview": "Vue d'ensemble des GPU",
    "No application in the foreground": "Aucune application au premier plan",
    "No GPU usage detected": "Aucune utilisation du GPU détectée",
    "{gpu} · memory in use, currently no load": "{gpu} · mémoire utilisée, aucune charge actuellement",
    "{gpu} · several GPUs, largest memory share": "{gpu} · plusieurs GPU, plus grande part de mémoire",
    "None – Windows decides ({gpu})": "Aucune – Windows décide ({gpu})",
    "Unknown entry: {raw}": "Entrée inconnue : {raw}",
    "GPU {token} not present – Windows uses its default": ("GPU {token} absent – Windows utilise sa valeur par défaut"),
    "– (not running)": "– (non lancé)",
    "Not running – the preference applies on next start": (
        "Non lancé – la préférence s'applique au prochain démarrage"
    ),
    "Not running – no own GPU preference": "Non lancé – aucune préférence GPU propre",
    "Program file no longer exists (e.g. old version) – the entry can be reset.": (
        "Le fichier du programme n'existe plus (p. ex. ancienne version) – l'entrée peut être réinitialisée."
    ),
    "Application has exited – values show the last known state.": (
        "L'application a été fermée – les valeurs indiquent le dernier état connu."
    ),
    "Protected process – path and details not readable.": "Processus protégé – chemin et détails illisibles.",
    "Store app detected (resolved via ApplicationFrameHost).": (
        "Application du Store détectée (résolue via ApplicationFrameHost)."
    ),
    "Background process without a window.": "Processus en arrière-plan sans fenêtre.",
    "not running": "non lancé",
    "Windows default  (decides itself: {gpu})": "Valeur par défaut de Windows  (décide lui-même : {gpu})",
    # --- overlay: status
    "Preference has no effect – preferred GPU is missing": "Préférence sans effet – le GPU préféré est absent",
    "GPU preference active": "Préférence GPU active",
    "Saved – restart {app} to use the new GPU": "Enregistré – redémarrez {app} pour utiliser le nouveau GPU",
    (
        "{app} uses a different GPU despite the preference – the application apparently picks its GPU "
        "itself. Cannot be forced via Windows; only a GPU option inside the application helps."
    ): (
        "{app} utilise un autre GPU malgré la préférence – l'application choisit apparemment son GPU "
        "elle-même. Impossible à forcer via Windows ; seule une option GPU dans l'application peut aider."
    ),
    "Mismatch – restart needed or the application picks its GPU itself": (
        "Écart – redémarrage nécessaire ou l'application choisit son GPU elle-même"
    ),
    "Saved – takes effect after restarting {app}": "Enregistré – effectif après le redémarrage de {app}",
    "Preference saved – usage currently not measurable": (
        "Préférence enregistrée – utilisation non mesurable pour le moment"
    ),
    "Reset to Windows default – takes effect after restarting {app}": (
        "Réinitialisé à la valeur par défaut de Windows – effectif après le redémarrage de {app}"
    ),
    "No own GPU preference": "Aucune préférence GPU propre",
    # --- assignment support
    "No application selected.": "Aucune application sélectionnée.",
    "Game executable not known yet – start the game once to detect it.": (
        "Exécutable du jeu encore inconnu – lancez le jeu une fois pour le détecter."
    ),
    "Program path not readable (protected process).": "Chemin du programme illisible (processus protégé).",
    "Store apps: please set the GPU under Settings → System → Display → Graphics.": (
        "Applications du Store : définissez le GPU dans Paramètres → Système → Écran → Graphiques."
    ),
    "Program file no longer exists – only reset is possible.": (
        "Le fichier du programme n'existe plus – seule la réinitialisation est possible."
    ),
    "GPU is not present.": "Le GPU est absent.",
    "Identical GPUs cannot be told apart by Windows.": "Windows ne peut pas distinguer des GPU identiques.",
    "Takes effect the next time the application starts.": "Effectif au prochain démarrage de l'application.",
    # --- library
    "The path contains the program version and changes with updates.": (
        "Le chemin contient la version du programme et change avec les mises à jour."
    ),
    "Starts via {launcher}; the preference applies to {exe}.": (
        "Démarre via {launcher} ; la préférence s'applique à {exe}."
    ),
    "Game executable detected during the last session.": "Exécutable du jeu détecté lors de la dernière session.",
    "Game executable estimated (launcher ≠ game process) – confirmed on first play.": (
        "Exécutable du jeu estimé (lanceur ≠ processus du jeu) – confirmé lors de la première partie."
    ),
    # --- application list
    "Running": "En cours d'exécution",
    "Background (no window)": "Arrière-plan (sans fenêtre)",
    "Saved – not running": "Enregistré – non lancé",
    "Installed programs": "Programmes installés",
    "Installed games": "Jeux installés",
    "uses {gpu}": "utilise {gpu}",
    "no GPU load": "aucune charge GPU",
    "program file missing": "fichier du programme manquant",
    "executable not known yet": "exécutable encore inconnu",
    "preferred: GPU missing": "préféré : GPU absent",
    "preferred {gpu}": "préféré {gpu}",
    # --- overlay window
    "in use": "utilisé",
    "preferred": "préféré",
    "APPLICATIONS": "APPLICATIONS",
    "⟳ Rescan": "⟳ Actualiser",
    "Rescan installed games and running applications (F5)": (
        "Actualiser les jeux installés et les applications en cours (F5)"
    ),
    "↺  Follow active application": "↺  Suivre l'application active",
    "Search …": "Rechercher …",
    "⟳ Scanning …": "⟳ Analyse …",
    "Scanning installed programs and games …": "Analyse des programmes et jeux installés …",
    "{apps} programs · {games} games found": "{apps} programmes · {games} jeux trouvés",
    "☰ Applications": "☰ Applications",
    "Uses": "Utilise",
    "Preference": "Préférence",
    "Status": "État",
    "GRAPHICS CARDS": "CARTES GRAPHIQUES",
    "GPU FOR THIS APPLICATION": "GPU POUR CETTE APPLICATION",
    "GPU USAGE OF THE APPLICATION": "UTILISATION GPU DE L'APPLICATION",
    "Show or hide per-GPU usage (P)": "Afficher ou masquer l'utilisation par GPU (P)",
    "Language": "Langue",
    "Windows language": "Langue de Windows",
    "The new language is used after the next start.": "La nouvelle langue sera utilisée au prochain démarrage.",
    "Apply": "Appliquer",
    "Choose a GPU (click or ↑/↓) and apply (Enter).": "Choisissez un GPU (clic ou ↑/↓) et appliquez (Entrée).",
    "📌 Pinned": "📌 Épinglé",
    "📌 Pin": "📌 Épingler",
    # --- tray
    "Open overlay": "Ouvrir la superposition",
    "Rescan graphics cards and games": "Actualiser les cartes graphiques et les jeux",
    "Start with Windows": "Lancer avec Windows",
    "Reset GPU preferences …": "Réinitialiser les préférences GPU …",
    "Open log folder": "Ouvrir le dossier des journaux",
    "Quit": "Quitter",
    # --- controller notifications
    "already taken by another application": "déjà utilisé par une autre application",
    "error {code}": "erreur {code}",
    "Hotkey not available": "Raccourci clavier indisponible",
    "{hotkey} is {reason}. Open the overlay via the tray icon.": (
        "{hotkey} : {reason}. Ouvrez la superposition via l'icône de la zone de notification."
    ),
    "Overlay not available in exclusive fullscreen": "Superposition indisponible en plein écran exclusif",
    "{app} is running in exclusive fullscreen.": "{app} est en plein écran exclusif.",
    "GPU assignment not possible": "Attribution du GPU impossible",
    "Saving failed": "Échec de l'enregistrement",
    "Nothing to reset": "Rien à réinitialiser",
    "SetWhichGPU has not changed any preferences yet.": "SetWhichGPU n'a encore modifié aucune préférence.",
    "Reset GPU preferences": "Réinitialiser les préférences GPU",
    (
        "Reset all GPU preferences changed by SetWhichGPU ({count} application(s)) "
        "to their original state?\n\nEntries that were changed elsewhere in the meantime stay untouched."
    ): (
        "Rétablir l'état d'origine de toutes les préférences GPU modifiées par SetWhichGPU "
        "({count} application(s)) ?\n\nLes entrées modifiées ailleurs entre-temps restent inchangées."
    ),
    "{n} reset": "{n} réinitialisée(s)",
    ", {n} changed elsewhere (left untouched)": ", {n} modifiée(s) ailleurs (inchangée(s))",
    ", {n} failed": ", {n} en échec",
    "GPU preferences reset": "Préférences GPU réinitialisées",
    ". Takes effect after restarting the applications.": ". Effectif après le redémarrage des applications.",
    "Could not change autostart": "Impossible de modifier le démarrage automatique",
    # --- game mode (ADR-0002)
    "🎮 Game mode: disable {gpu} while playing …": "🎮 Mode jeu : désactiver {gpu} pendant la partie …",
    "Game mode": "Mode jeu",
    "Game mode active": "Mode jeu actif",
    "Game mode ended": "Mode jeu terminé",
    "Game mode failed": "Échec du mode jeu",
    "Game mode not possible": "Mode jeu impossible",
    "Game mode not started": "Mode jeu non démarré",
    "Start game mode?": "Démarrer le mode jeu ?",
    "Game mode is already active.": "Le mode jeu est déjà actif.",
    "The device could not be identified.": "Le périphérique n'a pas pu être identifié.",
    "A monitor is connected to this GPU – it is never disabled.": (
        "Un écran est branché sur ce GPU – il n'est jamais désactivé."
    ),
    "This is the only GPU.": "C'est le seul GPU.",
    "The game's executable is unknown.": "L'exécutable du jeu est inconnu.",
    "{n} other process(es) are currently computing on this GPU.": (
        "{n} autre(s) processus calcule(nt) actuellement sur ce GPU."
    ),
    "{n} other process(es) hold memory on this GPU and may lose it.": (
        "{n} autre(s) processus occupe(nt) de la mémoire sur ce GPU et pourrai(en)t la perdre."
    ),
    (
        "{app} ignores the Windows GPU preference. Game mode temporarily disables {gpu} so the game "
        "has to use another GPU.\n\n"
        "1. Confirm the Windows administrator prompt.\n"
        "2. Close {app} if it is running – {gpu} is then disabled.\n"
        "3. Start {app} again.\n"
        "4. When you exit the game, {gpu} is enabled again automatically.\n\n"
        "While game mode is active, {gpu} is unavailable for everything else (e.g. CUDA, Blender, "
        "NVIDIA overlay). You can end it at any time from the tray menu."
    ): (
        "{app} ignore la préférence GPU de Windows. Le mode jeu désactive temporairement {gpu} afin que "
        "le jeu doive utiliser un autre GPU.\n\n"
        "1. Confirmez la demande d'administrateur de Windows.\n"
        "2. Fermez {app} s'il est lancé – {gpu} est alors désactivé.\n"
        "3. Relancez {app}.\n"
        "4. Quand vous quittez le jeu, {gpu} est automatiquement réactivé.\n\n"
        "Tant que le mode jeu est actif, {gpu} n'est disponible pour rien d'autre (p. ex. CUDA, Blender, "
        "superposition NVIDIA). Vous pouvez y mettre fin à tout moment depuis le menu de la zone de notification."
    ),
    "The administrator prompt was declined.": "La demande d'administrateur a été refusée.",
    "Close {app} – then {gpu} will be disabled.": "Fermez {app} – {gpu} sera ensuite désactivé.",
    "{gpu} is disabled – start {app} now.": "{gpu} est désactivé – lancez {app} maintenant.",
    "{gpu} is enabled again.": "{gpu} est de nouveau activé.",
    "{app} was not started in time – {gpu} is enabled again.": (
        "{app} n'a pas été lancé à temps – {gpu} est de nouveau activé."
    ),
    "End game mode – re-enable {gpu}": "Terminer le mode jeu – réactiver {gpu}",
    "Game mode: waiting for the administrator prompt …": "Mode jeu : en attente de la demande d'administrateur …",
    "Game mode: close {app} – then {gpu} will be disabled.": "Mode jeu : fermez {app} – {gpu} sera ensuite désactivé.",
    "Game mode: {gpu} is disabled – start {app} now.": "Mode jeu : {gpu} est désactivé – lancez {app} maintenant.",
    "Game mode active: {gpu} is disabled until {app} exits.": (
        "Mode jeu actif : {gpu} est désactivé jusqu'à la fermeture de {app}."
    ),
    "GPU still disabled": "GPU toujours désactivé",
    (
        "{gpu} is still disabled from a previous game mode session ({app}). Enable it again now?\n\n"
        "Alternatively: Device Manager → Display adapters → {gpu} → Enable device."
    ): (
        "{gpu} est encore désactivé suite à une session de mode jeu précédente ({app}). Le réactiver maintenant ?\n\n"
        "Sinon : Gestionnaire de périphériques → Cartes graphiques → {gpu} → Activer le périphérique."
    ),
    "LOADED AI MODELS ({runtime})": "MODÈLES D'IA CHARGÉS ({runtime})",
    "{runtime}: loaded models can be shown – tray menu → Show loaded AI models": (
        "{runtime} : les modèles chargés peuvent être affichés – menu de la zone de notification → Afficher "
        "les modèles d'IA chargés"
    ),
    "Asking the runtime …": "Interrogation de l'environnement …",
    "The local API requires an API token – not supported.": "L'API locale exige un jeton – non pris en charge.",
    "{runtime} API not reachable (port {port}) – start the local server in {runtime}.": (
        "API de {runtime} injoignable (port {port}) – démarrez le serveur local dans {runtime}."
    ),
    "{runtime} API not reachable (port {port}).": "API de {runtime} injoignable (port {port}).",
    "No model loaded": "Aucun modèle chargé",
    "CPU only": "CPU uniquement",
    "{gpu} % GPU / {cpu} % CPU": "{gpu} % GPU / {cpu} % CPU",
    "Runs on {gpu} (measured)": "Tourne sur {gpu} (mesuré)",
    "Spread over several GPUs (measured): {split}": "Réparti sur plusieurs GPU (mesuré) : {split}",
    "No GPU usage measured right now": "Aucune utilisation GPU mesurée pour le moment",
    "Show loaded AI models (Ollama, LM Studio, …)": "Afficher les modèles d'IA chargés (Ollama, LM Studio, …)",
    "Asks local AI programs on this PC (localhost only) which models are loaded – nothing leaves the PC": (
        "Demande aux programmes d'IA locaux de ce PC (localhost uniquement) quels modèles sont "
        "chargés – rien ne quitte le PC"
    ),
    "{runtime} is running without its API – start it with {flag} to see the model.": (
        "{runtime} tourne sans API – lancez-le avec {flag} pour voir le modèle."
    ),
    "{runtime} gave an unexpected answer (port {port}).": "{runtime} a donné une réponse inattendue (port {port}).",
    "{gpu} · this app {pct} % load": "{gpu} · cette app {pct} % de charge",
    "Total {pct} %": "Total {pct} %",
    "Load of the whole graphics card – all applications together": (
        "Charge de toute la carte graphique – toutes les applications ensemble"
    ),
    "Last 30 seconds. Card colour: whole graphics card (all apps). White: the selected app.": (
        "30 dernières secondes. Ligne de la couleur de la carte : toute la carte graphique (toutes les "
        "applications). Ligne blanche : l'application sélectionnée."
    ),
    "Share of the selected application in this graphics card's load": (
        "Part de l'application sélectionnée dans la charge de cette carte graphique"
    ),
    "last 30 s": "30 dernières s",
    "VR game (Meta Horizon Link)": "Jeu VR (Meta Horizon Link)",
    "Added by you": "Ajoutés par vous",
    "+ Add program …": "+ Ajouter un programme …",
    "Add a program that is not listed – choose its .exe file": (
        "Ajouter un programme absent de la liste – choisissez son fichier .exe"
    ),
    "Remove from list": "Retirer de la liste",
    "Add program": "Ajouter un programme",
    "Programs (*.exe)": "Programmes (*.exe)",
    "Program not added": "Programme non ajouté",
    "Please choose an existing program file (.exe).": "Choisissez un fichier programme (.exe) existant.",
    "Loading applications and games …": "Chargement des applications et des jeux …",
    "Close (also when pinned) · Esc": "Fermer (même si épinglé) · Échap",
    "0.1 % low": "0,1 % bas",
    "1 % low": "1 % bas",
    "ANALYSIS": "ANALYSE",
    "Balanced – neither clearly GPU- nor CPU-limited.": "Équilibré – ni clairement limité par le GPU ni par le CPU.",
    "Choose a running application (e.g. a game) to analyse its frames.": (
        "Choisissez une application en cours (p. ex. un jeu) pour analyser ses images."
    ),
    "Choose an application (left list or the active window) to analyse it.": (
        "Choisissez une application (liste à gauche ou fenêtre active) pour l'analyser."
    ),
    "Display latency": "Latence d'affichage",
    "Engines of the application": "Moteurs de l'application",
    "FPS": "IPS",
    "Frame analysis": "Analyse des images",
    "Frame analysis needs a one-time Windows permission (group “Performance Log Users”).": (
        "L'analyse des images nécessite une autorisation Windows unique (groupe « Utilisateurs du "
        "journal de performances »)."
    ),
    (
        "Frame analysis reads Windows' own performance events (via PresentMon) – nothing is injected "
        "into games. Windows allows this only for members of the group “Performance Log "
        "Users”.\n\nSetWhichGPU can add your account to this group once; Windows asks for administrator "
        "rights for that. It takes effect after your next Windows sign-in.\n\nSet up now?"
    ): (
        "L'analyse des images lit les propres événements de performance de Windows (via PresentMon) – "
        "rien n'est injecté dans les jeux. Windows ne le permet qu'aux membres du groupe « Utilisateurs "
        "du journal de performances ».\n\nSetWhichGPU peut ajouter votre compte à ce groupe une seule "
        "fois ; Windows demande pour cela des droits d'administrateur. Effectif après votre prochaine "
        "ouverture de session Windows.\n\nConfigurer maintenant ?"
    ),
    "Frame time": "Temps d'image",
    "Frame times (last 300 frames)": "Temps d'image (300 dernières images)",
    "Frames": "Images",
    "GPU busy": "GPU occupé",
    "GPU-limited – the graphics card is the bottleneck.": (
        "Limité par le GPU – la carte graphique est le goulot d'étranglement."
    ),
    "Graphics card now: {values}": "Carte graphique maintenant : {values}",
    "Not GPU-limited – the GPU waits (CPU, frame limiter or V-Sync).": (
        "Pas limité par le GPU – le GPU attend (CPU, limiteur d'images ou V-Sync)."
    ),
    "Not displayed": "Non affichées",
    "Overview": "Aperçu",
    "Performance and frame analysis (F)": "Analyse des performances et des images (F)",
    "Permission set up – active after your next Windows sign-in (sign out and in again).": (
        "Autorisation configurée – active après votre prochaine ouverture de session (déconnectez-vous "
        "puis reconnectez-vous)."
    ),
    "Permission set up – frame analysis works after your next Windows sign-in.": (
        "Autorisation configurée – l'analyse des images fonctionne après votre prochaine ouverture de session."
    ),
    "Present mode": "Mode de présentation",
    "PresentMon could not be started.": "Impossible de démarrer PresentMon.",
    "PresentMon is missing in this installation – frame analysis is not available.": (
        "PresentMon est absent de cette installation – l'analyse des images n'est pas disponible."
    ),
    "Recording {app} … ({n} frames)": "Enregistrement de {app} … ({n} images)",
    "Records the frames of {app} from Windows events – nothing is injected into the game.": (
        "Enregistre les images de {app} à partir d'événements Windows – rien n'est injecté dans le jeu."
    ),
    "Save CSV …": "Enregistrer CSV …",
    "Save frame data": "Enregistrer les données d'images",
    "Set up permission …": "Configurer l'autorisation …",
    "The permission could not be set up.": "Impossible de configurer l'autorisation.",
    "Video memory of the application: {size}": "Mémoire vidéo de l'application : {size}",
    "White: frame time. Blue: time the GPU was busy with the frame.": (
        "Blanc : temps d'image. Bleu : temps pendant lequel le GPU travaillait sur l'image."
    ),
    "Windows refused the event recording – the permission is not active yet.": (
        "Windows a refusé l'enregistrement des événements – l'autorisation n'est pas encore active."
    ),
    "scale 0–{ms} ms · lines at 60/30 fps": "échelle 0–{ms} ms · lignes à 60/30 IPS",
    "{app} has exited – recording stopped.": "{app} s'est fermé – enregistrement arrêté.",
    "{app} is not using a graphics card right now.": "{app} n'utilise aucune carte graphique pour le moment.",
    "■ Stop": "■ Arrêter",
    "▬ GPU busy": "▬ GPU occupé",
    "▬ frame time": "▬ temps d'image",
    "▶ Start frame analysis": "▶ Démarrer l'analyse des images",
    "📈 Analysis": "📈 Analyse",
    "Pinned · A unpin · L applications · F analysis · ↑/↓ + Enter GPU · Esc closes": (
        "Épinglé · A détacher · L applications · F analyse · ↑/↓ + Entrée GPU · Échap ferme"
    ),
    "Esc closes · A pin · L applications · F analysis · ↑/↓ + Enter GPU · P processes": (
        "Échap ferme · A épingler · L applications · F analyse · ↑/↓ + Entrée GPU · P processus"
    ),
    "Click to expand or collapse": "Cliquer pour déplier ou replier",
    "Apply the chosen GPU (Enter)": "Appliquer le GPU choisi (Entrée)",
    (
        "Records every frame the selected app shows – from Windows' own events via PresentMon, "
        "nothing is injected. 16.7 ms frame time = 60 FPS; the 1 % low is the FPS of the slowest 1 "
        "% of frames and reveals stutter. GPU busy near 100 % means the graphics card is the "
        "bottleneck; lower values mean the CPU, a frame limiter or V-Sync sets the pace. Recording "
        "continues while the overlay is closed – start it, play, then stop it here."
    ): (
        "Enregistre chaque image affichée par l'application choisie – à partir des événements de "
        "Windows via PresentMon, rien n'est injecté. 16,7 ms par image = 60 FPS ; le 1 % low est le"
        " FPS des 1 % d'images les plus lentes et révèle les saccades. Un GPU occupé proche de 100 "
        "% signifie que la carte graphique est le goulot d'étranglement ; des valeurs plus basses "
        "signifient que le CPU, un limiteur d'images ou la V-Sync imposent le rythme. "
        "L'enregistrement continue quand l'overlay est fermé – lancez-le, jouez, puis arrêtez-le "
        "ici."
    ),
    (
        "No frames yet: frames only arrive while the app draws. Minimised or idle windows draw "
        "little or nothing – bring it to the front or move something in it."
    ): (
        "Pas encore d'images : elles n'arrivent que pendant que l'application dessine. Les fenêtres"
        " réduites ou inactives dessinent peu ou rien – mettez-la au premier plan ou faites-y "
        "bouger quelque chose."
    ),
    ("Average frames per second over the whole recording."): (
        "Images par seconde en moyenne sur tout l'enregistrement."
    ),
    ("FPS of the slowest 1 % of frames – far below the average means stutter."): (
        "FPS des 1 % d'images les plus lentes – très en dessous de la moyenne signifie des saccades."
    ),
    ("FPS of the slowest 0.1 % of frames – single hitches."): (
        "FPS des 0,1 % d'images les plus lentes – à-coups isolés."
    ),
    ("Average time between two frames (16.7 ms = 60 FPS)."): "Temps moyen entre deux images (16,7 ms = 60 FPS).",
    ("Share of the frame time the graphics card was working on the frame."): (
        "Part du temps d'image pendant laquelle la carte graphique a travaillé sur l'image."
    ),
    ("Time from the app handing over a frame until it appears on screen."): (
        "Temps entre la remise d'une image par l'application et son apparition à l'écran."
    ),
    ("Frames that were replaced by a newer one before reaching the screen."): (
        "Images remplacées par une plus récente avant d'atteindre l'écran."
    ),
}
