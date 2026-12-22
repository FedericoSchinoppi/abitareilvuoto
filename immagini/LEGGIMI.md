# Immagini: cosa c'è e dove si vede

Spostando o rinominando un'immagine va aggiornato anche il nome nel codice.

## sito/
Icone di `index.html`: `menu`, `freccia-avanti` (torna alle sezioni), `cta-esperienza` (freccia del bottone "Inizia l'esperienza", usata anche nel gioco).

`anteprime/`: le immagini che compaiono sui quattro pannelli. Sono catture: se una sezione cambia molto, vanno rifatte.

## gioco/personaggi/
- `ritratto-…` (SVG): i busti nelle schede in basso, nell'inventario e, per Paolo e Nicola, nei dialoghi delle missioni.
- `sagoma-paolo`, `sagoma-nicola`: il profilo pieno dietro al busto nei dialoghi (ombra quando parla, bianco quando ascolta).
- `pin-…`: i tondi sulla mappa. Blu di norma; `-rosso` quando il personaggio chiama o la sua storia è finita.

## gioco/interfaccia/
| File | Dove si vede |
|---|---|
| `punta-su`, `-giu`, `-destra`, `-sinistra` | Triangolini dei box notifica, nel gioco e nel sito |
| `ic-cronaca`, `ic-scelta` | Tondo dei box: notizia o scelta |
| `dato-investimento` | Vecchio box giallo del piano Garibaldi: è ancora nel codice ma non compare più |
| `tl-play`, `tl-pause` | Tasti della linea del tempo |
| `cmd-x-grigio`, `cmd-x-rosso` | X per chiudere: nel gioco, nel sito |
| `entra` | Freccia del tasto "Entra" |
| `lucchetto` | Avvisi "ancora bloccato" |
| `cursore-freccia`, `-mano`, `-presa` | I cursori del mouse in tutto il sito (gioco, index, mappa, forum, inventario; fuori dal gioco li mette `sorgenti/cursori.py`): normale, sopra ciò che si clicca, sopra ciò che si trascina |
| `fuori-punta` | Indicatore di un personaggio fuori dallo schermo |
| `stelle-grigie` | Finestra "Nuova missione" |
| `perso`, `presto` | Vecchi disegni dell'inventario (documento perso / non ancora disponibile): non si usano più, al loro posto ci sono quelli in `inventario/vuoti/` |

## gioco/inventario/
- `foto-cantiere`, `foto-laboratorio`, `foto-trattoria`, `giornale-corriere`, `giornale-melting`, `doc-mappa`: le miniature dei documenti.
- `foto-grande`, `foto-parco`, `articolo-melting`: documenti a piena grandezza.
- `disegno-parco`: il disegno che si strofina per scoprire `foto-parco`.
- `slot`, `slot-vuoto`, `doc-bloccato`: caselle piena, vuota, bloccata.
- `folder`, `apri-nero`: icona dell'inventario e tasto "apri la fonte".
- `vuoti/`: disegni degli stati vuoti dell'inventario. `seleziona` = nessuna fonte scelta; `lente-…` = "Perso qualcosa?" (fonte da raccogliere in uno scenario); `orologio-…` = "Ancora troppo presto!". Il disegno cambia col tipo di fonte: `attori`, `audio`, `giornale`, `testimonianze`, `documenti` (anche web, video e foto).

## gioco/documenti/
I documenti che si raccolgono durante il gioco.
- `terra-foto`: la foto da cliccare negli scenari dei personaggi.
- `bv-…`: le miniature delle fonti di Nicola nell'inventario, dal Figma "fonti bosco verticale" (2773:15867), ridotte a 460 px di larghezza. `min-bam` è la tessera BAM (attore). Le vecchie `min-…` e `terra-video` sono in `../Old/inventario-nicola-20dic-prima/`.
- `doc-terra`, `doc-lettera`, `lettera-grande`: la lettera nella scena di Paolo, a terra, in miniatura, aperta.
- `folder-aperta`, `freccia-rimando`: cartella che riceve il documento e freccia per andare a raccoglierlo.

