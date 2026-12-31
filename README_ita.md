<!-- =============================================================================
HYDRA-UMC-EDITOR-URDF - Desktop URDF creator and editor for the model catalogue of HYDRA-UMC-STUDIO
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-EDITOR-URDF banner" width="100%">
</p>

# 🖌️ HYDRA-UMC-EDITOR-URDF

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | 🇮🇹 <b>Italiano</b> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🖌️ Creatore/Editor grafico di URDF per il Catalogo Modelli di HYDRA-UMC-STUDIO

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.12-3776AB.svg" alt="Language">
  <img src="https://img.shields.io/badge/Framework-PySide6-41CD52.svg" alt="Framework">
  <img src="https://img.shields.io/badge/Format-URDF-red.svg" alt="Format">
  <img src="https://img.shields.io/badge/Tests-775%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.2.6-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-established-2EA44F.svg" alt="Maturity">
</p>

---

---

**Controllo di onestà - cosa funziona davvero oggi:** Nulla di questo è stato verificato su un robot fisico. Il nucleo di logica pura - parsing/esportazione URDF (`urdf/parser.py`, `urdf/writer.py`), validazione di fattibilità DOF (`urdf/dof.py`), cinematica diretta (`render/kinematics.py`), stima dell'inerzia (`inertia_calc.py`), risoluzione dei riferimenti alle mesh e download dello zipball GitHub (`source/scan.py`, `source/github_fetcher.py`, `source/local_folder.py`), il modello in memoria (`models.py`), l'elenco della galleria (`gallery.py`) e il caricatore i18n (`i18n.py`) - è reale ed è coperto da 775 test superati (`tests/`), nessuno dei quali importa PySide6/PyOpenGL tranne i pochi che aprono senza schermo la schermata DOF, il pannello di validazione fisica e il deck Qt Quick (vengono saltati dove mancano le librerie di piattaforma Qt). `test_github_fetcher.py` simula ogni chiamata di rete - un vero download di uno zipball GitHub è stato eseguito manualmente, mai come parte della suite automatizzata. Il livello Qt/OpenGL (`render/viewport.py` con il suo `UrdfGLRenderer`, `render/mesh.py`, ogni pannello `ui/*`, e l'`OffscreenUrdfRenderer` del deck `--qtquick`) è codice reale e funzionante ma con copertura di test automatizzata solo per la schermata DOF e il pannello di validazione fisica (senza schermo) - il resto richiede un vero display/plugin di piattaforma Qt, che la CI non ha, quindi viene verificato a mano, non da una suite di test. Il `StudioClient` di `server/client.py` (login/push/pull contro il `server.ts` di HYDRA-UMC-SERVER) è codice HTTP reale, provato contro un piccolo server locale che rispetta il contratto di `server.ts` (il token a ogni chiamata, una collisione di nome, il download di un modello, una risposta ostile). L'espansione xacro e il caricamento di mesh COLLADA (`.dae`) sono non-funzionalità esplicite e dichiarate (un errore chiaro, non un parsing errato silenzioso) - vedi la nota di onestà nella Panoramica più sotto e le sezioni Parsing URDF/Caricamento Mesh per il perché. Vedi `CHANGELOG.md` per ciò che è stato consegnato esattamente finora. L'unica eccezione è facoltativa: con `xacro_expand` impostato a true in `hydra_editor_urdf_config.json` e lo strumento `xacro` installato sulla macchina, un file xacro viene espanso da quello strumento (non viene incluso nulla).

> **Stato di sicurezza (safety e security):** questo ecosistema non è un sistema di sicurezza certificato. Non esiste ancora un percorso E-STOP hardware, né limiti o interblocchi imposti dal firmware; i comandi di movimento hanno mosso macchine reali solo su una stampante 3D e una macchina pick and place (non su una CNC né su un laser), e nessun arresto qui è una funzione di sicurezza; le immagini firmware sono controllate con CRC-32 e una firma Ed25519, e una compilazione di rilascio rifiuta le chiavi di sviluppo pubblicate (i bootloader di URTC dietro il relè non usano più una chiave condivisa: la scheda principale verifica un record Ed25519 rispetto a una tabella di chiavi pubbliche, e una scheda di espansione installa un'immagine solo se la scheda principale le ha confermato proprio quell'immagine); TLS e TLS reciproco sono opzionali e disattivati per impostazione predefinita; nessuna scheda propria è stata ancora assemblata o provata. Leggi la [base di sicurezza](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) e il [modello delle minacce](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) prima di fidarti di qualsiasi affermazione qui per la sicurezza di una persona.

---

## 📋 In breve

| | |
|---|---|
| Versione | `0.2.6` |
| Maturità | Consolidato |
| Test | 775 (`python -m pytest tests -q`) |
| Tecnologia | Python / PySide6 / Qt6 / OpenGL |
| Destinazione | Il PC di chi lo usa |
| Su hardware reale | Non applicabile: nulla qui gira su hardware |

**Vai a:** [Panoramica](#-panoramica) · [Architettura](#-architettura) · [Funzionalità](#-funzionalità) · [Sicurezza e protezione](#-sicurezza-e-protezione) · [Interfacce](#-interfacce) · [Configurazione](#-configurazione) · [Avvio rapido](#-avvio-rapido) · [Test](#-test) · [Risoluzione dei problemi](#-risoluzione-dei-problemi) · [Struttura del repository](#-struttura-del-repository) · [Progetti correlati](#-progetti-correlati)

## 🚦 Stato del progetto

Ogni riga è una parte di questo repository e il semaforo dice a che punto è oggi. È scritta in base a ciò che il repository può mostrare (test, compilazioni, esecuzioni), non a ciò che è previsto.

🟢 Fatto e verificato · 🟡 Funziona, con limiti noti · 🟠 Fatto a metà o non ancora verificato · 🔴 Non fatto o non funzionante · ⚪ Non applicabile

| Area | Stato | Cosa significa qui |
|---|---|---|
| Software | 🟢 | Completo per il suo scopo e stabile; la verifica di onestà di questo README elenca i limiti noti |
| Test | 🟢 | 775 test automatici, eseguiti a ogni modifica |
| Hardware reale | ⚪ | Non applicabile: nulla qui gira su hardware |
| Distribuzione | 🟠 | Pubblicato come release; l'installazione su una macchina pulita è documentata ma non registrata |
| Lingue e accessibilità | 🟡 | L'interfaccia e la sua guida sono in otto lingue; l'uso con tastiera e screen reader non è stato provato |
| Documentazione | 🟢 | README in otto lingue, verificato rispetto al manifesto a ogni modifica |

## 🎯 Panoramica

**HYDRA-UMC EDITOR-URDF** è lo strumento desktop che trasforma il "portare un nuovo robot nel catalogo modelli di [HYDRA-UMC STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)" da un'indagine manuale, robot per robot, in un flusso di lavoro grafico e ripetibile. In passato, ogni modello di robot reale nel catalogo di STUDIO ci è arrivato allo stesso modo: trovare un repository di descrizione su GitHub, capire come si risolvono i suoi riferimenti alle mesh, contare i gradi di libertà nella sua catena cinematica, verificare se STUDIO è effettivamente in grado di pilotarne così tanti, e posizionare a mano il risultato in `public/models/`. Questa app automatizza l'intero processo - preleva i file sorgente da un URL GitHub o da una cartella locale già scaricata, risolve ogni riferimento `<mesh filename="...">` (URI `package://` incluse) contro i file reali su disco, valida il conteggio dei DOF della catena rispetto a ciò che la cinematica di STUDIO supporta oggi, modifica colore/scala/limiti di giunto/tipo di giunto con un'anteprima 3D in tempo reale, e invia il risultato finito direttamente a un server STUDIO in esecuzione.

Costruito con **Python** e **PySide6/Qt6**, usando gli stessi pattern architetturali già validati nell'altro strumento desktop di questo ecosistema, [HYDRA-UMC SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE): uno spazio di lavoro agganciabile in stile Photoshop/Fusion-360 (`QDockWidget`), un viewport 3D OpenGL scritto a mano (`QOpenGLWidget` + shader GLSL 3.3 core-profile, nessun percorso legacy `glBegin`/`glEnd`), e un unico oggetto controllore centrale che possiede lo stato e a cui ogni pannello dell'interfaccia è in ascolto tramite segnali Qt. Riutilizzare qui questo pattern - invece di esplorare un nuovo stack UI/rendering per uno strumento gemello nello stesso ecosistema - è una scelta deliberata, non una svista.

**Nota di onestà, in linea con la convenzione documentale già seguita nel resto di questo ecosistema:** questa app non espande le macro [xacro](http://wiki.ros.org/xacro) e non carica mesh COLLADA (`.dae`). Entrambe sono limitazioni nominate ed esplicite (un messaggio di errore chiaro, non un'analisi silenziosamente errata o un link mancante nel viewport) piuttosto che un tentativo implementato a metà - vedi le sezioni **URDF Parsing** e **Mesh Loading** più sotto per il motivo, e per cosa servirebbe un lavoro aggiuntivo consistente per un supporto reale di entrambe. L'unica eccezione è facoltativa: con `xacro_expand` impostato a true in `hydra_editor_urdf_config.json` e lo strumento `xacro` installato sulla macchina, un file xacro viene espanso da quello strumento (non viene incluso nulla).

## 🧩 Ruolo in HYDRA-UMC

**HYDRA-UMC-EDITOR-URDF** è lo strumento desktop che trasforma il porting di un nuovo robot nel catalogo dei modelli di HYDRA-UMC-STUDIO da un'indagine manuale a un flusso ripetibile. Carica un URDF da un repository GitHub o da una cartella locale, dice se il robot rientra nei 3-6 gradi di libertà supportati da STUDIO, lo mostra in una vista 3D dal vivo dove i link si possono ricolorare, scalare e dotare di nuovi limiti di giunto, ed esporta l'URDF o lo invia a un HYDRA-UMC-SERVER.

> **Piattaforma:** dove questo README dice CM5, intende il banco pilota che funziona oggi; la piattaforma di destinazione di HYDRA-UMC è un NVIDIA Jetson Orin NX da 16 GB, un progetto non costruito né provato.

## 🏛️ Architettura

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-EDITOR-URDF architecture" width="100%">
</p>

## 🖼️ Schermate

Catturate su un banco di prova con dati di esempio inventati e senza alcuna installazione reale dietro.

<p align="center">
  <img src="images/screenshots/editor.png" alt="L'editor di robot" width="100%">
</p>

<p align="center"><em>Un braccio di esempio caricato da un file URDF: albero dei link, vista 3D, cursori dei giunti e proprietà del link selezionato.</em></p>

<p align="center">
  <img src="images/screenshots/dof.png" alt="Controllo dei gradi di libertà" width="100%">
</p>

<p align="center"><em>Il controllo dei gradi di libertà prima di caricare il modello sul server.</em></p>

## ✨ Funzionalità

### Caricamento delle Sorgenti - GitHub o Cartella Locale

Due modi per indirizzare l'app verso i file sorgente di un robot, entrambi confluiscono nello stesso percorso di importazione:

- **Da un URL GitHub** - accetta un URL completo `https://github.com/owner/repo` (con o senza `/tree/<branch>`), uno stile SSH `git@github.com:owner/repo.git`, o la forma breve nuda `owner/repo`. Deliberatamente **non** invoca `git clone` come sottoprocesso, il che renderebbe un'installazione di `git` una dipendenza runtime obbligatoria sia su Windows che su Linux per qualcosa che un semplice download HTTPS già fa: GitHub serve uno zipball di qualsiasi branch/tag/commit da `codeload.github.com` senza bisogno di autenticazione per un repository pubblico, quindi questo usa esclusivamente `urllib.request` + `zipfile` della libreria standard, nient'altro. Sono supportati solo i repository pubblici - non c'è gestione di token/credenziali, e lo zipball di un repository privato restituisce 404 come uno inesistente.
- **Da una cartella locale** - per un repository già scaricato a mano, o una copia di lavoro che l'operatore sta modificando attivamente al di fuori di questa app.
- **Dalla Gallery** - un menu a tendina "Gallery" sopra il campo URL GitHub (`hydra_editor_urdf/gallery.py`) elenca un piccolo set iniziale di repository di descrizione robot reali, verificati a mano (`universal_robot` di ROS-Industrial, `open_manipulator` di ROBOTIS). Scegliere una voce compila solo l'URL e mostra la sua descrizione - non avvia mai da sola un download, l'operatore deve comunque premere Fetch, come se avesse digitato l'URL a mano.

In entrambi i casi, l'app trova poi ricorsivamente ogni file `*.urdf`/`*.xacro` sotto la cartella scelta, li elenca tutti (un vero repository di descrizione robot spesso ne distribuisce più di uno - un braccio nudo più una variante "con pinza" è un abbinamento comune), e seleziona automaticamente il più grande per dimensione del file come default ragionevole per "quello principale" - passare a un candidato diverso in seguito è un doppio clic nel pannello Source, non un nuovo recupero.

La **risoluzione dei riferimenti alle mesh** è il vero lavoro poco brillante che ogni sessione manuale passata di porting di un robot in questo ecosistema ha fatto a mano: un `<mesh filename="package://some_pkg/meshes/link1.stl"/>` di un URDF non è praticamente mai un percorso apribile direttamente una volta che il file si trova in una semplice cartella scaricata invece che in un workspace ROS attivo, dove `package://` si risolve tramite l'indice dei pacchetti ROS. Il resolver prova, in ordine: (1) il riferimento come percorso relativo alla cartella dello stesso URDF, (2) lo stesso riferimento con un segmento iniziale in stile `package://` col nome del pacchetto rimosso, (3) come percorso assoluto se già lo è, e (4) per solo basename ovunque sotto la cartella sorgente - che è ciò che effettivamente gestisce una vera URI `package://`, dato che lo schema e il nome del pacchetto sono privi di significato fuori da un workspace ROS attivo, ma il nome del file della mesh resta comunque individuabile.

### Validazione di Fattibilità DOF

La versione automatizzata dello stesso giudizio che le sessioni passate proprie di questo ecosistema facevano a mano per ogni robot aggiunto al catalogo di STUDIO: **la cinematica propria di STUDIO supporta oggi catene seriali a 3, 4, 5 e 6 DOF** (il suo `RobotState.joints` è una mappa fissa `j1..j6`) - una manciata di bracci candidati reali, con licenza chiara, ricercati in passato si sono rivelati a 7, 8 o 9 DOF e sono stati scartati esattamente per questo motivo, non ipoteticamente. A ogni importazione (e dopo ogni modifica dal vivo che potrebbe cambiare il conteggio - ridefinire il tipo di un giunto, per esempio), l'app percorre il grafo reale dei giunti genitore/figlio e riporta:

- **Conteggio DOF** - solo i giunti `revolute`/`continuous`/`prismatic` contano come un vero grado di libertà controllabile; `fixed` non ne contribuisce nessuno.
- **Tipi di giunto non supportati** - un singolo giunto `floating` o `planar` in qualsiasi punto della catena rende l'intero robot non fattibile indipendentemente dal conteggio DOF, poiché il modello di giunto di STUDIO non ha una rappresentazione per nessuno dei due.
- **Integrità dell'albero** - è richiesto esattamente un link radice (un vero albero, non una foresta o un ciclo); qualsiasi link non raggiungibile da quella radice tramite una catena di giunti viene segnalato come disconnesso, e qualsiasi link non referenziato da alcun giunto come orfano.
- **`<limit>` mancante** - richiesto dalla specifica URDF per qualsiasi giunto che non sia `continuous`; segnalato per ogni singolo giunto se assente.

Il verdetto e ogni motivazione dietro di esso vengono renderizzati dal vivo nel pannello DOF, e il pannello Upload rifiuta di inviare a un server un robot non fattibile.

### Modifica dal Vivo con una vera Anteprima 3D

Il pannello Properties modifica qualsiasi link sia selezionato nell'albero dei link del pannello Viewport, e ogni modifica altera il modello caricato sul posto e ri-valida/ri-renderizza tramite un unico segnale (`EditorController.notify_tree_changed`) - nessun pannello deve sapere come il viewport o il report DOF reagiscono alla propria modifica:

- **Ricolorazione** - il materiale visivo di un link, scelto tramite una finestra di dialogo colore standard. Un materiale condiviso per nome tra più link (una dichiarazione `<material name="...">` di primo livello di un vero URDF, referenziata da più di un `<visual>`) ricolora insieme tutti i link che lo condividono, coerentemente con ciò che quella sintassi di materiale condiviso significa realmente nella specifica.
- **Riscalatura** - un fattore di scala per asse (X/Y/Z) sulla trasformazione `<mesh scale="...">` propria della geometria mesh, non una riscrittura distruttiva dei dati dei triangoli della mesh stessa - la stessa modifica riapplicata in seguito riparte sempre dalla mesh originale, non modificata.
- **Ricambio tipo e nuovi limiti di un giunto** - cambia il tipo di un giunto (uno qualsiasi dei 6 definiti dalla specifica URDF) e il suo limite inferiore/superiore, con il verdetto del pannello DOF che si aggiorna immediatamente, poiché un cambio di tipo può modificare il conteggio DOF o introdurre un tipo non supportato.
- **Massa e inerzia** - "Auto-calculate" compila massa/Ixx/Iyy/Izz dalla geometria del link selezionato usando le formule chiuse a densità uniforme di `inertia_calc.py` (esatte per Box/Cilindro/Sfera, un'approssimazione a bounding-box per Mesh); una massa inserita a mano prevale sempre sulla stima basata sulla densità, e senza una massa inserita l'app assume una densità generica dell'alluminio (2700 kg/m³) e lo segnala in una nota. "Apply" applica i campi a `Link.inertial` - lo stesso schema in due passi calcola-poi-applica di Scale/Joint sopra.

Il pannello **Viewport** ospita la vera vista 3D OpenGL più uno slider di jog per ogni giunto mobile, così l'operatore può visualizzare in anteprima l'URDF che si muove nel suo vero range prima ancora di toccare STUDIO. La cinematica diretta (`render/kinematics.py`) è generica rispetto a qualsiasi albero appena importato - a differenza del modulo di cinematica proprio di HYDRA-UMC SUITE, che pilota un registro fisso di poche decine di modelli di robot noti e verificati a mano, questa app deve posare un URDF arbitrario, mai visto prima, quindi compone il vero `<origin>`/`<axis>` di ogni giunto (formula di rotazione di Rodrigues per un asse revolute arbitrario, non solo la scorciatoia delle direzioni cardinali su cui un registro fisso potrebbe basarsi) percorrendo il vero grafo genitore/figlio.

**Z-up, non Y-up** - l'unica divergenza deliberata dalla convenzione di viewport propria di HYDRA-UMC SUITE: URDF è di per sé un formato Z-up (la gravità è `-Z`, ogni `<origin>`/`<axis>` in un file sorgente è scritto assumendolo), e il compito di questa app è mostrare e modificare fedelmente un URDF nella sua stessa convenzione, non riorientarlo in qualunque cosa un visualizzatore a valle (la scena Three.js di STUDIO, la scena OpenGL propria di SUITE) preferisca.

### Caricamento delle Mesh

Sia `.stl` (tramite `numpy-stl`) che `.obj` (un piccolo loader Wavefront scritto a mano - solo `v`/`vn`/`f`, facce n-gon triangolate a ventaglio) sono di prima classe. **COLLADA (`.dae`) non è supportato** - è un formato di scene-graph XML molto più grande (animazione scheletrica, sistemi di coordinate multipli, materiali/texture incorporati) che richiederebbe un vero parser per essere gestito onestamente invece che un tentativo di indovinare quali tag usi un `.dae` "semplice"; un link che ne referenzia uno riceve un errore chiaro e nominato invece di scomparire silenziosamente dal viewport o far crashare l'intera importazione. Ogni mesh caricata riceve anche la stessa protezione difensiva millimetri-contro-metri applicata dal proprio `useRealScaleSTL()` di HYDRA-UMC STUDIO e dal proprio loader di mesh di HYDRA-UMC SUITE: un link più grande di 5 metri reali su qualsiasi asse è molto più probabilmente un'esportazione in scala millimetrica priva di metadati sull'unità di misura che una vera parte gigante di robot, e viene riscalato automaticamente per 0.001.

---

I percorsi delle mesh sono confinati: un `<mesh filename>` viene risolto solo in un file `.stl`, `.obj` o `.dae` nella cartella aperta, nella cartella dell'URDF o in una cartella aggiunta con «Locate Missing Meshes»; i segmenti `..`, i percorsi assoluti e gli URI `file://` che portano altrove vengono ignorati e solo quei file vengono caricati. Le mesh vuote, troncate o malformate sono segnalate come non caricate invece di fermare il visualizzatore. La protezione millimetri-metri riscala qualsiasi mesh più grande di 5 unità prima di applicare la `scale` dell'URDF, quindi una mesh già scalata dall'URDF può essere ridotta due volte. I tag che l'editor non modella (`<dynamics>`, `<safety_controller>`, `<mimic>`, `<transmission>`, `<gazebo>`, texture dei materiali) non vengono conservati quando si riesporta un URDF.

### Parsing ed Esportazione URDF

XML semplice tramite `xml.etree.ElementTree` della libreria standard - nessuna dipendenza da `lxml` necessaria per un formato così semplice. Il modello in memoria (`hydra_editor_urdf/models.py`) è deliberatamente un albero di dataclass semplice, mutabile e sviluppato in casa, piuttosto che un wrapper attorno a una libreria Python URDF già esistente come `urdfpy` o `yourdfpy`: questa app ha bisogno di *modificare* l'albero interattivamente e ri-renderizzare ogni modifica dal vivo, cosa per cui una libreria di parsing pensata prevalentemente per la sola lettura non è adatta, e possedere il modello per intero lo mantiene piccolo, ispezionabile e libero dal ritmo di rilascio di una dipendenza di terze parti. Nomi dei campi e default seguono da vicino il vero [schema XML di URDF](http://wiki.ros.org/urdf/XML), così la coppia parser/writer resta una mappatura XML↔oggetto sottile e ovvia.

**xacro non viene espanso.** [xacro](http://wiki.ros.org/xacro) è un preprocessore di macro Python/XML con un proprio pacchetto ROS e una propria catena di dipendenze, e un vero file xacro è risolvibile in modo affidabile solo dentro lo stesso ambiente di pacchetto ROS contro cui è stato scritto (argomenti di macro, include in stile `$(find pkg)`, ecc.) - qualcosa che questa app non ha modo di riprodurre onestamente. Un file che usa tag `<xacro:...>` o dichiara il namespace xacro riceve un errore chiaro che spiega la limitazione e indirizza allo strumento a riga di comando `xacro` di ROS per preprocessarlo prima, invece di un'analisi silenziosamente errata. L'unica eccezione è facoltativa: con `xacro_expand` impostato a true in `hydra_editor_urdf_config.json` e lo strumento `xacro` installato sulla macchina, un file xacro viene espanso da quello strumento (non viene incluso nulla).

**Controlli ed esportazioni facoltativi, tutti disattivati per impostazione predefinita** (interruttori in `hydra_editor_urdf_config.json`): `self_collision_check` elenca, come avvisi, le coppie di link i cui riquadri si sovrappongono nella posa iniziale o muovendo un giunto alla volta (`self_collision_steps`, `self_collision_tolerance_m`; i riquadri contengono le forme reali, quindi può essere segnalato un quasi-contatto ma una sovrapposizione non sfugge); `license_check` avvisa delle mesh senza file LICENSE, COPYING, NOTICE o ATTRIBUTION nelle loro cartelle e delle licenze con condizioni, e da quanto trovato si può generare un testo ATTRIBUTION; la finestra Esporta ha una casella Y verso l'alto che scrive il modello per una scena Three.js (un link radice ruota il mondo di un quarto di giro, `y_up_scale` scala le lunghezze). Nessuno cambia la fattibilità né ciò che viene scritto finché non è attivato.

**Controllo fisico del modello, disattivato per impostazione predefinita** (`physical_check` in `hydra_editor_urdf_config.json`; dettagli in `docs/PHYSICAL_CHECK.md`): la schermata dei GDL elenca, come avvisi, ciò che un corpo reale non potrebbe essere - più di una radice, un ciclo, un link inutilizzato o irraggiungibile, una massa non maggiore di 0, un tensore d'inerzia non definito positivo o i cui momenti principali violano la disuguaglianza triangolare (Ixx + Iyy >= Izz e le permutazioni), lower sopra upper, effort o velocity non maggiori di 0, un asse nullo o non unitario, un giunto continuo con limiti, una mesh mancante o scalata male, e lunghezze, angoli o masse che sembrano millimetri, gradi o grammi. Ogni avviso indica la regola, l'elemento, il valore, il limite e una correzione suggerita che non viene mai applicata. Lo stesso controllo gira senza finestra con `python main.py --cli physical-check FILE.urdf [--json]` (uscita 0 pulito, 1 avvisi, 2 errore). Provato con modelli generati e casi simulati, non su un catalogo di robot reali.

**Un pannello a parte per questi avvisi, solo con l'interruttore acceso:** un pannello «Validazione fisica» (un dock in scheda con la schermata DOF nella finestra classica, una scheda nel deck `--qtquick`) elenca ogni avviso con la sua gravità (errore, avviso o indizio, decisa dalla regola), regola, elemento, valore, limite e correzione suggerita; si può filtrare per gravità, per regola e per un testo nel nome dell'elemento, ordinare per gravità, regola o elemento, mostra un contatore, ha un pulsante «Ricontrolla» e copia o esporta in JSON le righe mostrate. È di sola lettura e non ha di proposito un pulsante «applica suggerimento» (un suggerimento è una frase con un numero e richiede un giudizio che il controllo non può dare). Con l'interruttore spento il pannello non esiste e l'interfaccia è quella che era senza di esso.

L'esportazione (`urdf/writer.py`) riserializza da zero l'albero corrente in memoria invece di applicare patch al testo XML sorgente originale, così ogni modifica dal vivo - indipendentemente da quale pannello l'abbia fatta - si riflette esattamente una volta, attraverso un unico percorso di codice, sia nell'azione di menu "Export URDF" sia nel payload inviato a un server STUDIO.

Gli elementi per cui il modello non ha un campo (`<transmission>`, `<gazebo>`, il `<dynamics>`, il `<safety_controller>` e il `<calibration>` di un giunto, e il moltiplicatore e lo scostamento di un `<mimic>`) vengono conservati come testo quando si legge un file. Il pulsante **Esporta** apre una finestra che dice quanti elementi di questo tipo ha il file e ha un interruttore, disattivato per impostazione predefinita e di nuovo disattivato a ogni robot caricato, per riscriverli come li aveva il file di origine; quelli che nominano un giunto o un link eliminato non vengono mai riscritti.

### Spazio di Lavoro Agganciabile

Veri pannelli `QDockWidget` - trascina per rendere flottante, trascina indietro per agganciare, unisci in schede, dividi lo spazio di lavoro - lo stesso meccanismo e la stessa logica già applicati dalla finestra principale propria di HYDRA-UMC SUITE: il sistema di docking proprio di Qt fa già esattamente ciò di cui ha bisogno uno spazio di lavoro in stile Photoshop/Fusion-360, e uno scritto a mano lo reinventerebbe soltanto con più bug. Cinque pannelli, disposti con un layout predefinito sensato completamente riorganizzabile in seguito:

- **Source** - inserimento URL GitHub / cartella locale, elenco dei file `.urdf` trovati.
- **DOF** - il verdetto di fattibilità e ogni motivazione dietro di esso.
- **Viewport** - la vista 3D dal vivo, l'albero dei link e gli slider di jog.
- **Properties** - ricolorazione / riscalatura / ricambio-tipo-e-nuovi-limiti per il link selezionato.
- **Upload** - connessione a un server STUDIO, push o pull.

### Andata e Ritorno con il Server

Comunica con il contratto di invio modelli proprio di HYDRA-UMC-SERVER (`POST /api/models/submit`, `GET /api/models`, `GET /api/models/:category/:slug/download` nel `server.ts` proprio di quel progetto, protetto dietro il proprio interruttore **Config > Models > "Accept model submissions"**) usando `urllib.request` della libreria standard - un'altra chiamata HTTP in più non giustificava l'aggiunta di `httpx`/`requests` per un progetto che ha bisogno solo di 4 endpoint, non di una connessione persistente. Ogni chiamata viene eseguita su un `QThread` in background, così un server lento o irraggiungibile non blocca mai l'interfaccia. Questo contratto viveva un tempo all'interno del processo stesso di HYDRA-UMC-STUDIO, prima che quel progetto si dividesse in un frontend puro (STUDIO) più un backend headless separato (HYDRA-UMC-SERVER, vedi **Progetti Correlati** più sotto) - questa app non fissa nessuno dei due nomi nel codice, l'operatore imposta semplicemente i campi host/porta del pannello **Upload** su dove sta girando davvero il backend.

- **Login** - `POST /api/login`; solo un token con ruolo `admin` può effettivamente raggiungere `POST /api/models/submit` lato server, quindi questa app è realmente utilizzabile solo con un account admin, come ogni altra funzionalità di STUDIO riservata agli admin.
- **Push** - riserializza il robot corrente in XML URDF ed encoda in base64 ogni file mesh referenziato dai suoi visual (risolto tramite lo stesso resolver di mesh costruito al momento dell'importazione) in linea nel corpo della richiesta, etichettato con la categoria scelta dall'operatore (rispecchiando le categorie proprie di Config > UI > Module Visibility di STUDIO: Robot 3-6DOF, CNC, Pick & Place, Laser, Vacuum Table, XY Table, Heated Bed, ATC Tools - un URDF non ha un proprio campo che dica a quale di queste appartenga). Una collisione di nome torna indietro come la risposta 409 propria del server; l'operatore decide se reinviare con **Overwrite** spuntato o rinominare, questa app non indovina mai.
- **Pull** - scarica l'URDF + le mesh di un modello già inviato di nuovo in una cartella di lavoro locale e le carica direttamente nell'editor - la metà del ciclo "estrai, modifica, reinvia" proprio dello scopo di questa app, che permette di ritoccare una voce del catalogo esistente senza ripartire dal suo repository sorgente originale.

### Interfaccia Multilingua

Traduzione completa dell'interfaccia in **inglese, spagnolo, italiano, francese, tedesco, cinese semplificato, giapponese e portoghese** (`language/*.lng`), usando esattamente lo stesso meccanismo a file semplice `CHIAVE=Valore` di ogni altro strumento Python di questo ecosistema (URTC Flasher, URTC Tester, HYDRA-UMC SUITE) - non reinventato qui, poiché il meccanismo stesso non porta alcuna logica specifica del progetto. Un cambio di lingua ha effetto dopo un riavvio dell'app invece di ritradurre dal vivo ogni widget già costruito, in linea con la stessa convenzione. `language/` si trova **accanto** all'eseguibile invece di essere incorporata al suo interno tramite `--add-data` di PyInstaller, così un traduttore può modificare o aggiungere un file `.lng` senza una ricompilazione.

### Tema

La barra degli strumenti superiore dello spazio di lavoro agganciabile è un
vero pannello comandi `QToolBar`/`QLabel`/`QToolButton`, non una UI Qt
Quick/QML separata - una versione precedente incorporata tramite
QQuickWidget (stesso motore visivo di HYDRA-UMC-UPDATER e HYDRA-UMC-SUITE)
veniva renderizzata come una barra nera piena senza alcun errore in console
una volta collocata dentro il vero `QDockWidget` di questo `QMainWindow`,
quindi è stata ripristinata a widget semplici; vedi `CHANGELOG.md` per la
storia completa. I pulsanti Source, DOF, Viewport, Properties e Upload
portano soltanto ai dock esistenti; Export e About riutilizzano le azioni
esistenti, ed Export resta disabilitato finché non è stato caricato un
modello. Dopo il caricamento di un URDF (e dopo ogni modifica di proprietà
dal vivo), il suo chip di stato mostra il nome del modello caricato, il
conteggio dei DOF e il verdetto di fattibilità attuale. Non sostituisce
viewport OpenGL, editor, parser o implementazione di caricamento sul server.

Riutilizza alla lettera il file `assets/qss/industrial_dark.qss` proprio di HYDRA-UMC SUITE (stesso percorso relativo, stesso file) invece di progettare un nuovo tema visivo per uno strumento desktop gemello nello stesso ecosistema.

### Pannello comandi visivo (`--qtquick`)

Quel tentativo di incorporazione è una cosa diversa e separata dal vero pannello comandi Qt Quick che questa app ha ora:

~~~
python main.py --qtquick
~~~

Una `ApplicationWindow` QML del tutto autonoma (`qt_editor_urdf.py` + `assets/qml/EditorDeck.qml`), mai incorporata dentro il `QMainWindow` classico - lo stesso schema già collaudato usato da HYDRA-UMC-OS-REBUILDER, HYDRA-UMC-UPDATER, URTC-TESTER, URTC-FLASHER e HYDRA-UMC-SUITE, avviata accanto al punto di ingresso classico senza sostituirlo. Riproduce fedelmente la reale disposizione dello spazio di lavoro agganciabile classico (Source e DOF a schede a sinistra, Viewport e Properties affiancati, Upload in basso su tutta la larghezza) e tutte le funzioni reali dei suoi 5 pannelli - caricamento da GitHub/galleria/cartella locale, validazione DOF dal vivo, un'anteprima 3D con orbit/pan/zoom con albero dei link cliccabile e slider di jog per ogni giunto, modifica di colore/scala/limiti dei giunti/massa e inerzia, e il ciclo reale di connessione/invio/prelievo con il server STUDIO - tramite lo stesso `EditorController`, senza una seconda implementazione di nulla di tutto ciò. L'anteprima 3D riutilizza il vero codice di rendering del viewport classico (`UrdfGLRenderer` di `render/viewport.py`) tramite un `OffscreenUrdfRenderer` dedicato, lo stesso reale approccio `QOpenGLContext`/`QOffscreenSurface`/framebuffer già usato dal pannello Viewport Qt Quick di HYDRA-UMC-SUITE, inviato a QML tramite un `QQuickImageProvider`.
* ✅ **Insieme comune di URDF di riferimento (test):** `tests/golden/` contiene sei piccoli robot e, per ciascuno, dove deve finire ogni sistema di giunto, calcolato con un riferimento in matematica semplice (`tools/make_golden_urdf.py`, senza numpy né codice dell'editor). Gli stessi file sono conservati byte per byte in HYDRA-UMC-EDITOR-STL e HYDRA-UMC-PHYSICS-REPLICA e vengono verificati anche lì, così i tre leggono `origin`, `rpy`, `axis` e i tipi di giunto allo stesso modo; `tools/golden_sync.py --check` elenca le copie che differiscono. *(implementato, testato nei tre repository)*
* ✅ **Controllo delle licenze prima dell'invio, e `--open` (spento per impostazione predefinita):** con `push_license_gate` su `warn` o `block` in `hydra_editor_urdf_config.json`, un invio al server guarda i file di licenza accanto a ogni mesh. `block` rifiuta l'invio finché una mesh non ha un file LICENSE, COPYING, NOTICE o ATTRIBUTION (`push_license_require_file`, vero per impostazione predefinita) o porta una licenza di `push_license_blocked` (`CC-BY-NC` per impostazione predefinita); con `warn` o `block` l'attribuzione delle mesh viaggia come commento all'inizio dell'URDF che il server conserva. `main.py --open FILE.urdf` apre un modello all'avvio della finestra (lo usa l'editor STL). *(implementato, testato; la licenza è dedotta da frasi note e non è una consulenza legale)*

## 🔒 Sicurezza e protezione

| Minaccia | Difesa | Dove |
|---|---|---|
| Un percorso di mesh che esce dalla cartella | Un `<mesh filename>` viene risolto solo in un file `.stl`, `.obj` o `.dae` dentro la cartella aperta, quella dell'URDF o una aggiunta con «Individua mesh mancanti»; `..`, i percorsi assoluti e gli URI `file://` che portano altrove vengono ignorati, e solo quei file vengono mai caricati | `source/scan.py`, `render/mesh.py` |
| Una mesh o un file URDF rotto, vuoto o ostile | Le mesh vuote, troncate o malformate vengono segnalate come non caricate invece di fermare il visualizzatore; i file che non sono UTF-8 o sono binari, il testo malformato e un ciclo nell'albero dei link vengono rifiutati con un messaggio; una mesh più grande di 5 unità viene riscalata una volta come millimetri | `render/mesh.py`, `urdf/parser.py`, `tests/test_edge_cases.py` |
| Un download da GitHub che si blocca o che non è GitHub | Si scaricano solo indirizzi riconosciuti dal modello di URL GitHub, come zipball con un limite di 20 s per richiesta e senza chiamare `git`; vale il limite di GitHub di 60 richieste all'ora per indirizzo | `source/github_fetcher.py` |
| Un robot che STUDIO non può eseguire, o un modello salvato con valori impossibili | Il controllo di fattibilità accetta da 3 a 6 gradi di libertà e rifiuta giunti flottanti e planari, orfani e alberi disconnessi o con più genitori; prima del salvataggio si esegue un controllo (limiti dei giunti, masse) e l'esportazione conserva un backup | `urdf/dof.py`, `urdf/save_check.py` |
| Inviare un modello a un server che non lo ha chiesto | Decide il server: deve avere «Accetta invii di modelli» attivo (Config > Modelli) e l'account deve essere amministratore; ogni chiamata ha un limite di 15 s e gira in un thread in background; un nome già esistente viene rifiutato finché non si spunta Sovrascrivi | `server/client.py` |

**Cosa non fa mai:** connettersi a un robot, muoverne uno, né dare a chi usa un URDF esportato alcuna garanzia su di esso. Chi usa il file deve verificarlo da sé.

## 🔌 Interfacce

| Topic o rotta | Cosa porta |
|---|---|
| URDF file or folder / GitHub address | ciò che si apre: una cartella su disco, o un repository GitHub pubblico scaricato come zip; i file `.xacro` vengono rifiutati con una spiegazione e le mesh `.dae` sono indicate come non supportate |
| URDF export | l'intero albero viene riscritto dal modello da `urdf/writer.py`, così ogni modifica compare esattamente una volta nel file; il file sovrascritto viene prima salvato in backup |
| `POST /api/login` | accede; solo un token `admin` raggiunge la rotta di invio, e il client si adatta a un server che chiede l'accesso anche per elencare i modelli |
| `POST /api/models/submit`, `GET /api/models`, `GET /api/models/:category/:slug/download` | invia l'URDF con le mesh incluse, elenca il catalogo e riporta un modello inviato in una cartella di lavoro locale |

## ⚙️ Configurazione

C'è un piccolo file di configurazione e le dipendenze fissate; dall'ambiente non si legge altro.

| Variabile | Predefinito | Cosa imposta |
|---|---|---|
| `hydra_editor_urdf_config.json` | `{"language": ...}` | la lingua della finestra, uno degli otto file `.lng` in `language/`; il file sta accanto al programma |
| `requirements.txt` | fissato | numpy 2.5.2, numpy-stl 4.0.0, PyOpenGL 3.1.10 e PySide6 6.11.1 |
| `MIN_SUPPORTED_DOF`, `MAX_SUPPORTED_DOF` | 3, 6 | i gradi di libertà che STUDIO può eseguire, in `urdf/dof.py`; cambiali lì se STUDIO cambia |

## 🚀 Avvio rapido

Richiede Python 3.12 o successivo e un driver grafico con OpenGL 3.3. I pacchetti sono fissati in `requirements.txt` e non serve `git`: le sorgenti GitHub si scaricano come zip.

```bash
pip install -r requirements.txt  # installs PySide6, PyOpenGL, numpy and numpy-stl at the pinned versions
python main.py                   # starts the editor (run.bat or run.sh do the same inside a .venv when there is one)
python main.py --qtquick         # the separate Qt Quick command deck
python -m pytest tests -q        # runs the tests (pip install -r requirements-dev.txt first)
```

### Requisiti
- [Python](https://www.python.org/) 3.12 o superiore
- pip

### Installazione

```bash
pip install -r requirements.txt
```

Questo installa l'insieme di dipendenze con versioni fissate: **PySide6** (interfaccia Qt6), **PyOpenGL** (rendering del viewport 3D), **numpy** / **numpy-stl** (matematica delle mesh e caricamento STL). Non è richiesta alcuna installazione di `git` - il percorso di caricamento sorgenti da GitHub scarica un semplice zipball via HTTPS.

### Modalità di Sviluppo

```bash
python main.py
```

Oppure usa lo script di comodo - `run.bat` (Windows) / `run.sh` (Linux/Mac), che attiva `.venv` se presente accanto e inoltra gli argomenti a `main.py`; nessuno dei due chiude la finestra del terminale da solo con un doppio clic.

Si avvia massimizzata (non un vero fullscreen a livello di sistema operativo, quindi la barra del titolo e i controlli nativi della finestra restano visibili) - premi **F11** per attivare/disattivare il vero fullscreen senza bordi.

## 🧪 Test

775 test automatici si eseguono con `python -m pytest tests -q`. Non richiedono hardware né nulla al di fuori di questa macchina.

La CI esegue `HYDRA_UMC_CI=1 python tools/ci_validate.py`, che controlla il manifesto, i documenti, gli otto README e le immagini.

### Test Automatizzati

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

Nota: la logica pura di questa app (parsing/esportazione URDF, validazione di fattibilità DOF, cinematica diretta, stima dell'inerzia, risoluzione dei riferimenti alle mesh, recupero da GitHub, i18n) non aveva alcuna copertura di test automatizzati. Corretto: 775 test reali distribuiti su 38 moduli di test, tutti tranne pochi evitano PySide6/PyOpenGL (quei pochi aprono senza schermo la schermata DOF e il pannello di validazione fisica e vengono saltati dove Qt non può avviarsi) - `requirements-dev.txt` installa solo ciò di cui `tests/` ha davvero bisogno (`numpy` + `pytest`), quindi la suite viene eseguita senza display né plugin di piattaforma Qt. Diversi test sono regressioni esplicite per bug già trovati e corretti in precedenza e documentati direttamente nel codice sorgente (la protezione contro il ciclo infinito su un vero ciclo di `render/kinematics.py`, il gating `had_scheme` di `source/scan.py`, il controllo della massa negativa di `urdf/dof.py`) - una modifica futura non può reintrodurre silenziosamente nessuno di essi senza far fallire un test. La CI (`.github/workflows/ci.yml`) esegue lo stesso comando ad ogni push.

## 🏗️ Compilazione e rilascio

### Build di Produzione

Compila un eseguibile standalone (non serve alcuna installazione di Python per eseguirlo) tramite PyInstaller:

- **Windows:** esegui `build_exe.bat` → produce `dist\HYDRA-UMC_EDITOR-URDF.exe`
- **Linux:** esegui `./build_exe.sh` (`chmod +x build_exe.sh` una volta, prima) → produce `dist/HYDRA-UMC_EDITOR-URDF`

Entrambi gli script creano il proprio `.venv`, installano `requirements.txt` più `pyinstaller`, ripuliscono ogni precedente `build`/`dist`, compilano e infine copiano `README.md`, `LICENSE`, e l'intera cartella `language/` accanto al binario risultante (`language/` deliberatamente **non** viene incorporata dentro l'eseguibile tramite `--add-data`, così un file `.lng` può essere modificato o aggiunto in seguito senza ricompilazione).

**Versionamento:** la versione dell'app (`hydra_editor_urdf/__version__`, mostrata nella finestra di dialogo Guida → Informazioni) segue `MAJOR.MINOR.PATCH`. Compilare con `build_exe.bat`/`build_exe.sh` non la cambia mai; `python tools/hydra_project_tool.py bump` esegue `bump_version.py`, che applica un bump in stile contachilometri: `PATCH` sale di 1; quando `PATCH` supererebbe 9 torna a 0 e sale `MINOR` invece (es. `0.0.9` → `0.1.0`). `MAJOR` non viene mai toccato automaticamente - resta una decisione deliberata e manuale. Vedi `CHANGELOG.md` per la cronologia delle versioni.

Se preferisci eseguire i passi equivalenti a mano invece che tramite lo script - utile per adattare la build a una piattaforma non coperta dagli script, o per fare debug di un flag di PyInstaller - il processo manuale è:

```bash
# 1. Crea e attiva un ambiente virtuale
python -m venv .venv
# Windows: .venv\Scripts\activate.bat   |   Linux/Mac: source .venv/bin/activate

# 2. Installa le dipendenze + PyInstaller
pip install -r requirements.txt
pip install pyinstaller

# 3. Individua la cartella di installazione propria di PySide6 (i suoi plugin Qt vivono sotto di essa)
python -c "import PySide6, os; print(os.path.dirname(PySide6.__file__))"
# -> $PYSIDE_DIR qui sotto

# 4. Compila - solo 4 sottocartelle di plugin Qt vengono incluse esplicitamente (platforms/
#    styles/imageformats/iconengines), NON --collect-all PySide6, che altrimenti
#    trascinerebbe dentro Qt6WebEngineCore.dll e altri pezzi da centinaia di MB
#    che questa app non usa mai. L'analizzatore di dipendenze proprio di PyInstaller trova
#    le vere DLL Qt6Core/Gui/Widgets/OpenGL seguendo il vero grafo di import di main.py -
#    solo le cartelle dei plugin devono essere aggiunte a mano.
#
#    Windows (i plugin vivono direttamente sotto PySide6/plugins/):
pyinstaller --onefile --windowed --noconfirm --name "HYDRA-UMC_EDITOR-URDF" \
    --add-data "assets;assets" \
    --add-data "%PYSIDE_DIR%\plugins\platforms;PySide6\plugins\platforms" \
    --add-data "%PYSIDE_DIR%\plugins\styles;PySide6\plugins\styles" \
    --add-data "%PYSIDE_DIR%\plugins\imageformats;PySide6\plugins\imageformats" \
    --add-data "%PYSIDE_DIR%\plugins\iconengines;PySide6\plugins\iconengines" \
    --hidden-import PySide6.QtOpenGL --hidden-import PySide6.QtOpenGLWidgets \
    --hidden-import OpenGL.platform.win32 \
    main.py

#    Linux (i plugin vivono invece sotto PySide6/Qt/plugins/ - un layout
#    diverso rispetto a Windows, confermato leggendo l'hook runtime proprio di PyInstaller
#    pyi_rth_pyside6.py):
pyinstaller --onefile --noconfirm --name "HYDRA-UMC_EDITOR-URDF" \
    --add-data "assets:assets" \
    --add-data "$PYSIDE_DIR/Qt/plugins/platforms:PySide6/Qt/plugins/platforms" \
    --add-data "$PYSIDE_DIR/Qt/plugins/styles:PySide6/Qt/plugins/styles" \
    --add-data "$PYSIDE_DIR/Qt/plugins/imageformats:PySide6/Qt/plugins/imageformats" \
    --add-data "$PYSIDE_DIR/Qt/plugins/iconengines:PySide6/Qt/plugins/iconengines" \
    --hidden-import PySide6.QtOpenGL --hidden-import PySide6.QtOpenGLWidgets \
    main.py

# 5. Copia i file che devono stare ACCANTO al binario, non al suo interno
cp README.md LICENSE dist/
cp -r language dist/language
```

Su Linux, eseguire il binario compilato richiede la presenza del runtime OpenGL proprio del sistema (`libGL.so.1` - es. `libgl1` su Debian/Ubuntu, `mesa-libGL` su Fedora, `libglvnd` su Arch) più `libxkbcommon-x11-0`/`xcb-util-cursor` per il plugin di piattaforma XCB proprio di Qt; `build_exe.sh` controlla la presenza di `libGL.so.1` in anticipo e stampa il comando di installazione corretto per ogni distro se manca, invece di fallire nel profondo di un'esecuzione di PyInstaller.

## 🩺 Risoluzione dei problemi

| Vedi | Perché | Fai |
|---|---|---|
| Un errore che nomina xacro, o un link che manca nel visualizzatore | Il file usa macro `<xacro:...>`, che non vengono espanse, o il link punta a una mesh `.dae`, che non viene caricata | Espandi prima lo xacro con lo strumento ROS `xacro` ed esporta le mesh come `.stl` o `.obj` |
| Link senza mesh dopo aver aperto un repository | I percorsi delle mesh non si risolvono nella cartella aperta, oppure le mesh sono vuote o malformate | Usa «Individua mesh mancanti» per aggiungere la cartella che le contiene |
| Il pannello DOF dice che il robot non è fattibile | Il robot ha meno di 3 o più di 6 gradi di libertà, un giunto flottante o planare, un link orfano, o un albero disconnesso o con più genitori | Leggi i motivi elencati sotto il verdetto e modifica tipi e limiti dei giunti nel pannello Proprietà |
| L'invio viene rifiutato: un 409, un 401 o «gli invii non sono accettati» | Il nome esiste già (409), l'account non è amministratore o la sessione è sparita (401), o il server ha disattivato Accetta invii di modelli | Spunta Sovrascrivi per sostituire, accedi come amministratore o attiva gli invii in Config > Modelli del server |

## 📂 Struttura del repository

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-EDITOR-URDF" width="100%">
</p>

<details>
<summary>Versione testuale dell'albero</summary>

```text
HYDRA-UMC-EDITOR-URDF/
├── hydra_editor_urdf/
│   ├── __init__.py                  __version__ - unica fonte di verità, letta dalla finestra Informazioni e riscritta da bump_version.py
│   ├── app.py                       EditorController - unico proprietario di "cosa è caricato", segnali Qt ascoltati da ogni pannello
│   ├── models.py                    Albero oggetti URDF sviluppato in casa (Robot/Link/Joint/Visual/Geometry/Material/...)
│   ├── gallery.py                   Elenco iniziale di repository pubblici reali e verificati di descrizioni robot
│   ├── inertia_calc.py              Formule chiuse del momento d'inerzia per le geometrie primitive
│   ├── i18n.py                      Loader di language/*.lng, persistenza configurazione - portato dal proprio i18n.py di HYDRA-UMC-SUITE
│   ├── urdf/                        parser, writer, DOF e controllo al salvataggio
│   ├── render/                      mesh, cinematica diretta, vista OpenGL
│   ├── source/                      download da GitHub e cartelle locali
│   ├── server/                      il client di HYDRA-UMC-SERVER
│   └── ui/                          finestra, pannelli, dialoghi e tema
├── assets/                          icona, tema scuro e il pannello Qt Quick
├── images/                          Banner e schermate del README
├── language/                        english/spanish/italian/french/german/japanese/chinese/portuguese.lng - si trova accanto all'exe, non incorporato
├── docs/                            documenti del progetto
├── tests/                           Vera suite pytest (355 test) - solo logica pura, nessun import di PySide6 qui
├── tools/                           strumenti del progetto e controlli della CI
├── .github/                         workflow di CI e modelli di segnalazione
├── main.py                          Punto di ingresso - QApplication, tema, avvio massimizzato, toggle fullscreen F11; --qtquick passa al pannello sotto
├── qt_editor_urdf.py                Front end Qt Quick - pannello comandi `--qtquick` autonomo, collega l'EditorController invariato a QML
├── run.bat / run.sh                 Script di comodo - attiva .venv se presente, esegue main.py, non si chiude da solo
├── requirements.txt                 PySide6, PyOpenGL, numpy-stl, numpy (con versioni fissate)
├── requirements-dev.txt             Solo numpy + pytest - cio di cui tests/ ha davvero bisogno, senza PySide6
├── build_exe.bat / build_exe.sh     Script di build per eseguibile standalone Windows/Linux (PyInstaller) - esegue prima il bump della versione
├── build-test.bat / build-test.sh   Controllo build/compilazione senza incremento di versione
├── HYDRA-UMC_EDITOR-URDF.spec       Spec PyInstaller usata da build_exe.bat/.sh
├── bump_version.py                  Incremento di versione stile contachilometri (eseguito solo dal comando `bump` esplicito)
├── bump_manifest_version.py         Sincronizza la versione di hydra-umc.project.json con quella nativa (--sync)
├── CHANGELOG.md                     Cronologia delle versioni
├── LICENSE                          GPL-3.0-or-later
├── hydra-umc.project.json           manifesto: versione, maturità, famiglia
└── test.sh                          controllo di build senza modifiche
```

</details>

## 🗺️ Roadmap e limiti noti

Le macro xacro non vengono espanse e le mesh COLLADA (`.dae`) non vengono caricate; entrambe danno un errore chiaro. Un robot deve rientrare in 3-6 gradi di libertà per essere accettato da STUDIO. Il viaggio di andata e ritorno con il server è stato provato solo su un server di prova locale, non su un vero HYDRA-UMC-SERVER. Il pannello comandi Qt Quick è una finestra `--qtquick` separata e non fa parte dello spazio di lavoro ancorabile.

## 🌍 Lingue

Questo README e i documenti del repository esistono in otto lingue: inglese, spagnolo, tedesco, francese, italiano, giapponese, cinese e portoghese (Portogallo). Sono scritti insieme e la CI verifica che gli otto file abbiano le stesse sezioni e gli stessi link.

## 🔗 Progetti correlati

Questo progetto fa parte dell'ecosistema robotico HYDRA-UMC dello stesso autore (JuanenRac / Electro Hobby 3D). Utile da conoscere, poiché una richiesta potrebbe in realtà riguardare uno di questi invece di questo repository.

**Progetto Padre**
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — il catalogo di modelli che questo editor esiste per popolare; il risultato finito viene inviato direttamente a un server STUDIO in esecuzione tramite `POST /api/models/submit`.

**Direttamente Correlati**
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — editor desktop gemello per la geometria STL grezza dello stesso catalogo di modelli, invece del lato URDF/cinematica che modifica questo strumento.
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — possiede il vero endpoint `POST /api/models/submit` a cui questo editor invia i modelli finiti.
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — consuma i modelli URDF creati qui per guidare la propria simulazione fisica.
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — consuma i modelli URDF creati qui per guidare la propria simulazione fisica.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — genera dati di addestramento a partire dai modelli creati qui.

**Anche Parte dell'Ecosistema**

*Nucleo Hardware e Piattaforma*
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — livello prodotto riproducibile su Raspberry Pi OS per il CM5: agente in sola lettura, config/profili validati, provisioning WiFi al primo contatto.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — il contratto JSON-Schema condiviso e la barriera software di controllo dei job contro cui ogni bridge valida i propri comandi (non è una funzione di sicurezza certificata).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — registro dichiarativo e validatore di manifesti adattatore per connettori di macchine esterne; estende la propria idea di contratto dell'SDK alle macchine esterne senza sostituire i progetti di gateway industriale.

*Backend e Client Principali*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — il progetto della scheda madre del braccio robotico: host NVIDIA Jetson Orin NX + STM32H757 dual-core (la CM5 resta il banco pilota), pensato per coordinare fino a 8 bracci utensile via CAN-OTA/SPI-OTA (firmware in fase iniziale; nessuna scheda assemblata per ora).
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — centro di comando sciame desktop (PySide6) per più server contemporaneamente.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — app di controllo Android nativa con login biometrico e compagno Wear OS abbinato.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — app di controllo iOS/iPadOS (SwiftUI) con sincronizzazione WebSocket in tempo reale.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — interfaccia touch nativa per il touchscreen DSI da 7" integrato sulla stessa CM5.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — barriera di coordinamento per flotte AGV/AMR tramite un publisher MQTT VDA 5050 (testato solo contro una flotta emulata).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — coordinatore ad alto livello per celle CNC con accesso a stato/byte di controllo GRBL (testato solo contro un emulatore).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — barriera di coordinamento per droidi con zampe/umanoidi, con un mittente di comandi per Boston Dynamics Spot (testato solo contro un emulatore).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — coordinatore per celle laser che legge 3 segnali GPIO di chiave/involucro/interblocco (testato solo contro un chip simulato; non può armare né far partire un laser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — coordinatore sicuro di alto livello del flusso schede per il pick-and-place OpenPnP.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — confine di coordinamento sicuro per stampanti 3D Moonraker/Klipper, con comandi di lavoro realmente controllati.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordinatore con un trasporto ROS 2 rclpy importato in modo lazy (non ancora eseguito contro un'installazione ROS 2).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — barriera di coordinamento per UAV dotati di fotocamera, con un mittente di comandi MAVLink (testato solo contro un emulatore).

*Piattaforma Strumenti URTC*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware per la scheda fisica Universal Robot Tool Controller, 25+ profili utensile su bus CAN.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — strumento desktop con GUI per flashare schede URTC, CAN-OTA più SWD/JTAG a chip completo.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — strumento desktop di diagnostica bus CAN in tempo reale per schede URTC, un pannello per profilo utensile.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — alternativa via browser a URTC-TESTER tramite la Web Serial API, senza installazione locale.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — gateway davanti al bus CAN di URTC: elenco di identificatori consentiti, limite di frequenza e chiave di sessione; software provato su computer, non ancora su un bus reale.

*Nodo Vision AI (Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — hub di integrazione per la pipeline di visione Hailo-8, con un vero controllo di prontezza hardware per stadio.
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — registro reale di modelli compilati con verifica sicura di architettura/checksum Hailo.
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — generatore reale di pipeline GStreamer + configurazione MediaMTX con un vero confine di integrazione HailoRT.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — legge di correzione Position-Based Visual Servoing con autorizzazione condizionata allo stato di zona; ancora nessuna stima di posa da telecamera.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — vero controllo di violazione zona e richiesta di arresto di emergenza, con obbligo di calibrazione aggiornata.

*Nodo Cognitivo AI (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — hub di integrazione per la pipeline cognitiva Hailo-10 (orchestrazione LLM/VLA/voce).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — vera codifica/decodifica di token d'azione e generazione di traiettoria per un modello Vision-Language-Action.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — vero front-end vocale (VAD + parser di intenti) con un relay al Watch limitato e soggetto a conferma.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — vera scomposizione di task basata su regole e recupero semantico degli errori sui codici di errore dell'MCU.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — vera ricerca documentale TF-IDF solo stdlib sulla documentazione Markdown propria di questo ecosistema.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — tecnico di manutenzione IA locale e con cancelli di policy per l'ecosistema stesso - osserva, diagnostica e propone correzioni; i due livelli di rischio più alti non sono deliberatamente ancora implementati.

*Orchestrazione e Sciame*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — hub di integrazione con un vero contratto di health-report gRPC/Protobuf e macchina a stati di missione.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — vera coda di lavori basata su priorità con deduplicazione, su una vera API HTTP.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — vero watchdog di salute flotta basato su gRPC con retry/backoff e rilevamento di identità non corrispondente.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — vero pianificatore di percorso 3D basato su RRT con validazione reale di collisione ostacolo/spazio di lavoro.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — vera sincronizzazione di stato CRDT LWW-Element-Map, testata a proprietà per la convergenza multi-cella.

*Gemello Digitale e Simulazione*
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — router hardware-in-the-loop con un interblocco software di collisione tra simulazione e hardware reale (testato senza hardware reale).

*Dati e Analytics*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — vero archivio di serie temporali su sqlite3 con una vera API HTTP di ingest/query.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — vero rilevatore di anomalie con FFT + baseline statistica con monitoraggio della deriva.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — vero calcolo OEE/disponibilità sullo storico DATALAKE, con esportazione CSV riproducibile.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — vera pipeline di ingest CAN/WebSocket verso DATALAKE, con deduplicazione per sequenza.

*Gateway Industriale*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — hub di integrazione che inoltra verso protocolli industriali, con un vero livello di allowlist comandi/backpressure.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — vero address space OPC-UA, verificato con una vera sessione client di protocollo binario.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — vero broker MQTT con autenticazione opzionale per client e ACL sui topic.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — veri endpoint XML `/probe` e `/current` MTConnect con output in modalità degradata.

*Strumenti Complementari e Operazioni dell'Ecosistema*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — pannelli Smart Summaries e Anomaly Highlighting su DATALAKE/ANOMALY-DETECTOR, con un fallback statistico onesto.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — CLI di flotta con un vero contratto di exit-code stabile, un genuino client live della propria API di HYDRA-UMC-SERVER.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — app companion WearOS con schemi di avviso aptico e un relay vocale verso il telefono abbinato (non ancora eseguita su un orologio fisico).
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware per un rack di montaggio schede con vera decodifica ID utensile e logica di pre-riscaldamento Smart Idle.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware più un vero compagno di visione Python per una testa di ispezione termica/RGB.
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — strumento amministrativo desktop che scopre, clona e aggiorna ogni repository di questo ecosistema.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — strumento desktop Windows/Linux che costruisce un'immagine della CM5 pronta da scrivere, precaricata con le versioni più aggiornate dell'ecosistema, con configurazione di primo avvio Wi-Fi/utente/SSH in stile Raspberry Pi Imager.
- **[HYDRA-UMC-OPS-AGENT](https://github.com/JuanenRac/HYDRA-UMC-OPS-AGENT)** — coordinatore di incidenti di manutenzione: un ruolo edge a basso privilegio raccoglie uno snapshot di inventario/salute sanificato, un ruolo control-plane lo rende in sola lettura e chiede a un provider di IA di suggerire una diagnosi - non applica mai una patch né distribuisce nulla.
- **[HYDRA-UMC-DEV-SERVER](https://github.com/JuanenRac/HYDRA-UMC-DEV-SERVER)** — host di sviluppo riproducibile (Raspberry Pi 5 / CM5) che conserva il codice sorgente dell'ecosistema ed esegue attività delimitate di build/test tramite una coda durevole; un ruolo di sviluppo dedicato, esplicitamente distinto da un CM5 operativo.

## 📚 Documentazione

Dove leggere di più:

* [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md) - ogni file sorgente dell'editor con una riga su ciò che fa
* [docs/LICENSING.md](docs/LICENSING.md) - come sono concessi in licenza il codice, i documenti e le mesh
* **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** — la forma interna dell'editor: perché parsing, validazione di fattibilità, risoluzione delle mesh e anteprima 3D sono percorsi separati, e cosa questa app deliberatamente **non** fa (connettersi a un robot, caricare un URDF o comandare un movimento di propria iniziativa).
* **[docs/BUILD_AND_RUN.md](docs/BUILD_AND_RUN.md)** — il percorso di validazione non distruttivo `build-test.bat`/`.sh` rispetto a un vero pacchetto `build_exe.bat`/`.sh`, e cosa è realmente oggi il pannello comandi (`QToolBar`, non Qt Quick/QML - vedi la sezione **Tema** sopra).
* **[docs/INTEGRATION_CONTRACT.md](docs/INTEGRATION_CONTRACT.md)** — ciò che un consumatore a valle di un file URDF esportato deve validare da solo; questo progetto non fornisce alcun endpoint di rete o autorità di controllo hardware propria.
* [Base di sicurezza dell'ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Modello delle minacce dell'ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Registro delle modifiche di questo repository](CHANGELOG.md)
* [Licenza di questo repository](LICENSE.md)

## 🤝 Contribuire e comunità

* Prima di una pull request esegui `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (oppure `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`): deve stampare `CI_VALIDATION=PASS`. Non eseguire `build.sh` né `build.bat` per questa verifica; compilare non è verificare.
* I otto README sono scritti da un'unica fonte in HYDRA-UMC-DOCS; non modificarli a mano. Cambia la fonte e riscrivili con `tools/make_readmes.py`.
* Non affermare in un README ciò che non è stato eseguito: scrivi «simulato» o «non provato su hardware» quando è la verità.
* Vedi [CONTRIBUTING.md](CONTRIBUTING.md), il [codice di condotta](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) e [SUPPORT.md](SUPPORT.md).

## 👤 AUTORE

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENZA

GPL-3.0-or-later - [LICENSE](LICENSE).
