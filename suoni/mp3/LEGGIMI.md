# Suoni del gioco in mp3

Copie da ascoltare di tutti i suoni che il gioco usa o propone. Il gioco **non** legge questi file: i suoni d’interfaccia e le basi sono generati dal codice (suoni/ricette.js), le registrazioni stanno in suoni/registrazioni/. Esportati il 20 dicembre 2026; se si cambia una ricetta vanno riesportati.

La ★ indica la versione scelta adesso (suoni/mixer.js). Si cambia nella console suoni/prova.html.

## Interfaccia (cartella interfaccia/)

Provenienza: **creati da noi via codice** (Web Audio, suoni/ricette.js). Nessun file esterno, nessuna licenza da citare.


### Mappa e notizie

| Voce | Quando | File |
|---|---|---|
| Clic su un tasto | Ovunque | `tasto-1-tac.mp3`<br>`tasto-2-pixel.mp3`<br>★ `tasto-3-morbido.mp3` |
| Anno che passa | A ogni gennaio | `anno-1-tic.mp3`<br>★ `anno-2-pixel.mp3`<br>`anno-3-battito.mp3` |
| Notizia importante | Ferma il tempo | `notizia1-1-telescrivente.mp3`<br>★ `notizia1-2-campanello.mp3`<br>`notizia1-3-timbro.mp3` |
| Notizia secondaria | Passa in 5 secondi | `notizia2-1-due-tic.mp3`<br>★ `notizia2-2-goccia.mp3`<br>`notizia2-3-carta.mp3` |
| Scelta | Due tasti da premere | `scelta-1-sospesa.mp3`<br>`scelta-2-pixel.mp3`<br>★ `scelta-3-profonda.mp3` |

### Personaggi

| Voce | Quando | File |
|---|---|---|
| Scheda che si alza | Mouse sul personaggio | ★ `schedaSu-1-fruscio.mp3`<br>`schedaSu-2-pixel.mp3`<br>`schedaSu-3-carta-e-tac.mp3` |
| Scheda che torna giù | Mouse che lascia | ★ `schedaGiu-1-fruscio.mp3`<br>`schedaGiu-2-pixel.mp3`<br>`schedaGiu-3-carta-e-tac.mp3` |
| Nuovo personaggio | Scheda con il NEW | `personaggio-1-aperto.mp3`<br>`personaggio-2-pixel.mp3`<br>`personaggio-3-arrivo.mp3`<br>★ `personaggio-4-festa.mp3`<br>`personaggio-5-saltello.mp3`<br>`personaggio-6-campanelli.mp3` |

### Missioni

| Voce | Quando | File |
|---|---|---|
| Box della missione | Compare la finestra «Entra nella missione» | ★ `chiama-1-squillo.mp3`<br>`chiama-2-pixel.mp3`<br>`chiama-3-radio.mp3` |
| Inizio missione | Quando si preme Entra | ★ `missione-1-tuffo.mp3`<br>`missione-2-salita.mp3`<br>`missione-3-porta-di-ferro.mp3` |
| Interazione | Clic su un tasto della missione | ★ `entra-1-bolla.mp3`<br>`entra-2-pixel.mp3`<br>`entra-3-legno.mp3` |
| Interazione bloccata | Clic su un tasto col lucchetto | ★ `bloccato-1-lucchetto.mp3`<br>`bloccato-2-pixel.mp3`<br>`bloccato-3-sordo.mp3` |
| Strofinare la foto | Mentre si trascina il cerchio | ★ `trascina-1-matita.mp3`<br>`trascina-2-gomma.mp3`<br>`trascina-3-spugna.mp3` |
| Documento raccolto | Vola nella cartella | `documento-1-carta-e-note.mp3`<br>`documento-2-pixel.mp3`<br>★ `documento-3-archivio.mp3` |
| Nel secchio | Foglia o ramo buttati | ★ `secchio-1-tonfo.mp3`<br>`secchio-2-pixel.mp3`<br>`secchio-3-plastica.mp3` |
| Ramo vietato | Avviso sul ramo rotto | ★ `ramo-1-divieto.mp3`<br>`ramo-2-pixel.mp3`<br>`ramo-3-crac.mp3` |
| Ascensore | Salita (4 secondi) | ★ `ascensore-1-motore.mp3`<br>`ascensore-2-pixel.mp3`<br>`ascensore-3-cavi.mp3` |
| Missione completata | Finestra finale | ★ `completata-1-accordo.mp3`<br>`completata-2-pixel.mp3`<br>`completata-3-timbro.mp3` |

