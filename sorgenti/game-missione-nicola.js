  // ===== MISSIONE DI NICOLA AL BOSCO VERTICALE (Figma DESIGN pag. 6: M3 - Mappa / Introduzione / Scenario A-E / Volantino / Foto / Focus / Foglie / Fine Missione / Rimandi)
  //   File inserito in game.html da sorgenti/build-game.py (segnaposto __MISSIONE3__): si modifica qui e si rilancia lo script.
  //   Nicola entra a gennaio 2013; a dicembre 2018 chiama; cliccandolo parte la missione. Alla fine si sblocca Silvia (id 'sing' nel gioco).
  //   Ogni interazione finita mette da sola la sua fonte nell'inventario di Nicola.
  {
    const M='immagini/gioco/missione-nicola/',MP='immagini/gioco/missione-paolo/',PE='immagini/gioco/personaggi/',TRIG=ym('2018-12'),KEY='missione-nicola';
    const M3=window.M3={done:false,fx:{st:0,m:0,so:0},presi:new Set()};
    TASKS[KEY]={ask:'Mi è stato affidato un nuovo incarico al Bosco Verticale.'};
    /* documenti della missione, uno per interazione (miniature bv-* e anni dal Figma "fonti bosco verticale" 2773:15867; solo = si mostra solo l'anno; in archivio stanno nell'ordine delle loro date (ord), ma si aprono da dicembre 2018). nt/tt = etichetta e titolo del box di raccolta (tt se diverso dal titolo in archivio); img = miniatura */
    const R='immagini/gioco/documenti/';
    const VERDE='La Biblioteca degli Alberi viene presentata come una grande infrastruttura verde nel cuore di Porta Nuova. Eppure, osservando il parco nella sua configurazione iniziale, emerge una contraddizione tra l’estensione delle superfici verdi e la reale presenza di alberature. Nonostante i circa 95.000 m² di superficie e le numerose piante previste, al momento dell’inaugurazione il parco appariva caratterizzato soprattutto da grandi prati aperti e da alberi ancora giovani, con ampie porzioni poco ombreggiate. Anche alcuni elementi necessari alla vita quotidiana del parco, come le panchine e le attrezzature per la sosta, risultavano insufficienti. Ne emerge un verde molto visibile e riconoscibile nell’immagine complessiva del quartiere, ma inizialmente meno attrezzato per favorire la permanenza, l’incontro e l’uso quotidiano. La sostenibilità viene così raccontata soprattutto attraverso la quantità di superficie verde e il valore paesaggistico del progetto, mentre rimane aperta la questione della sua effettiva vivibilità.';
    const DOCS=[
      {key:'n-award',da:'leggi',nt:'Nuovo articolo',d:'2014-11',tipo:'giornale',web:1,img:R+'bv-premio.png',big:M+'premio-sito.jpg',tit:'Bosco Verticale wins the International Highrise Award 2014',txt:'Le due torri residenziali progettate da Boeri Studio vincono il premio internazionale per i grattacieli: il Bosco Verticale diventa il simbolo della nuova Porta Nuova.',fonte:'Volantino, via de Castillia',fx:'+5 Stress'},
      {key:'n-green',da:'guardaA',nt:'Nuova foto',d:'2018-11',tipo:'foto',img:R+'bv-parco.png',disegno:M+'fotoa-disegno.jpg',big:M+'fotoa-foto.jpg',tit:'Sostenibilità o greenwashing?',txt:VERDE,fonte:'@URBANLIFE, Biblioteca degli Alberi',fx:'+5 Stress'},
      {key:'n-iahp',da:'virginia',nt:'Nuovo documento',d:'2020-01',solo:1,tipo:'documento',web:1,ente:'International Association of Horticultural Producers',img:R+'bv-reception.png',big:M+'iahp-doc.jpg',tit:'International Association of Horticultural Producers',tt:'International Association of Horticultural Producers / Case study Bosco Verticale',txt:'Case study sul Bosco Verticale. Nonostante i balconi siano adibiti ad uso privato, i residenti non possono potare o modificare le piante: ogni aspetto di manutenzione e preservazione del bosco è gestito da un unico appaltatore esterno.',fonte:'Reception del Bosco Verticale',fx:''},   /* TESTO SEGNAPOSTO: nel Figma c'è solo il titolo */
      {key:'n-sito',da:'schermo',nt:'Nuovo sito',d:'2014-01',solo:1,tipo:'sito',web:1,img:R+'bv-schermo.png',big:M+'boeri-sito.jpg',tit:'Bosco Verticale a Milano di Boeri Studio',txt:'800 alberi, 4.500 arbusti e 20.000 piante di 100 specie. Produzione di ossigeno, assorbimento di polveri sottili e CO2, riduzione dell’inquinamento acustico, ottimizzazione della gestione idrica. Fino a 30 °C in meno sulle superfici e 2-3 °C in meno negli appartamenti, grazie a ombra e vapore acqueo.',fonte:'Schermo della reception, Boeri Studio',fx:'+10 Stress'},
      {key:'n-coima',da:'coima',nt:'Nuovo documento',d:'2019-06',tipo:'documento',web:1,img:R+'bv-coima.png',big:M+'coima-doc.jpg',tit:'The management of the park Biblioteca Degli Alberi has been awarded to COIMA',txt:'La Biblioteca degli alberi è un parco pubblico, ma una parte della sua gestione e delle attività che vi si svolgono è in mano a COIMA e alla Fondazione Riccardo Catella, grazie ad un accordo con il Comune. L’accordo, oltre alla manutenzione del verde e all’utilizzo esclusivo di alcune aree esterne al parco, comprende anche la possibilità di organizzare eventi e attività commerciali e, di conseguenza, di generare entrate. Circa 3.500 m² di aree pedonali esterne al perimetro verde, chiamate Events Spaces, vengono concesse allo sponsor per uso esclusivo, in cambio di un corrispettivo economico annuale. La gestione viene presentata come un modello non profit: le risorse ricavate dovrebbero essere reinvestite nella manutenzione e nella programmazione culturale della BAM, anziché distribuite come utili.',fonte:'COIMA SGR, Real estate investment',fx:'+5 Stress'},
      {key:'n-brand',da:'bam',nt:'Nuovo attore',d:'2018-12',tipo:'attore',web:1,img:R+'min-bam.png',big:M+'bam-sito.jpg',tit:'BAM - Biblioteca degli Alberi',txt:'La Biblioteca degli Alberi Milano rappresenta un brand urbano: un luogo con un’identità propria, un programma di esperienze, una comunità da coinvolgere e una rete di aziende che lo sostengono. Pensato esplicitamente per essere un parco distinguibile dagli altri spazi verdi, si inserisce nell’immagine complessiva di Porta Nuova, raccontata attraverso sostenibilità, innovazione, cultura e qualità della vita.',fonte:'Biblioteca degli Alberi Milano',fx:'+7 Stress'},
      {key:'n-tende',da:'tende',nt:'Nuovo articolo',d:'2026-01',solo:1,tipo:'giornale',web:1,img:R+'bv-protesta.png',big:M+'qn-tende.jpg',tit:'Protesta studentesca',txt:'Alcuni studenti di Milano hanno piantato le tende nella BAM, luogo scelto come “simbolo della gentrificazione e dell’esclusione sociale”, in segno di protesta al caro vita e affitti. Denunciano costi fino a 1.300 euro per un posto letto negli studentati e intorno ai 700 euro al mese per le stanze singole nel mercato privato.',fonte:'Biblioteca degli Alberi',fx:'+10 Stress'},
      {key:'n-lorenzo',da:'lorenzo',nt:'Nuovo video',d:'2016-01',solo:1,tipo:'video',img:R+'bv-brasiliano.png',big:M+'lorenzo-video.jpg',tit:'Dentro il Bosco Verticale: ecco come sono i lussuosi appartamenti da 15 mila euro al mq',txt:'Il salotto è il nostro spazio di relax, non è per niente facile trovare uno spazio così verde in centro città a Milano. Sono circa 17.000 euro al metro quadro, più i circa 2000 euro al mese di spese ordinarie. Anche se prima dicevano fosse una brutta zona l’hanno riqualificata per bene.',fonte:'Lorenzo, inquilino del Bosco Verticale',fx:'-10 Denaro · +5 Socialità'},
      {key:'n-marta',da:'marta',nt:'Nuovo video',d:'2019-01',solo:1,tipo:'video',img:R+'bv-donna.png',big:M+'cucina-dlg.jpg',tit:'Siamo entrati nel Bosco Verticale: ecco com’è un lussuoso appartamento tipo',txt:'Nonostante si è nel centro della città si ha la possibilità di vivere costantemente e quotidianamente il contatto con il verde. L’idea di svegliarsi al mattino, aprire le finestre ed essere sul proprio terrazzo pieno di veri e propri alberi, nonostante sia il 26 esimo piano, non è da poco.',fonte:'Marta, inquilina del Bosco Verticale',fx:'+5 Stress · +5 Socialità'},
      {key:'n-terrazzo',da:'guardaE',nt:'Nuova foto',d:'2016-01',solo:1,tipo:'foto',img:R+'bv-terrazzo.png',disegno:M+'foto2-disegno.jpg',big:M+'foto2-foto.jpg',tit:'La vegetazione del Bosco Verticale',txt:'La vegetazione presente sui balconi è stata posizionata seguendo specifici parametri, per garantirne la sopravvivenza. Il progetto ha insistito sullo studio di ogni singola pianta e sulle sue necessità e caratteristiche: un albero in natura è radicato nel terreno, mentre sul Bosco deve vivere in una posizione sopraelevata, esposto a condizioni ambientali differenti.',fonte:'Nicola, Bosco Verticale',fx:'-5 Denaro'}];
    /* marzo 2020: la foto lasciata a terra in via de Castillia, nello scenario passivo di Nicola (in archivio, prima di raccoglierla, "2020 - ???") */
    RACC.DOCS.comm=[];   /* 20/12/2026: l'inventario di Nicola tiene solo le fonti della missione, quindi niente foto da raccogliere nel suo scenario (la vecchia s-parco2020 è in ../Old/nicola-inv-scenari-20dic-prima) */
    M3.docs=DOCS.length;M3.tutte=on=>{M3.presi.clear();if(on)DOCS.forEach(o=>{M3.presi.add(o.key);MISS.visti.add(o.key)})};   /* menu di prova */
    const oe=window.OGG_EXTRA;window.OGG_EXTRA=id=>(oe?oe(id):[]).concat(id==='comm'?DOCS.filter(o=>M3.presi.has(o.key)).map(o=>Object.assign({},o,{t:TRIG,ord:ym(o.d),b:'bosco',nuovo:!window.MISS.visti.has(o.key)})):[]);
    const MISS=window.MISS;
    // Nicola è sbloccato insieme a Luca (fine missione di Paolo); Silvia si sblocca alla fine di questa missione
    const pe=processEvents;processEvents=function(live){pe(live);
      if(M3.done&&CS.sing&&CS.sing.v===null){const c=CHARS.find(x=>x.id==='sing'),e=c.ev[0],s=CS.sing;s.v=e[1];[s.st,s.m,s.so]=e[3];s.hist=[{t:tNow,txt:e[2]}]}
      if(M3.done&&tNow>=TRIG&&CS.comm&&CS.comm.v!==null&&!CS.comm._mx){const s=CS.comm;s._mx=1;   /* una volta sola (vedi Paolo) */for(const k of ['st','m','so'])s[k]=Math.max(0,Math.min(100,s[k]+M3.fx[k]))}};
    // la chiamata di Nicola: la timeline si ferma a dicembre 2018 e il Bosco Verticale si accende (Figma: M3 - Mappa)
    const chiama=()=>{if(M3.done||!started||!MISS.done)return;
      if(pending&&pending.key===KEY&&tNow<TRIG-1e-6){pending=null;call.id=null;updateLock();renderTray();drawPins();return}
      if(!pending&&tNow>=TRIG-1e-6&&CS.comm&&CS.comm.v!==null){tNow=TRIG;startCall('comm',KEY);selected='bosco';renderHighlights();renderTimeline&&renderTimeline()}};
    const rt=renderTimeline;renderTimeline=function(){rt();chiama()};
    // --- schermate
    const el=document.createElement('div');el.className='g-mis m3';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','Missione di Nicola');
    /* s = scala della figura nella scena (i disegni nuovi delle scene sono più ravvicinati): resta anche quando cammina e si gira */
    const fig=(src,l,t,w,h,mir,s)=>`<img class="fg${mir?' mir':''}" src="${M+src}" alt=""${s&&s!==1?` data-s="${s}"`:''} style="left:${l}px;top:${t}px;width:${w}px;height:${h}px">`;
    const om=(l,t,s)=>`<span class="om3" style="left:${l}px;top:${t}px${s&&s!==1?`;scale:${s};transform-origin:0 0`:''}"><img src="${M}ombra-ellisse.svg" alt=""></span>`;
    const pers=(src,l,t,w,h,mir,id,s=1)=>`<span class="per3${id?' gioc':''}"${id?` data-p="${id}"`:''}>${om(+(l+26*s).toFixed(1),+(t+h-64*s).toFixed(1),s)+fig(src,l,t,w,h,mir,s)}</span>`;
    /* figura messa dai piedi: x,y = dove poggia nella scena, s = scala */
    const DIM={'nicola.png':[215,343,.505,.92],'nicola-fronte.png':[213,339,.43,.93],'virginia.png':[222,353,.5,.92],'lorenzo.png':[215,342,.5,.92],'marta.png':[210,335,.5,.92]};
    const piedi=(src,x,y,s,mir,id)=>{const [w,h,px,py]=DIM[src],W=w*s,H=h*s,r=v=>+v.toFixed(1);return pers(src,r(x-(mir?1-px:px)*W),r(y-py*H),r(W),r(H),mir,id,s)};
    /* sfondo come nel Figma: riquadro (posizione e misura) e immagine dentro (percentuali) */
    const bg=(src,l,t,w,h,ih,il,it,iw,cls)=>`<span class="bgc${cls?' '+cls:''}" style="left:${l}px;top:${t}px;width:${w}px;height:${h}px"><img src="${M+src}" alt="" style="height:${ih}%;left:${il}%;top:${it}%;width:${iw}%"></span>`;
    const mi=(id,tipo,l,t,fx)=>`<button class="mi" type="button" data-mi="${id}" style="left:${l}px;top:${t}px"><span class="lb">${tipo}</span><span class="fx${fx.length?'':' vuoto'}">${fx.join('<br>')}</span></button>`;
    const ombre=`<img class="sh-b" src="${MP}ombra-basso.png" alt=""><img class="sh-t" src="${MP}ombra-alto.png" alt="">`;
    const box=`<div class="box"><span class="sh"></span><div class="bd"><div><div class="nm"></div><div class="sb"></div><span class="fc-inv" role="button" tabindex="0" data-inv="comm" aria-label="Inventario di Nicola"><img src="immagini/gioco/inventario/folder.svg" alt=""></span></div><div class="lo"><div class="bars" style="align-self:stretch"></div></div></div></div>`;
    const ui=n=>`<div class="ui"><div class="date"></div>${box}<div class="cnt"><span><b>${n}</b>/11</span></div><div class="avviso"></div></div>`;
    const X=`<button class="xg" type="button" aria-label="Chiudi"><img src="immagini/gioco/interfaccia/cmd-x-grigio.svg" alt=""></button>`;
    const istr=t=>`<div class="istr">${t}</div>`;
    /* scheda informazione (Figma: Focus A/B/C e Foglie3): foto in alto, etichetta, titolo, testo, cerchio rosso sull'angolo, punta verso l'oggetto (pt = altezza) */
    const card=(cls,l,t,tags,tit,txt,foto,ic,punta,pt)=>`<div class="icard ${cls}${foto?' cf':''}" style="left:${l}px;top:${t}px"><span class="ic-sh"></span><div class="ic-in">${foto?`<img class="ic-ph" src="${M+foto}" alt="">`:''}<div class="ic-tags">${tags}</div><h4>${tit}</h4><p>${txt}</p></div>
      <span class="ic-av"><img src="${M+ic}" alt=""></span><img class="ic-pt ${punta}"${pt?` style="top:${pt}px;margin-top:0"`:''} src="${M}punta${punta==='sx'?'-sx':''}.svg" alt=""></div>`;
    const INFO_T='<span class="t">Informazione</span>';
    /* approfondimento: il box bianco che sale quando la foto è tutta rivelata (Figma: Foto A e Foto2, ultimo passo) */
    const rivela=(cls,disegno,foto,...a)=>rivelaHTML(cls,disegno,M+foto,...a);
    /* SCHERMO GIALLO della reception: ogni dato del pannello si può cliccare e apre un breve approfondimento accanto.
       r = riquadro nel frame 1920 × 1247 (lo stesso del pannello). TESTI SCRITTI DA CLAUDE A PARTIRE DAI DATI DEL PANNELLO E DEL SITO DI BOERI STUDIO: DA RIVEDERE */
    const PANNELLO=[
      {r:[726,196,170,104],t:'800 alberi',x:'Alberi alti da 3 a 9 metri, cresciuti per circa due anni in un vivaio prima di essere portati sui balconi. Ognuno è legato alla struttura con cavi d’acciaio, per resistere al vento.'},
      {r:[726,316,200,100],t:'4500 arbusti',x:'Gli arbusti riempiono le vasche che sporgono dalla facciata, una per balcone, tra un albero e l’altro. Ogni lato della torre ha piante diverse, scelte per quanto sole e vento riceve.'},
      {r:[726,438,200,104],t:'20000 piante',x:'Tra piante perenni, tappezzanti e rampicanti, sulle due torri c’è il verde di un piccolo bosco, cresciuto in altezza invece che sul terreno.'},
      {r:[1064,318,132,100],t:'100 specie',x:'Le specie sono state scelte da botanici e agronomi piano per piano. La cura del verde è affidata a giardinieri che alcune volte l’anno si calano dal tetto con le funi: un costo che pagano i condomini.'},
      {r:[728,616,442,124],t:'Sostenibilità',x:'Le piante producono ossigeno, trattengono polveri sottili e CO2 e attutiscono il rumore del traffico. Un impianto centralizzato, controllato a distanza, dà a ogni vaso l’acqua che serve.'},
      {r:[726,766,468,82],t:'75000 mq e 1,4%',x:'Per dare casa alle stesse famiglie con villette e giardino servirebbero circa 75.000 m² di terreno: le due torri ne occupano l’1,4%. È l’idea della città densa, che cresce in altezza e lascia libero il suolo.'},
      {r:[726,930,270,180],t:'Microclima',x:'D’estate le foglie fanno ombra alle facciate: sulle superfici esterne si arriva fino a 30 °C in meno, dentro gli appartamenti la temperatura scende di 2\u00a0o\u00a03\u00a0°C.'},
      {r:[1052,940,140,146],t:'Ombra e vapore acqueo',x:'Le chiome schermano il sole diretto e l’acqua che evapora dalle foglie rinfresca l’aria intorno ai balconi: lo stesso effetto di un bosco, a cento metri d’altezza.'}];
    /* ascensore: parete, display e tastiera con tutti i numeri; blu (e cliccabili) solo il 10 e il 26. Nei Focus è fermo e scurito dal velo */
    const asc=vivo=>{let k='';for(let n=26;n>=0;n--){const cl=n===26||n===10,c=`kp${cl?' su':''}`;k+=vivo&&cl?`<button class="${c}" type="button" data-p="${n}" aria-label="Piano ${n}" tabindex="-1">${n}</button>`:`<span class="${c}">${n}</span>`}
      return `<img src="${M}ascensore.png" alt="" style="left:1407px;top:0;width:548px;height:1247px"><span class="disp${vivo?' vivo':''}">${vivo?0:10}</span><div class="kpad${vivo?' vivo':''}">${k}</div>`};
    el.innerHTML=`
      <section class="sc intro"><div class="st"><img src="${M}intro-sfondo.jpg" alt="" style="left:0;top:-92px;width:1920px;height:1440px">
        <span style="left:0;top:0;width:1920px;height:1247px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.5));backdrop-filter:blur(1.09px)"></span><img class="sh-t" src="${MP}ombra-alto.png" alt="" style="height:136px;left:0;width:1920px;top:0"></div>
        <div class="ui"><div class="date"></div></div></section>
      <section class="sc a"><div class="st">${bg('strada-a.jpg',-15,0,1950,1247,100,0,0,100)}${ombre}
        ${piedi('nicola.png',1000,820,1.25,0,'a')}
        ${mi('leggi','Leggi',470,505,['+5 Stress'])}${mi('guardaA','Guarda',1500,1000,['+5 Stress'])}</div>${ui(0)}</section>
      <section class="sc vol"><div class="st">${bg('volantino-sfondo.jpg',-91,-477,2558,1724,99.33,-31.4,.67,157.79)}${ombre}
        <span class="poster"><img src="${M}volantino.jpg" alt="Volantino: il Bosco Verticale vince l’International Highrise Award 2014"></span>
        <img class="scotch s1" src="${M}scotch.png" alt=""><img class="scotch s2" src="${M}scotch.png" alt=""></div>
        <div class="ui"><div class="date"></div><div class="cnt"><span><b>0</b>/11</span></div>${X}</div></section>
      ${rivela('fotoa',bg('fotoa-disegno.jpg',-57,-472,2558,1724,72.33,-1.24,27.64,87.34),'fotoa-foto.jpg',243,158.5,1433,920,[128.81,-5.98,-14.4,123.7],'Sostenibilità o greenwashing?','Nonostante le 90 mila piante previste, il parco appare dominato da grandi prati e poca ombra, dati gli alberi molto giovani. Anche le panchine sono insufficienti. Il verde è molto visibile ma non attrezzato per favorire l’incontro e l’uso quotidiano. La sostenibilità viene raccontata attraverso l’estensione e il valore paesaggistico del progetto, non per l’effettiva vivibilità.')}
      <section class="sc a2"><div class="st">${bg('strada-a2.jpg',-15,0,1950,1247,100,0,0,100)}${ombre}
        ${piedi('nicola.png',1720,870,1.3,1,'a2')}${mi('entraA','Entra',1262,300,[])}</div>${ui(2)}</section>
      <section class="sc b"><div class="st">${bg('atrio.jpg',-138,-400,2558,1724,94.65,5.42,1.52,100)}${ombre}
        ${pers('nicola-fronte.png',439,578,213,339,0,'b1')}${pers('nicola.png',1282,746,215,343,0,'b2')}${pers('virginia.png',604,926,222,353,1)}
        <img class="asc-luce" src="immagini/gioco/missione-nicola/ascensore-luce.png" alt="">${mi('schermo','Guarda',1014,277,['+10 Stress'])}${mi('entraB','Entra',581,506,[])}${mi('virginia','Parla',606,1058,[])}</div>${ui(2)}</section>
      <section class="sc tel"><div class="st"><img src="${M}schermo.jpg" alt="" style="left:-239px;top:-46px;width:2398px;height:1339px">${ombre}
        <span class="pan-b"></span><img class="pan" src="${M}pannello.jpg" alt="Bosco Verticale: 800 alberi, 4500 arbusti, 20000 piante, 100 specie; 75000 mq di villette nel verde contro l’1,4% di tale estensione; fino a -30 °C sulle superfici, -2/3 °C negli appartamenti">
        ${PANNELLO.map((h,i)=>`<button class="tel-h av-no" type="button" data-h="${i}" style="left:${h.r[0]}px;top:${h.r[1]}px;width:${h.r[2]}px;height:${h.r[3]}px" aria-label="Approfondisci: ${h.t}"></button>`).join('')}
        <div class="tel-box av-no" hidden><span class="tb-sh"></span><div class="tb-in"><span class="tb-tag">Approfondimento</span><h4></h4><p></p></div></div></div>
        <div class="ui"><div class="date"></div>${X}</div></section>
      <section class="sc c"><div class="st"><img class="vista" src="${M}ascensore-decimo.jpg" alt=""><span class="vista grigio" aria-hidden="true"></span><video class="vista sale-v" src="${M}ascensore-salita.mp4" muted playsinline preload="auto" aria-hidden="true"></video><span class="foschia" aria-hidden="true"></span>${asc(1)}${ombre}
        ${mi('coima','Guarda',741,251,['+5 Stress'])}${mi('bam','Guarda',1236,935,['+7 Stress'])}${mi('tende','Guarda',222,769,['+10 Stress'])}</div>${ui(4)}</section>
      <section class="sc fcs fa"><div class="st"><img src="${M}parco.jpg" alt="" style="left:-2467px;top:-50px;width:5798px;height:2818px">${asc()}${ombre}<img src="${M}velo-focus.svg" alt="" class="velo"><img class="rit" src="${M}coima.png" alt="" style="left:97px;top:64.4px;width:1482px;height:720px">
        ${card('',124,210,INFO_T,'Edificio COIMA','Nonostante sia un parco pubblico, una parte della gestione e delle attività del BAM è in mano a COIMA e alla Fondazione Riccardo Catella, grazie ad un accordo con il Comune. Oltre all’utilizzo esclusivo di alcune aree esterne, comprende la possibilità di organizzare eventi e attività commerciali e di generare entrate, da reinvestire nella manutenzione.','coima-foto.jpg','ic-rischio.svg','dx',203)}</div>
        <div class="ui">${X}</div></section>
      <section class="sc fcs fb"><div class="st"><img src="${M}parco.jpg" alt="" style="left:-3668px;top:-1460px;width:5798px;height:2818px">${asc()}${ombre}<img src="${M}velo-bam.svg" alt="" class="velo"><img class="rit" src="${M}bam.png" alt="" style="left:203px;top:208px;width:1397px;height:679px">
        ${card('',124,358,INFO_T,'Parco o brand?','La Biblioteca degli Alberi Milano rappresenta un brand urbano: un luogo con un’identità propria, un programma di esperienze, una comunità da coinvolgere e una rete di aziende che lo sostengono. Pensato esplicitamente per essere un parco distinguibile dagli altri spazi verdi, si inserisce nell’immagine complessiva di Porta Nuova, raccontata attraverso sostenibilità, innovazione, cultura e qualità della vita.','bam-foto.jpg','ic-rischio.svg','dx',203)}</div>
        <div class="ui">${X}</div></section>
      <section class="sc fcs fc"><div class="st"><img src="${M}parco.jpg" alt="" style="left:-737px;top:-431px;width:3970px;height:1930px">${asc()}${ombre}<img src="${M}velo-tende.svg" alt="" class="velo"><img class="rit" src="${M}tende.png" alt="" style="left:-206px;top:420px;width:1316px;height:640px">
        ${card('',841,347,INFO_T,'Protesta studentesca','Alcuni studenti di Milano hanno piantato le tende nella BAM, luogo scelto come “simbolo della gentrificazione e dell’esclusione sociale”, in segno di protesta al caro vita e affitti. Denunciano costi fino a 1.300 euro per un posto letto negli studentati e intorno ai 700 euro al mese per le stanze singole nel mercato privato.','tende-foto.jpg','ic-rischio.svg','sx',203)}</div>
        <div class="ui">${X}</div></section>
      <section class="sc d"><div class="st">${bg('salotto.jpg',-15,0,1950,1247,100,0,0,100)}${ombre}
        ${piedi('lorenzo.png',1450,800,1.2)}${piedi('marta.png',1150,640,1.2,1)}${piedi('nicola.png',1480,1110,1.2,1,'d1')}${piedi('nicola.png',1330,900,1.2,0,'d2')}${piedi('nicola.png',1250,730,1.2,1,'d3')}
        ${mi('lorenzo','Parla',1314,640,['+5 Socialità','-10 Denaro'])}${mi('marta','Parla',1163,472,['+5 Socialità','+5 Stress'])}${mi('esci','Esci',1720,390,[])}</div>${ui(7)}</section>
      <section class="sc e"><div class="st">${bg('terrazzo.jpg',-15,0,1950,1247,100,0,0,100)}${ombre}
        ${piedi('nicola-fronte.png',700,720,1.3,0,'e')}
        ${mi('pulisci','Pulisci',820,240,[])}${mi('guardaE','Guarda',300,330,['-5 Denaro'])}</div>${ui(9)}
        ${fineHTML('Dal primo<br>all’ultimo piano',10,11,'Nicola per tornare a casa attraversa una vetrina per la città, proprio sotto il simbolo di un lusso accessibile a pochi. Tra un parco pubblico gestito da privati e balconi privati esposti allo sguardo di tutti, Nicola si è chiesto: alla fine, chi può davvero godersi questo verde?')}</section>
      ${rivela('foto2',bg('foto2-disegno.jpg',-46,-279,2273,1531,87.57,-1.77,14.87,105.75),'foto2-foto.jpg',243,158.5,1433,920,[128.81,-5.98,-16.58,121.08],'La vegetazione del Bosco Verticale','La vegetazione presente sui balconi è stata posizionata seguendo specifici parametri, per garantirne la sopravvivenza. Il progetto ha insistito sullo studio di ogni singola pianta e sulle sue necessità e caratteristiche: un albero in natura è radicato nel terreno, mentre sul Bosco deve vivere in una posizione sopraelevata, esposto a condizioni ambientali differenti.')}
      <section class="sc foglie"><div class="st">${bg('missionebosco.jpeg',-7,0,1935,1247,100,0,0,100)}${ombre}
        <img class="secchio" src="${M}secchio-ritaglio.png" alt="Secchio"><img class="luce" src="${M}secchio-luce.svg" alt="">
        <span class="sec-n" aria-live="polite"><b>0</b>/5</span><button class="av sec-av" type="button" aria-label="Avanti"><img src="${MP}avanti.svg" alt=""></button>
        ${[['fo1','foglia','foglia-acero','Foglia d’acero'],['fo2','foglia','foglia-ginkgo','Foglia di ginkgo'],['fo3','foglia','foglia-quercia','Foglia di quercia'],['ramo-p','ramo','ramo-pianta','Ramo della pianta'],['ramo','ramo','ramo-rotto','Ramo rotto']]
          .map(([c,k,f,l])=>`<span class="tr ${c}" data-k="${k}" aria-label="${l}"><span class="og"><img src="${M+f}.png" alt="" draggable="false"><i style="--im:url(${M+f}.png)"></i></span></span>`).join('')}
        <img class="velo-r" src="${M}velo-foglie.svg" alt="">
        ${card('warn',1031,808,'<span class="t">Attenzione</span><span class="t rosso">Divieto modifiche</span>','Ramo rotto','Questo balcone è il biglietto da visita del palazzo, perciò è vietato apportare modifiche di alcun tipo, rischio sanzioni. All’uscita, abbi cura di segnalare il ramo rotto.','','ic-divieto.svg','dx')}</div>
        <div class="ui">${istr('Raccogli nel secchio gli elementi fuori posto')}${X}</div></section>
      <section class="sc mvid"><div class="st"><img class="vbg" src="${M}parco.jpg" alt="">${ombre}
        <div class="ft f1"><img src="${M}bam-sito.jpg" alt="Il sito della BAM, Biblioteca degli Alberi Milano"></div><div class="ft f2"><img src="${M}bam-aerea.jpg" alt="La Biblioteca degli Alberi vista dall’alto, con la scritta BAM Milano tagliata nel prato"></div></div>
        <div class="ui"><div class="cap">La Biblioteca degli Alberi viene presentata come una grande infrastruttura verde</div><button class="av" type="button" aria-label="Avanti"><img src="${MP}avanti.svg" alt=""></button><div class="bar"><i></i></div></div></section>
      <section class="sc rim"><div class="st"><img src="${M}parco.jpg" alt="" style="left:-215px;top:-37px;width:2703px;height:1352px;object-fit:cover"></div><span class="rim-v"></span>
        <div class="rim-b"><button class="rb gioco" type="button">Torna alla mappa</button><button class="rb vedi" type="button">Mostra inventario</button></div></section>
      <div class="dsc" aria-hidden="true"><div class="st"><span class="bgw"><img class="bg" alt=""></span><span class="vel"></span><img class="sh-t" src="${MP}ombra-alto.png" alt="">
        <span class="pp"><img class="fo-o" src="${PE}sagoma-nicola.svg" alt=""><img class="fo-b" src="${PE}sagoma-nicola.svg" alt=""><img class="fi" src="${PE}ritratto-nicola.svg" alt=""></span>
        <span class="ot vi"><img class="fo" src="${M}virginia-sagoma.svg" alt=""><img class="fi" src="${M}virginia-busto.svg" alt=""></span>
        <span class="ot lo"><img class="fo" src="${M}lorenzo-sagoma.svg" alt=""><img class="fi" src="${M}lorenzo-busto.svg" alt=""></span>
        <span class="ot ma"><img class="fo" src="${M}marta-sagoma.svg" alt=""><img class="fi" src="${M}marta-busto.svg" alt=""></span></div></div>
      <div class="ui"><div class="dlg"><div class="busto"><img class="o" src="${PE}sagoma-nicola.svg" alt=""><img class="p" src="${PE}ritratto-nicola.svg" alt=""></div>
        <div class="nm"><b></b><small></small></div><div class="bx"><div class="in"><div class="tx"></div></div><button class="av" type="button" aria-label="Avanti"><img src="${MP}avanti.svg" alt=""></button></div></div></div>`;
    document.body.append(el);
    const q=s=>el.querySelector(s),qa=s=>[...el.querySelectorAll(s)];
    const scala=()=>{el.style.setProperty('--sk',Math.max(innerWidth/1920,innerHeight/1247));el.style.setProperty('--mk',Math.min(innerWidth/1920,innerHeight/1247))};scala();addEventListener('resize',scala);
    // TESTI (Figma): chi parla e cosa dice; Nicola apre ogni dialogo
    const NIC=['nicola','Nicola','Addetto alle pulizie, 43 anni'];
    const SF={atrio:{src:M+'reception.jpg',st:'left:-453px;top:0;width:2682px;height:1247px',im:'height:100%;left:0;top:0;width:100%'},
      salotto:{src:M+'salotto-dlg.jpg',st:'left:-127px;top:-155px;width:2178px;height:1453px',im:'height:91.64%;left:5.11%;top:4.15%;width:91.63%'},
      cucina:{src:M+'cucina-dlg.jpg',st:'left:-4px;top:-192px;width:1924px;height:1439px',im:'height:100%;left:0;top:0;width:100%'}};
    const DIALOGHI={
      intro:{passi:[[...NIC,'Sono stato chiamato per fare delle pulizie nel lussuoso appartamento del Signor Carvalho, al Bosco Verticale. <b>Devo andare all’ultimo piano dell’edificio e sistemare il disordine.</b>']]},
      virginia:{sc:'atrio',chi:'vi',fx:null,passi:[[...NIC,'Buongiorno, sono stato chiamato per fare le pulizie nell’appartamento del signor Carvalho. Mi servirebbero le chiavi del suo appartamento.'],
        ['altro','Virginia','Receptionist','<b>Ecco qui le chiavi dell’appartamento dell’ultimo piano.</b> Prima di lasciarla, le pongo delle brevi raccomandazioni.'],
        ['altro','Virginia','Receptionist','<b>Nonostante i balconi siano adibiti ad uso privato, i residenti non possono potare o modificare le piante,</b> ogni aspetto di manutenzione e preservazione del bosco è gestito da un unico appaltatore esterno.'],
        ['altro','Virginia','Receptionist','Il sistema di irrigazione delle piante è automatizzato, quindi non c’è bisogno di innaffiare nulla. Per questo le chiedo, se fosse necessario, di <b>segnalare eventuali rami rotti, secchi o pericolanti ma di non toccarli, ci occuperemo noi di segnalarlo ai manutentori.</b>']]},
      lorenzo:{sc:'salotto',chi:'lo',fx:{so:3,m:-5},passi:[[...NIC,'Signor Carvalho, sono Nicola, sono qui da parte dell’impresa di pulizie che ha chiamato. Ha un appartamento splendido, le posso chiedere com’è vivere qui?'],
        ['altro','Lorenzo','Inquilino del Bosco Verticale','<b>Il salotto è il nostro spazio di relax, non è per niente facile trovare uno spazio così verde in centro città a Milano.</b> C’è da dire che il prezzo è alto.'],
        ['altro','Lorenzo','Inquilino del Bosco Verticale','<b>Sono circa 17.000 euro al metro quadro, più i circa 2000 euro al mese di spese ordinarie,</b> ma d’altronde con tutto questo verde, la fama della zona in cui mi trovo e l’opportunità di vivere in centro in una città del business come Milano, è fantastico.'],
        ['altro','Lorenzo','Inquilino del Bosco Verticale','Mi sento molto al sicuro in questo palazzo, sorvegliato sempre e protetto dalla sicurezza anche di notte, che fanno delle ronde sia dentro sia appena fuori dalla struttura, <b>anche se prima dicevano fosse una brutta zona l’hanno riqualificata per bene.</b>']]},
      marta:{sc:'cucina',chi:'ma',fx:{so:3,st:4},passi:[[...NIC,'La vista sul balcone è magnifica, come si trova in questo appartamento?'],
        ['altro','Marta','Inquilina del Bosco Verticale','Nonostante si è nel centro della città si ha la possibilità di vivere costantemente e quotidianamente il contatto con il verde. <b>L’idea di svegliarsi al mattino, aprire le finestre ed essere sul proprio terrazzo pieno di veri e propri alberi, nonostante sia il 26 esimo piano, non è da poco.</b>']]}};
    const FX={leggi:{st:5},guardaA:{st:5},schermo:{st:10},coima:{st:5},bam:{st:7},tende:{st:10},guardaE:{m:-5}};
    let punti=0,fatti=new Set(),dopo=null,cur='intro';
    const scheda=()=>{const s=CS.comm,c=CHARS.find(x=>x.id==='comm');if(!s||s.v===null)return;qa('.box .nm').forEach(x=>x.textContent=NAMES.comm);qa('.box .sb').forEach(x=>x.textContent=subOf(c));
      qa('.box .bars').forEach((b,i)=>{b.innerHTML=BARRE.html(s,'comm');BARRE.delta(b,'mn'+i)})};
    const conta=n=>{if(n!=null)punti=Math.max(punti,n);qa('.cnt').forEach(c=>{c.querySelector('b').textContent=punti;c.classList.remove('scatta');void c.offsetWidth;c.classList.add('scatta')})};
    let viste=new Set();   /* scene già viste: tornandoci, personaggi e scheda sono già lì (niente animazione d'ingresso) */
    const vai=n=>{cur=n;RACC.chiudi();qa('.sc').forEach(s=>{if(s.classList.contains(n))s.classList.toggle('torna',viste.has(n))});viste.add(n);qa('.sc').forEach(s=>s.classList.toggle('on',s.classList.contains(n)));
      const [ml,y]=fmtL(tNow).split(' ');qa('.date').forEach(d=>d.innerHTML=`${ml.slice(0,3)} <b>${y}</b>`);
      setTimeout(()=>{const f=q('.sc.on .mi:not(.fatto),.sc.on .xg,.sc.on .rb');if(f&&!q('.dlg.on'))f.focus({preventScroll:true})},700)};
    const effetto=fx=>{if(!fx)return;const s=CS.comm;for(const k in fx){M3.fx[k]+=fx[k];s[k]=Math.max(0,Math.min(100,s[k]+fx[k]))}requestAnimationFrame(scheda);renderTray()};
    const avviso=t=>{const a=q('.sc.on .avviso');if(!a)return;a.textContent=t;a.classList.add('on');clearTimeout(a._t);a._t=setTimeout(()=>a.classList.remove('on'),2200)};
    // dialoghi: scena a tutto schermo, Nicola a sinistra e l'altro a destra (come nella missione di Paolo)
    const dlg=q('.dlg'),dsc=q('.dsc');
    const battuta=(chi,nm,sb,tx)=>{dlg.querySelector('.nm b').textContent=nm;dlg.querySelector('.nm small').textContent=sb;dlg.classList.toggle('dx',chi==='altro');dlg.querySelector('.tx').innerHTML=NB(tx);dsc.dataset.parla=chi==='nicola'?'paolo':'altro';
      dlg.classList.add('on');setTimeout(()=>dlg.querySelector('.av').focus({preventScroll:true}),80)};
    let parlando=false,salto=0;const parla=(k,poi)=>{const D=DIALOGHI[k],scena=!!D.sc;parlando=true;const s0=salto;
      dsc.classList.toggle('on',scena);if(scena){const S=SF[D.sc],w=dsc.querySelector('.bgw'),b=dsc.querySelector('.bg');w.style.cssText=S.st;b.style.cssText=S.im;b.src=S.src;dsc.dataset.chi=D.chi}
      dlg.querySelector('.busto').style.display=scena?'none':'';
      let i=0;const avanti=()=>{if(i<D.passi.length){battuta(...D.passi[i++]);dopo=avanti;return}dsc.classList.remove('on');dopo=null;setTimeout(()=>{if(s0!==salto)return;parlando=false;if(poi)poi()},scena?350:0)};avanti()};
    dialogoOvunque(el,()=>parlando);avantiOvunque(el);
    dlg.querySelector('.av').onclick=()=>{dlg.classList.remove('on');const f=dopo;dopo=null;if(f)setTimeout(f,250)};
    /* la fonte va da sola nell'inventario di Nicola; poi = cosa succede dopo */
    const archivia=(da,poi)=>{const o=DOCS.find(x=>x.da===da);M3.presi.add(o.key);const n=punti+1;RACC.inMissione(el,da,'comm',o.img,()=>conta(n));if(poi)setTimeout(poi,700)};   /* la fonte vola dal personaggio nella cartella */
    /* interazioni col lucchetto: finché manca qualcosa nella scena il tasto è chiuso e spiega cosa fare */
    const CHIUSE={entraB:()=>fatti.has('schermo')&&fatti.has('virginia'),esci:()=>fatti.has('lorenzo')&&fatti.has('marta'),pulisci:()=>fatti.has('guardaE')};
    const blocchi=()=>{for(const k in CHIUSE)qa(`.mi[data-mi="${k}"]`).forEach(b=>b.classList.toggle('chiusa',!CHIUSE[k]()))};
    const chiusa=(b,txt,img,su=[])=>SCENA.vela(q('.sc.on'),[b,...su],{img:img||LUCCO,txt});
    /* Nicola cammina da un punto all'altro della scena: la figura di prima sfuma, quella nuova compare */
    const CAM=cammina(el,{
      a:{area:[[161,1247],[1267,450],[1810,450],[710,1247]]},   /* 20/12: il vialetto continua più su */
      a2:{area:[[1200,560],[1316,560],[1920,856],[1920,1088],[1200,737]],davanti:[[1144,[[1500,388],[1595,388],[1595,440],[1562,500],[1562,1150],[1535,1150],[1535,500],[1500,440]]]]},
      b:{ost:[[1000,778,52,24]],area:[[0,900],[60,900],[270,770],[440,790],[560,715],[650,640],[880,520],[1080,430],[1140,470],[1120,600],[1060,760],[1050,830],[1120,930],   /* 20/12: si gira anche nella hall tra ascensori e pianta */
        [1220,930],[1430,820],[1500,880],[1640,950],[1640,1120],[1400,1240],[1060,1247],[1045,1200],[1045,1080],[920,970],[740,885],[690,885],[470,985],[450,1040],[450,1247],[0,1247]]},
      d:{area:[[1110,696],[1100,615],[1390,600],[1410,560],[1590,560],[1595,640],[1576,700],[1576,870],[1644,926],[1638,1175],[1352,1175],[1340,1069],[1253,1019],[930,1013],[1010,870]],ost:[[1450,805,75,32],[1150,645,65,28]]},
      e:{area:[[420,640],[700,420],[900,380],[1000,440],[860,520],[800,600],[795,868],[600,751]]}},   /* 20/12: il terrazzo fino alla vetrata */()=>parlando);
    /* se chi gioca l'ha già spostato, resta dov'è */
    const posa=(sc,id)=>{if(CAM[sc].mosso)return;CAM[sc].usa(id);qa('.'+sc+' .per3[data-p]').forEach(p=>p.classList.toggle('via',p.dataset.p!==id))};
    // --- Scenario A: volantino e foto, poi verso l'ingresso
    const fineA=()=>{if(fatti.has('leggi')&&fatti.has('guardaA'))setTimeout(()=>{if(cur==='a')vai('a2')},900)};
    const fatto=k=>{fatti.add(k);qa(`.mi[data-mi="${k}"]`).forEach(b=>b.classList.add('fatto'));blocchi()};
    el.addEventListener('click',e=>{const b=e.target.closest('.mi');if(!b||b.classList.contains('fatto')||dlg.classList.contains('on')||SCENA.giu)return;const k=b.dataset.mi;
      /* prima Nicola ci arriva a piedi, poi parte l'interazione; i tasti col lucchetto e l'ascensore rispondono subito */
      if(CAM[cur]&&!b.classList.contains('chiusa')){const da=cur;CAM[cur].verso(VICINO_A[k]||b,()=>{if(cur===da&&!b.classList.contains('fatto')&&!parlando&&!SCENA.giu)premi(b,k)},PERSONE[k]);return}premi(b,k)});
    const PERSONE={virginia:[715,1235],lorenzo:[1450,800],marta:[1150,640]};   /* piedi delle persone con cui si parla: Nicola si mette al loro fianco e le guarda */
    const VICINO_A={leggi:[640,860],guardaA:[1350,820],entraA:[1330,600],schermo:[1010,500],entraB:[610,735],virginia:[880,955],lorenzo:[1400,820],marta:[1170,660],esci:[1520,580],guardaE:[520,640],pulisci:[760,580]};
    const premi=(b,k)=>{
      if(k==='leggi'){vai('vol');return}
      if(k==='guardaA'){apriRivela('fotoa');return}
      if(k==='entraA'){fatto(k);vai('b');return}
      if(k==='schermo'){vai('tel');return}
      if(k==='virginia'){parla('virginia',()=>{fatto('virginia');posa('b','b2');archivia(k)});return}
      if(k==='entraB'){if(!(fatti.has('schermo')&&fatti.has('virginia'))){chiusa(b,'L’ascensore ora è occupato.<br>Nell’attesa, dai un’occhiata al piano terra.','<img src="immagini/gioco/missione-nicola/ascensore-porta.png" alt="">',[q('.asc-luce')]);return}fatto(k);ascensore();return}
      if(k==='coima'||k==='bam'||k==='tende'){if(piano!==10){avviso('Prima premi il piano 10');return}vai({coima:'fa',bam:'fb',tende:'fc'}[k]);focusK=k;return}
      if(k==='lorenzo'||k==='marta'){parla(k,()=>{fatto(k);posa('d',k==='marta'?'d3':'d2');effetto(DIALOGHI[k].fx);archivia(k)});return}
      if(k==='esci'){if(!(fatti.has('lorenzo')&&fatti.has('marta'))){chiusa(b,'Lorenzo e Marta hanno ancora qualcosa da raccontarti.<br>Prima di uscire, completa le interazioni rimanenti in questa stanza.');return}fatto(k);vai('e');return}
      if(k==='guardaE'){apriRivela('foto2');return}
      if(k==='pulisci'){if(!fatti.has('guardaE')){chiusa(b,'Prima di pulire dai un’occhiata al terrazzo.<br>Completa l’interazione rimanente qui fuori.');return}apriFoglie();return}};
    {const T=q('.tel'),B=T.querySelector('.tel-box');let aperto=-1;
      const chiudiTB=()=>{B.hidden=true;aperto=-1;T.querySelectorAll('.tel-h').forEach(h=>h.classList.remove('sel'))};
      const apriTB=i=>{if(aperto===i){chiudiTB();return}aperto=i;const h=PANNELLO[i];B.querySelector('h4').textContent=h.t;B.querySelector('p').innerHTML=NB(h.x).replace(/\s+(\S+)$/,'\u00a0$1');   /* niente parole sole a fine riga */
        T.querySelectorAll('.tel-h').forEach((b,j)=>b.classList.toggle('sel',j===i));B.style.top=Math.max(110,Math.min(1247-460,h.r[1]+h.r[3]/2-150))+'px';
        B.hidden=false;B.classList.remove('entra');void B.offsetWidth;B.classList.add('entra')};
      T.addEventListener('click',e=>{const h=e.target.closest('.tel-h');if(h){e.stopPropagation();apriTB(+h.dataset.h);return}
        if(aperto>=0&&!e.target.closest('.xg')){e.stopPropagation();if(!e.target.closest('.tel-box'))chiudiTB()}});
      T.addEventListener('keydown',e=>{if(e.key==='Escape'&&aperto>=0){e.stopPropagation();e.preventDefault();chiudiTB()}});
      new MutationObserver(()=>{if(!T.classList.contains('on'))chiudiTB()}).observe(T,{attributes:true,attributeFilter:['class']})}
    // tasto X grigio delle schermate in primo piano
    let focusK=null;
    el.addEventListener('click',e=>{const x=e.target.closest('.xg');if(!x)return;const sc=x.closest('.sc');
      if(sc.classList.contains('vol')){if(!fatti.has('leggi')){fatto('leggi');effetto(FX.leggi);vai('a');archivia('leggi',fineA)}else vai('a');return}
      if(sc.classList.contains('fotoa')){if(!sc.classList.contains('vista'))return;fatto('guardaA');effetto(FX.guardaA);vai('a');archivia('guardaA',fineA);return}
      if(sc.classList.contains('tel')){vai('b');if(!fatti.has('schermo')){fatto('schermo');posa('b','b2');effetto(FX.schermo);archivia('schermo')}return}
      if(sc.classList.contains('fcs')){const k=focusK;vai('c');if(k&&!fatti.has(k)){fatto(k);effetto(FX[k]);archivia(k,()=>{
          if(cur==='c'&&['coima','bam','tende'].every(z=>fatti.has(z))){const t=kp(26);t.classList.add('pronto');t.tabIndex=0;t.focus({preventScroll:true})}})}return}   /* dopo l'ultimo focus si accende il 26 */
      if(sc.classList.contains('foto2')){if(!sc.classList.contains('vista'))return;if(!fatti.has('guardaE')){fatto('guardaE');vai('e');effetto(FX.guardaE);archivia('guardaE')}else vai('e');return}
      if(sc.classList.contains('foglie')){if(!sc.classList.contains('pulito'))return;fatto('pulisci');conta(11);vai('e');setTimeout(fine,700);return}});
    // --- ascensore (Scenario C): il display sale fino al decimo piano; dopo i tre focus si preme 26
    const disp=q('.disp.vivo');let salT=0;
    const sali=(da,a,poi,ms=140)=>{clearInterval(salT);let n=da;disp.textContent=n;salT=setInterval(()=>{n++;disp.textContent=n;if(n>=a){clearInterval(salT);if(poi)setTimeout(poi,500)}},ms)};
    /* si entra al piano 0: prima si preme il 10 (l'ascensore sale e si fermano davanti alla vetrata), poi, dopo i tre focus, il 26 */
    /* dal piano 0 al 10 la vetrata resta grigia (al piano 0 non si vede niente) e solo arrivati al 10 compare la vista; dal 10 al 26 dietro la vetrata parte il video. Il display va allo stesso passo */
    const SAL=q('.sale-v'),vidSal=()=>{try{SAL.currentTime=0;const p=SAL.play();if(p)p.catch(()=>{})}catch(_){}};
    const salita=poi=>{const C=q('.sc.c');C.classList.add('sale');sali(0,10,()=>{C.classList.remove('sale');poi()},400)};
    const aTerra=()=>{const C=q('.sc.c');C.classList.add('fermo');C.classList.remove('sale','sale2');SAL.pause();try{SAL.currentTime=0}catch(_){}};
    let piano=0;const kp=n=>q(`.kpad.vivo .kp[data-p="${n}"]`);
    const ascensore=()=>{piano=0;aTerra();vai('c');const t=kp(10);t.classList.add('pronto');t.tabIndex=0;setTimeout(()=>t.focus({preventScroll:true}),900)};
    q('.kpad.vivo').addEventListener('click',e=>{const t=e.target.closest('.kp.su');if(!t||SCENA.giu)return;const p=+t.dataset.p;
      if(p===10){if(piano!==0)return;piano=-1;t.classList.remove('pronto');t.classList.add('premuto');salita(()=>{piano=10;q('.sc.c').classList.remove('fermo')});return}
      if(piano!==10){avviso(piano===0?'Prima premi il piano 10':'L’ascensore sta salendo');return}
      if(!t.classList.contains('pronto')){avviso('Prima guarda fuori dalla vetrata');return}
      kp(10).classList.remove('premuto');t.classList.remove('pronto');t.classList.add('premuto');piano=-1;const C=q('.sc.c');vidSal();C.classList.add('sale2');sali(10,26,()=>{vai('d');setTimeout(()=>{C.classList.remove('sale2');SAL.pause()},600)},250)});   /* dal 10 al 26: il video (4 s) */
    // --- foto da rivelare: si trascina il cerchio sul disegno e sotto compare la foto (Figma: Foto A / Foto2)
    const apriRivela=rivelaMotore(el,n=>vai(n));
    // --- foglie (Figma: Foglie1-4): si trascinano nel secchio; il ramo rotto non si tocca
    const FO=q('.foglie'),fst=FO.querySelector('.st'),SECCHIO=[1470,740,1790,1180];
    /* cinque elementi (Figma 232:6594 → 6670): tre foglie e due rami; il numero sul secchio li conta. Al primo ramo compare il DIVIETO; a 5/5 si esce con la X */
    const FOG=[...FO.querySelectorAll('.tr')],nS=FO.querySelector('.sec-n');
    const contaS=()=>{const n=FOG.filter(x=>x.classList.contains('preso')).length;nS.querySelector('b').textContent=n;nS.classList.toggle('tutto',n===FOG.length);
      if(n===FOG.length&&!FO.classList.contains('allerta')&&!FO.classList.contains('pulito')){FO.classList.add('pulito');setTimeout(()=>{if(cur==='foglie'&&FO.classList.contains('pulito'))FO.querySelector('.sec-av').focus({preventScroll:true})},500)}};   /* 5/5: compare la freccia accanto al secchio, si va avanti quando si vuole */
    FO.querySelector('.sec-av').addEventListener('click',e=>{e.stopPropagation();if(FO.classList.contains('pulito'))FO.querySelector('.xg').click()});
    const nelSecchio=t=>{t.classList.remove('su');t.classList.add('preso');FO.classList.remove('trascina','mira')};
    const metti=t=>{if(t.dataset.k==='ramo'&&!t.dataset.avvisato){t.dataset.avvisato=1;FO.dataset.ramo=1;t.classList.add('su','sospeso');FO.classList.add('allerta','mira','trascina');setTimeout(()=>FO.querySelector('.ic-ok').focus({preventScroll:true}),400);return}nelSecchio(t);contaS()};
    /* nel box del ramo rotto: freccia per andare avanti (si chiude anche cliccando ovunque) */
    {const w=FO.querySelector('.icard.warn');w.insertAdjacentHTML('beforeend',`<button class="av ic-ok" type="button" aria-label="Ho capito"><img src="${MP}avanti.svg" alt=""></button>`);
      w.querySelector('.ic-ok').addEventListener('click',e=>{e.stopPropagation();if(FO.classList.contains('allerta'))chiudiAvviso()})}
    const chiudiAvviso=()=>{FO.classList.remove('allerta');const t=FO.querySelector('.tr.sospeso');if(t){t.classList.remove('sospeso');nelSecchio(t)}contaS()};
    const apriFoglie=()=>{FO.classList.remove('pulito','allerta','trascina','mira','tocca');delete FO.dataset.ramo;FOG.forEach(t=>{t.classList.remove('preso','su','sospeso');t.style.translate='';delete t.dataset.avvisato});contaS();vai('foglie')};
    /* schermi più alti che larghi: i bordi della scena restano fuori, il ramo rotto rientra di quanto serve */
    const taglio=()=>{const k=Math.max(innerWidth/1920,innerHeight/1247);FO.style.setProperty('--tagl',Math.max(0,(1920-innerWidth/k)/2)+'px')};taglio();addEventListener('resize',taglio);
    {let tr=null,p0=null,o0=null;
      const scena=e=>{const r=fst.getBoundingClientRect();return [(e.clientX-r.left)/r.width*1920,(e.clientY-r.top)/r.height*1247]};
      const sopra=([x,y])=>x>SECCHIO[0]&&x<SECCHIO[2]&&y>SECCHIO[1]&&y<SECCHIO[3];
      fst.addEventListener('pointerdown',e=>{if(FO.classList.contains('allerta')){chiudiAvviso();return}const t=e.target.closest('.tr:not(.preso)');if(!t||e.button!==0)return;e.preventDefault();
        tr=t;p0=scena(e);o0=[0,0];t.classList.add('su');FO.classList.add('trascina','tocca');try{fst.setPointerCapture(e.pointerId)}catch(_){}});
      fst.addEventListener('pointermove',e=>{if(!tr)return;const p=scena(e);tr.style.translate=`${o0[0]+p[0]-p0[0]}px ${o0[1]+p[1]-p0[1]}px`;FO.classList.toggle('mira',sopra(p))});
      const lascia=e=>{if(!tr)return;const t=tr;tr=null;if(e.type==='pointerup'&&sopra(scena(e))){metti(t);return}
        FO.classList.remove('mira','trascina');t.classList.remove('su');t.style.translate=''};   /* fuori dal secchio: torna dov'era */
      fst.addEventListener('pointerup',lascia);fst.addEventListener('pointercancel',lascia)}
    FO.addEventListener('keydown',e=>{if((e.key==='Escape'||e.key==='Enter'||e.key===' ')&&FO.classList.contains('allerta')){e.stopPropagation();e.preventDefault();chiudiAvviso();return}
      const t=e.target.closest&&e.target.closest('.tr:not(.preso)');if(t&&(e.key==='Enter'||e.key===' ')){e.preventDefault();metti(t)}});
    FOG.forEach(t=>{t.tabIndex=0;t.setAttribute('role','button')});
    // --- fine: il riquadro MISSIONE COMPLETATA sul terrazzo, poi i rimandi
    const fine=()=>{q('.e').classList.add('finita');q('.e .fmw').classList.add('on');setTimeout(()=>q('.fm3-av').focus({preventScroll:true}),700)};
    /* video finale (Figma: Fine Missione, BAM): se c'è immagini/gioco/missione-nicola/video.mp4 parte quello, altrimenti le immagini del Figma si muovono come un video */
    const video=()=>{vai('mvid');const V=q('.mvid');let ok=false;const avanti=()=>{if(ok)return;ok=true;vai('rim');setTimeout(()=>q('.rim .gioco').focus({preventScroll:true}),400)};
      const v=document.createElement('video');v.src=M+'video.mp4';v.playsInline=true;v.autoplay=true;
      v.onerror=()=>{v.remove();V.classList.add('gira');setTimeout(()=>V.classList.add('cap-on'),2600);setTimeout(avanti,12000)};
      v.onended=avanti;v.onloadeddata=()=>{V.style.setProperty('--dur',(v.duration||12)+'s');V.classList.add('gira');V.querySelector('.st').style.visibility='hidden'};
      V.prepend(v);V.querySelector('.av').onclick=()=>{v.pause();avanti()}};
    q('.fm3-av').onclick=video;
    const chiudi=()=>{el.classList.remove('on');document.body.classList.remove('g-in-miss');M3.done=true;
      MISS.alza(['sing']);
      pending=null;call.id=null;updateLock();selected=null;renderHighlights();
      setTime(tNow);renderTray();drawPins();if(!pending&&!ended)setPlay(true);setTimeout(()=>{qa('.sc').forEach(s=>s.classList.remove('on'));const v=q('.mvid video');if(v)v.remove()},600)};
    q('.rim .gioco').onclick=chiudi;
    q('.rim .vedi').onclick=()=>{window.__invPoi=1;chiudi();setTimeout(()=>{window.openInventario&&openInventario('comm');window.__invPoi=0},350)};
    window.openMissione3=()=>{if(el.classList.contains('on'))return;parlando=false;for(const k in CAM)CAM[k].reset();punti=0;fatti=new Set();M3.presi.clear();viste=new Set();DOCS.forEach(o=>MISS.visti.delete(o.key));if(SCENA.giu)SCENA.giu();posa('b','b1');posa('d','d1');const V=q('.mvid');V.classList.remove('gira','cap-on');V.querySelector('.st').style.visibility='';qa('.mi').forEach(b=>b.classList.remove('fatto'));blocchi();q('.e').classList.remove('finita');q('.e .fmw').classList.remove('on');
      qa('.kpad.vivo .kp.su').forEach(t=>{t.classList.remove('pronto','premuto');t.tabIndex=-1});disp.textContent='0';piano=0;aTerra();conta();scheda();
      setPlay(false);el.classList.add('on');document.body.classList.add('g-in-miss');vai('intro');const s0=salto;setTimeout(()=>{if(s0===salto)parla('intro',()=>vai('a'))},500)};
    const oc=onCharClick;onCharClick=function(id){if(pending&&pending.key===KEY&&id==='comm'){openMissione3();return}return oc(id)};
    el.addEventListener('keydown',e=>{if(e.key==='Escape')e.stopPropagation()});
    /* Esc: la missione si salta e si arriva dritti alla finestra MISSIONE COMPLETATA sul terrazzo (le fonti della missione finiscono nella cartella) */
    addEventListener('keydown',e=>{if(e.key!=='Escape'||!el.classList.contains('on')||q('.e .fmw.on')||cur==='mvid'||cur==='rim'||q('.foglie.allerta')||document.querySelector('.inv.on,.g-dev.on'))return;
      e.preventDefault();e.stopImmediatePropagation();if(SCENA.giu){SCENA.giu();return}salto++;clearInterval(salT);aTerra();dlg.classList.remove('on');dopo=null;parlando=false;dsc.classList.remove('on');
      DOCS.forEach(o=>M3.presi.add(o.key));['leggi','guardaA','entraA','schermo','virginia','entraB','coima','bam','tende','lorenzo','marta','esci','guardaE','pulisci'].forEach(fatto);
      vai('e');conta(11);setTimeout(fine,300)},true);
  }