## gioco/scena-personaggio/
La scena che si apre entrando da un personaggio fuori dalle missioni: `stecca` (sfondo di Paolo prima della sua missione; dopo la missione, dal 21/12/2026, `stecca-dopo`: il nuovo edificio, disegno dato dall'utente ridotto a 1920 × 1280), `paolo-in-piedi`, `foto`, `ombra`, `fumetto` e `fumetto-ombra`, più le icone `lucchetto` e `chiudi`, usate anche altrove.

I luoghi degli altri personaggi, in due versioni: `-prima` e `-dopo` la loro missione.
- `luca-in-piedi`, `silvia-in-piedi`, `giovanna-in-piedi`: le figure intere negli scenari passivi (dal 20/12/2026), prese da `__IN PIEDI` e riportate al formato di `missione-nicola/nicola-fronte` (439×700, corpo alto 640 px) così valgono le stesse regole per gambe, ombra e fumetto.
Dal 20/12/2026 sono i disegni nuovi del Figma "scenari da modificare" (2780:15882), larghi 1920 px; le versioni di prima sono in `../Old/nicola-inv-scenari-20dic-prima/immagini/`.
- `bosco-…`: Nicola. Cambia quando la sua missione è finita.
- `gae-…`: Luca. La missione non c'è ancora: cambia a dicembre 2012.
- `corso-…`: Silvia. La missione non c'è ancora: cambia a giugno 2023.

## gioco/missione-paolo/
La missione alla Stecca, aprile 2007.
- Sfondi: `intro-sfondo`, `strada` (fuori), `rovine` (dentro), `video-sfondo`.
- Ultima interazione: `laboratorio` (la stanza di Paolo) e `tavolo` (gli oggetti da cui ne sceglie tre). I contorni degli oggetti sono nel codice, misurati su `tavolo`: se l'immagine cambia vanno rifatti (misurati sull'originale 2304 × 1728; dal 18/12 il file è ridotto a 1920 × 1440 per alleggerire, i contorni restano validi perché l'svg lo scala; originali in ../Old/edifici-blu-prima-2026-12-18).
- `missione-paolo/oggetti/`: i dieci oggetti del tavolo ritagliati da `tavolo.jpg` (PNG con trasparenza, generati il 18/12/2026). Nel gioco sono immagini separate per non ridipingere la foto intera quando un oggetto si solleva. Se `tavolo.jpg` cambia vanno rifatti, e va aggiornato il riquadro BOX nel TAVOLO di build-game.py.
- Figure intere: `figura-a`, `-b`, `-c`, `-d`. `figura-d` (Volontario) serve anche, ingrandita e tagliata, come busto nel suo dialogo. L'Ex artigiano nel dialogo usa `dialoghi/artigiano.png` (dal 20/12/2026: disegno dato dall'utente, ritagliato su sfondo trasparente; l'ombra nera è la stessa immagine scurita dal CSS).
- Documenti: `lettera-masseroli`, `manifesto-citta-moda`.
- `video-1`, `-2`, `-3`: le foto del filmato finale. Se si aggiunge un file `video.mp4` in questa cartella, parte quello al loro posto.
- `ombra-alto`, `ombra-basso`, `avanti`: sfumature ai bordi e freccia, usate in tutte le missioni.
- `dialoghi/`: primi piani di Armido e Francesco, le loro `-sagoma` e gli sfondi. Paolo è in `personaggi/`.

## gioco/missione-nicola/
La missione al Bosco Verticale, dicembre 2018.
- Sfondi: `intro-sfondo`, `strada-a`, `strada-a2`, `volantino-sfondo`, `atrio`, `reception`, `salotto`, `terrazzo`, `parco`, `missionebosco` (terrazzo delle foglie, con il secchio disegnato; nuovo dal 20/12/2026, Figma 2780:15882); per i dialoghi `salotto-dlg`, `cucina-dlg`.
- `strada-a`, `strada-a2`, `atrio`, `salotto`, `terrazzo` sono i disegni nuovi del 19/12/2026 (1568×1003, convertiti in jpg; i png originali e i vecchi sfondi sono in `../Old/nicola-sfondi-prima-2026-12-19/`). Coprono tutta la scena: `bg(…,-15,0,1950,1247,100,0,0,100)`.
- Figure intere: `nicola` (di spalle), `nicola-fronte`, `virginia`, `lorenzo`, `marta`. I file `-busto` e `-sagoma` sono per i dialoghi; il busto di Nicola è in `personaggi/`. `marta` è l'inquilina del Bosco Verticale; la residente di Corso Como è `silvia`, in `personaggi/`.
- Disegni da strofinare e foto sotto: `fotoa-disegno` e `fotoa-foto` (parco), `foto2-disegno` e `foto2-foto` (terrazzo).
- Foglie da raccogliere: `foglia-…`, `ramo-…`, `secchio-luce`, `secchio-ritaglio` (il secchio ritagliato da `missionebosco` nello stesso punto, 395×575 a partire da x 1904, y 955; acceso sopra il velo quando si trascina).
- Oggetti: `volantino`, `scotch`, `schermo`, `pannello`, `ascensore`, `ascensore-porta`, `ascensore-luce`.
- Salita in ascensore: `ascensore-salita.mp4` (il video dal 10 al 26), `ascensore-decimo` (vista al piano 10). Dal 20/12/2026 al piano 0 e durante la salita fino al 10 la vetrata è solo grigia (CSS `.grigio`): `ascensore-terra` è in ../Old/lista-ritocchi-20dic-dopo-pannello/immagini.
- Luoghi del parco: `bam`, `coima`, `tende` (disegni) e `bam-foto`, `bam-aerea`, `bam-sito`, `coima-foto`, `coima-doc`, `tende-foto` (materiali veri).
- Fonti grandi dell'inventario (dal Figma "fonti bosco verticale"): `boeri-sito` (sito Boeri, 2014), `premio-sito` (Highrise Award 2014, ridotto a 1270 px), `lorenzo-video` (fotogramma del video, 2016), `iahp-doc` ("reshaping the future of tall tower design", 2020), `qn-tende` (Quotidiano.net, tende degli studenti, 2026).
- `velo-…`: gli scuri che lasciano in luce un solo punto.
- `punta`, `punta-sx`, `cerchio`, `ic-divieto`, `ic-rischio`, `ombra-ellisse`, `stelle`: piccoli segni grafici. `stelle` è la schermata di fine missione.

## gioco/missione-giovanna/
La missione di Giovanna, giugno 2025: cerca casa a Porta Nuova sul computer e non trova niente alla sua portata.
- `stanza`: il soggiorno di Giovanna, sfondo della missione e del suo scenario passivo.
- `mappa`: lo schermo del computer, esportato dal Figma già ritagliato (Rectangle 183).
- `foto-a5`, `mini-quartiere`, `mini-aulenti`: la foto nella scheda della zona e le miniature della cronologia, esportate già ritagliate.
- `avviso` (cerchio rosso che chiude la scheda), `divieto-bianco` (sulle miniature), `borsa` (budget), `camera`, `mensola`, `punta-dx`: segni grafici.
- Anche qui un file `video.mp4` sostituisce il filmato finale.

## gioco/finale/
`mappa-blu` (sfondo del finale), `attivista` (vecchia medaglia, non più usata: la medaglia «Esploratore» è disegnata in SVG da build-game.py, MED), `stelle-calcolo`, `stelle-tre`, `avanti`.