### Inventario

| Voce | Quando | File |
|---|---|---|
| Inventario aperto | Si apre la cartella | ★ `inventario-1-cartella.mp3`<br>`inventario-2-pixel.mp3`<br>`inventario-3-cassetto.mp3` |
| Clic su una fonte | Fonte già raccolta | ★ `fonte-1-foglio.mp3`<br>`fonte-2-pixel.mp3`<br>`fonte-3-tac.mp3` |
| Anteprima | Si ingrandisce la fonte | ★ `anteprima-1-zoom.mp3`<br>`anteprima-2-pixel.mp3`<br>`anteprima-3-lente.mp3` |
| Fonte bloccata | Slot col lucchetto o da raccogliere | ★ `fonteChiusa-1-lucchetto.mp3`<br>`fonteChiusa-2-pixel.mp3`<br>`fonteChiusa-3-sordo.mp3` |

### Fine del gioco

| Voce | Quando | File |
|---|---|---|
| Fine del gioco | Le cinque schede si alzano, il sottofondo sfuma | ★ `finale-1-sospeso.mp3`<br>`finale-2-pixel.mp3`<br>`finale-3-campana.mp3` |
| Barra dei progressi | Arriva in fondo | ★ `barra-1-arrivo.mp3`<br>`barra-2-pixel.mp3`<br>`barra-3-ding.mp3` |
| Medaglia | Compare la medaglia | ★ `badge-1-fanfara.mp3`<br>`badge-2-pixel.mp3`<br>`badge-3-brillio.mp3` |

## Basi di sottofondo (cartella basi/)

Provenienza: **create da noi via codice** (suoni/ricette.js, funzione tappeto). Ogni file dura 60 secondi e attraversa gli anni dal 2000 al 2026 (nel gioco la base cambia con l’anno).

| Base | File | Note |
|---|---|---|
| Aria | `base-1-aria.mp3` | già nel gioco |
| Cemento | `base-2-cemento.mp3` | già nel gioco |
| ★ Vetro | `base-3-vetro.mp3` | già nel gioco |
| Nastro | `base-4-nastro.mp3` | nuova: accordi di nastro che ondeggia, fruscio di disco, note di piano sparse |
| Battito | `base-5-battito.mp3` | nuova: battito morbido come un cuore e arpeggio leggero |
| Carillon | `base-6-carillon.mp3` | nuova: carillon acuto sopra accordi lenti |

## Registrazioni (cartella registrazioni/)

Provenienza: **Freesound.org, licenza CC0** (uso libero, anche senza citare). Autore e link:

| File | Che cos’è | Autore | Link |
|---|---|---|---|
| `ascensore.mp3` | Ascensore di un condominio di Milano | 6JamesIIV | https://freesound.org/s/882006/ |
| `cantiere-gru.mp3` | Cantiere con gru, Francia | bruno.auzet | https://freesound.org/s/524579/ |
| `cantiere-martello.mp3` | Cantiere con martello pneumatico | craigsmith | https://freesound.org/s/479535/ |
| `citta-lontana.mp3` | Genova da lontano | BonnyOrbit | https://freesound.org/s/645851/ |
| `cucina-notte.mp3` | Cucina di notte con orologio | blaukreuz | https://freesound.org/s/398843/ |
| `gente-in-piazza.mp3` | Gente che parla in piazza, Puglia | bassimat | https://freesound.org/s/861594/ |
| `metro-gioia.mp3` | Metro, annuncio Fermata Gioia | emainta | https://freesound.org/s/499654/ |
| `metro-stazione.mp3` | Stazione della metro, Milano | yashsnene99 | https://freesound.org/s/681377/ |
| `parco-giochi.mp3` | Parco giochi, Svezia | vhio | https://freesound.org/s/791288/ |
| `parco-lipsia.mp3` | Parco con strada in sottofondo, Lipsia | Garuda1982 | https://freesound.org/s/686798/ |
| `piazza-domenica.mp3` | Piazza del Duomo la domenica, Padova | bassimat | https://freesound.org/s/832691/ |
| `traffico-milano.mp3` | Traffico a Milano | mikikroom | https://freesound.org/s/387548/ |
| `tram-milano.mp3` | Tram e persone a Milano | Oh_my_dear_deer | https://freesound.org/s/719345/ |
| `treno-centrale.mp3` | Treno fermo in Centrale, Milano | Eikon12 | https://freesound.org/s/569106/ |
