  // ===== MISSIONE DI GIOVANNA (Figma, pagina CONTENUTI X PROTOTIPO: immagine della stanza e i due frame "INTERAZIONE - task simulata")
  //   Giugno 2025: il proprietario vende, Giovanna cerca casa a Porta Nuova sul computer e scopre che non può permettersi nulla.
  //   La stanza è la stessa dello scenario passivo. TESTI SEGNAPOSTO (da rivedere): dialoghi, descrizioni delle zone tranne il Quartiere A5, effetti sulle barre
  {
    const G='immagini/gioco/missione-giovanna/',MP='immagini/gioco/missione-paolo/',MN='immagini/gioco/missione-nicola/',PE='immagini/gioco/personaggi/',TRIG=ym('2025-06'),KEY='missione-giovanna';
    const M5=window.M5={done:false,fx:{st:0,m:0,so:0}};
    TASKS[KEY]={ask:'Devo trovare una nuova casa entro la fine dell’anno.'};
    const MISS=window.MISS;
    const pe=processEvents;processEvents=function(live){pe(live);
      if(M5.done&&tNow>=TRIG&&CS.asso&&CS.asso.v!==null&&!CS.asso._mx){const s=CS.asso;s._mx=1;for(const k of ['st','m','so'])s[k]=Math.max(0,Math.min(100,s[k]+M5.fx[k]))}};
    /* la chiamata: a giugno 2025 la timeline si ferma e il condominio si accende (come per Nicola) */
    const chiama=()=>{if(M5.done||!started||!(window.M3&&M3.done))return;
      if(pending&&pending.key===KEY&&tNow<TRIG-1e-6){pending=null;call.id=null;updateLock();renderTray();drawPins();return}
      if(!pending&&tNow>=TRIG-1e-6&&CS.asso&&CS.asso.v!==null){tNow=TRIG;startCall('asso',KEY);selected='condominio';renderHighlights();renderTimeline&&renderTimeline()}};
    const rt=renderTimeline;renderTimeline=function(){rt();chiama()};
    /* le cinque zone della mappa nel computer (coordinate del frame 1920 × 1247). Il contorno del Quartiere A5 è quello del Figma, le altre zone sono ricalcate sugli isolati della mappa (20/12/2026).
       lato: da che parte del contorno compare la scheda; ax/ay: punto indicato dalla punta della scheda */
    const ZONE=[
      {k:'aulenti',nome:'Piazza Aulenti',prezzo:'180.000/m2',perche:'Lo spazio non è residenziale',tag:'Spazio non residenziale',foto:'mini-aulenti.jpg',mini:'mini-aulenti.jpg',lato:'dx',ax:1110,ay:630,
        pt:'835,537 882,511 920,511 944,531 992,560 1044,587 1110,630 1094,670 1012,648 998,636 894,640 872,636 825,579 840,556',
        txt:'Intorno alla piazza ci sono solo uffici, sedi di banche e negozi: le torri sono state costruite per il lavoro e per lo shopping, non per abitarci.'},
      {k:'a2',nome:'Quartiere A2',prezzo:'100.000/m2',perche:'Lo spazio è di proprietà di capitali esteri',tag:'Capitali esteri',foto:'mini-quartiere.jpg',mini:'mini-quartiere.jpg',lato:'sx',ax:1322,ay:405,
        pt:'1382,326 1405,299 1428,317 1409,349 1419,373 1414,401 1414,432 1407,470 1382,469 1358,444 1322,411 1376,335',
        txt:'L’intero complesso appartiene a un fondo d’investimento straniero: gli appartamenti si affittano solo con contratti brevi, a prezzi pensati per manager e studenti fuori sede.'},
      {k:'a1',nome:'Quartiere A1',prezzo:'80.000/m2',perche:'Questi immobili eccedono il tuo budget',tag:'Opzione fuori budget',foto:'mini-quartiere.jpg',mini:'mini-quartiere.jpg',lato:'sx',ax:1215,ay:655,
        pt:'1243,600 1250,544 1326,538 1308,606 1296,640 1281,705 1215,661 1232,613',
        txt:'Appartamenti nuovi in classe A, con portineria a tutte le ore e palestra condominiale. Il canone di un bilocale supera da solo quello che Giovanna guadagna in un mese.'},
      {k:'a5',nome:'Quartiere A5',prezzo:'80.000/m2',perche:'Questi immobili eccedono il tuo budget',tag:'Opzione fuori budget',foto:'foto-a5.jpg',mini:'mini-quartiere.jpg',lato:'sx',ax:1351,ay:689,
        pt:'1351,756 1394,598 1514,633 1455,750 1430,783 1412,770 1398,770 1377,774',
        txt:'Negli ultimi dieci anni, con il completamento del piano di riqualificazione Garibaldi-Porta Nuova, questa zona ha visto un aumento del 50% nel costo degli affitti, a seguito dell’acquisizione da parte della società Hines'},
      {k:'c3',nome:'Quartiere C3',prezzo:'150.000/m2',perche:'Lo spazio è di proprietà di capitali esteri',tag:'Capitali esteri',foto:'mini-quartiere.jpg',mini:'mini-quartiere.jpg',lato:'sx',ax:1116,ay:860,
        pt:'1122,770 1194,788 1285,846 1307,894 1262,933 1228,955 1178,932 1122,901 1116,840',
        txt:'Gli edifici sono stati comprati da un fondo sovrano straniero: sono diventati uffici e residenze di lusso, e qui non resta nessun appartamento in affitto per chi ci abitava.'}];
    const TOT=ZONE.length,FX_ZONA={st:2};
    const NOME=()=>NAMES.asso,SB=()=>{const c=CHARS.find(x=>x.id==='asso');return c?subOf(c):''};
    const DIALOGHI={
      intro:['Accanto al condominio stanno costruendo un nuovo edificio: <b>la mattina non entra più la luce e la casa vale sempre meno.</b> Voglio trasferirmi, ma non andarmene dal quartiere in cui sono cresciuta.',   /* allineato alla finestra della missione (Figma 2681:14358); TESTO DA CONFERMARE */
        'Sul computer c’è un sito di annunci con la mappa di Porta Nuova. Proviamo a cercare qualcosa qui vicino, <b>che costi quanto posso spendere ogni mese</b>.'],
      fine:['Niente. <b>Nessuna di queste case è alla mia portata</b>, e molte non sono nemmeno in affitto.',
        'Il quartiere dove ho vissuto per vent’anni <b>non è più fatto per chi ci abita</b>.']};
    const el=document.createElement('div');el.className='g-mis m5';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','Missione di Giovanna');
    const mi=(id,tipo,l,t,fx)=>`<button class="mi" type="button" data-mi="${id}" style="left:${l}px;top:${t}px"><span class="lb">${tipo}</span><span class="fx">${fx.join('<br>')}</span></button>`;
    const ombre=`<img class="sh-b" src="${MP}ombra-basso.png" alt=""><img class="sh-t" src="${MP}ombra-alto.png" alt="">`;
    const box=`<div class="box"><span class="sh"></span><div class="bd"><div><div class="nm"></div><div class="sb"></div><span class="fc-inv" role="button" tabindex="0" data-inv="asso" aria-label="Inventario di Giovanna"><img src="immagini/gioco/inventario/folder.svg" alt=""></span></div><div class="lo"><div class="bars" style="align-self:stretch"></div></div></div></div>`;
    const cnt=`<div class="cnt"><span><b>0</b>/${TOT}</span></div>`;
    const stanza=`<img class="bgst" src="${G}stanza.jpg" alt="Il soggiorno di Giovanna, con il computer sul tavolo" style="left:0;top:-20px;width:1920px;height:1288px">`;
    el.innerHTML=`
      <section class="sc casa"><div class="st">${stanza}${ombre}${mi('pc','Usa',716,700,['Cerca casa'])}</div>
        <div class="ui"><div class="date"></div>${box}${cnt}</div>${fineHTML('Il nuovo edificio<br>accanto a casa',0,TOT,'Giovanna si è resa conto che cercare una nuova abitazione a Porta Nuova è impossibile: prezzi troppo alti e appartamenti lasciati vuoti, più utili come investimenti che come luoghi da abitare. Di fronte a un quartiere sempre meno accessibile, Giovanna è costretta a cercare casa altrove.')}</section>
      <section class="sc pc"><div class="st fondo">${stanza}<span class="vela"></span><img class="sh-t" src="${MP}ombra-alto.png" alt=""></div>
        <div class="st schermo"><span class="lap"></span><img class="cam" src="${G}camera.svg" alt="">
          <div class="scr"><img class="map" src="${G}mappa.jpg" alt="Mappa di Porta Nuova"><svg class="zone" viewBox="0 0 1920 1247" aria-label="Zone della mappa">${ZONE.map((z,i)=>`<polygon points="${z.pt}" data-z="${i}" tabindex="0" role="button" aria-label="${z.nome}"/>`).join('')}</svg>
            <span class="scuro"></span><span class="ombra-p"></span>
            <div class="pan"><h3>Milano<br>Porta Nuova</h3><p class="sot">Trova la tua nuova casa dei sogni <br>in pochi click!</p><h4>Cronologia</h4><div class="crono"><ul></ul><span class="sfuma"></span></div></div></div>
          <div class="bud"><span class="bsh"></span><div class="bin"><span class="bv"><img src="${G}borsa.svg" alt=""><b>1.200€/M2</b></span><span class="bt">Budget mensile</span></div></div>
          <div class="gcard" hidden><span class="gsh"></span><div class="gin"><img class="gph" alt=""><h4></h4><div class="gtags"><span class="r"></span><span class="n"></span></div><p></p></div>
            <img class="gpt" src="${G}punta-dx.svg" alt=""><button class="gav" type="button" aria-label="Chiudi la scheda"><img src="${G}avviso.svg" alt=""></button><button class="av gva" type="button" aria-label="Avanti, chiudi la scheda"><img src="${MP}avanti.svg" alt=""></button></div>
          <img class="mens" src="${G}mensola.svg" alt=""></div>
        <div class="ui"><div class="istr">Cerca una casa sulla mappa</div><button class="xg" type="button" aria-label="Chiudi il computer"><img src="immagini/gioco/interfaccia/cmd-x-grigio.svg" alt=""></button>${cnt}</div></section>
      <div class="ui"><div class="dlg"><div class="busto"><img class="o" src="${PE}ritratto-giovanna.svg" alt=""><img class="p" src="${PE}ritratto-giovanna.svg" alt=""></div>
        <div class="nm"><b></b><small></small></div><div class="bx"><div class="in"><div class="tx"></div></div><button class="av" type="button" aria-label="Avanti"><img src="${MP}avanti.svg" alt=""></button></div></div></div>`;
    document.body.append(el);
    const q=s=>el.querySelector(s),qa=s=>[...el.querySelectorAll(s)];
    const scala=()=>{el.style.setProperty('--sk',Math.max(innerWidth/1920,innerHeight/1247));el.style.setProperty('--mk',Math.min(innerWidth/1920,innerHeight/1247))};scala();addEventListener('resize',scala);
    q('.fm3-txt').innerHTML=`<p><b>${TOT}</b> zone controllate</p><p><b>0</b> case alla sua portata</p>`;
    let viste=new Set(),fatte=[],cur='casa',scelta=-1;
    const scheda=()=>{const s=CS.asso;if(!s||s.v===null)return;qa('.box .nm').forEach(x=>x.textContent=NOME());qa('.box .sb').forEach(x=>x.textContent=SB());
      qa('.box .bars').forEach((b,i)=>{b.innerHTML=BARRE.html(s,'asso');BARRE.delta(b,'m5'+i)})};
    const conta=()=>qa('.cnt').forEach(c=>{c.querySelector('b').textContent=fatte.length;c.classList.remove('scatta');void c.offsetWidth;c.classList.add('scatta')});
    const vai=n=>{cur=n;RACC.chiudi();qa('.sc').forEach(s=>{if(s.classList.contains(n))s.classList.toggle('torna',viste.has(n))});viste.add(n);qa('.sc').forEach(s=>s.classList.toggle('on',s.classList.contains(n)));
      const [ml,y]=fmtL(tNow).split(' ');qa('.date').forEach(d=>d.innerHTML=`${ml.slice(0,3)} <b>${y}</b>`);
      setTimeout(()=>{const f=q('.sc.on .mi:not(.fatto),.sc.on .zone polygon:not(.vista),.sc.on .xg');if(f&&!q('.dlg.on'))f.focus({preventScroll:true})},700)};
    const effetto=fx=>{const s=CS.asso;if(!fx||!s)return;for(const k in fx){M5.fx[k]+=fx[k];s[k]=Math.max(0,Math.min(100,s[k]+fx[k]))}requestAnimationFrame(scheda);renderTray()};
    // dialoghi: solo Giovanna, col suo ritratto a sinistra
    const dlg=q('.dlg');let dopo=null,parlando=false,salto=0;
    const parla=(k,poi)=>{const P=DIALOGHI[k];parlando=true;el.classList.add('parla');const s0=salto;let i=0;
      const avanti=()=>{if(i<P.length){dlg.querySelector('.nm b').textContent=NOME();dlg.querySelector('.nm small').textContent=SB();dlg.querySelector('.tx').innerHTML=NB(P[i++]);dlg.classList.add('on');dopo=avanti;setTimeout(()=>dlg.querySelector('.av').focus({preventScroll:true}),80);return}
        dopo=null;if(s0!==salto)return;parlando=false;el.classList.remove('parla');if(poi)poi()};avanti()};
    dialogoOvunque(el,()=>parlando);avantiOvunque(el);
    dlg.querySelector('.av').onclick=()=>{dlg.classList.remove('on');const f=dopo;dopo=null;if(f)setTimeout(f,250)};
    // il computer
    const card=q('.gcard'),ul=q('.crono ul');
    const voce=(z,ora)=>`<li class="${ora?'ora':''}"><span class="mn"><img src="${G+z.mini}" alt=""><img class="dv" src="${G}divieto-bianco.svg" alt=""></span><span class="tt"><b>${z.nome}</b><i>${z.prezzo}</i><em>${z.perche}</em></span></li>`;
    const cronologia=()=>{ul.innerHTML=[...fatte].reverse().map((i,n)=>voce(ZONE[i],n===0&&scelta===i)).join('')};
    const chiudiScheda=()=>{card.hidden=true;q('.pc').classList.remove('scheda');scelta=-1;qa('.zone polygon').forEach(p=>p.classList.remove('sel'));cronologia();if(fatte.length===TOT)setTimeout(finePc,400)};
    const apriZona=i=>{const z=ZONE[i];if(scelta===i){chiudiScheda();return}scelta=i;
      qa('.zone polygon').forEach((p,j)=>p.classList.toggle('sel',j===i));
      const nuova=!fatte.includes(i);if(nuova){fatte.push(i);q(`.zone polygon[data-z="${i}"]`).classList.add('vista');conta();effetto(FX_ZONA)}
      card.querySelector('.gph').src=G+z.foto;card.querySelector('.gph').alt=z.nome;card.querySelector('h4').textContent=z.nome;
      card.querySelector('.gtags .r').textContent=z.tag;card.querySelector('.gtags .n').textContent=z.prezzo;card.querySelector('p').textContent=z.txt;
      card.classList.toggle('dx',z.lato==='dx');card.style.left=(z.lato==='dx'?z.ax+37:z.ax-425)+'px';card.style.top=(z.ay-222)+'px';
      card.hidden=false;card.classList.remove('entra');void card.offsetWidth;card.classList.add('entra');q('.pc').classList.add('scheda');cronologia();
      setTimeout(()=>card.querySelector('.gva').focus({preventScroll:true}),60)};
    qa('.zone polygon').forEach(p=>{p.onclick=()=>apriZona(+p.dataset.z);p.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();apriZona(+p.dataset.z)}})});
    q('.gav').onclick=chiudiScheda;q('.gva').onclick=chiudiScheda;
    q('.scuro').onclick=chiudiScheda;
    q('.pc .xg').onclick=()=>{if(!card.hidden){chiudiScheda();if(fatte.length===TOT)return}vai('casa')};
    /* fine: tutte e cinque le zone viste. Si torna nella stanza, Giovanna tira le somme, poi la finestra MISSIONE COMPLETATA */
    const finePc=()=>{if(cur!=='pc')return;vai('casa');q('.mi[data-mi="pc"]').classList.add('fatto');setTimeout(()=>parla('fine',()=>{effetto({so:-3});q('.casa').classList.add('finita');q('.casa .fmw').classList.add('on');setTimeout(()=>q('.fm3-av').focus({preventScroll:true}),700)}),900)};
    q('.mi[data-mi="pc"]').onclick=e=>{const b=e.currentTarget;if(b.classList.contains('fatto')||parlando)return;vai('pc')};
    const chiudi=()=>{el.classList.remove('on');document.body.classList.remove('g-in-miss');M5.done=true;
      pending=null;call.id=null;updateLock();selected=null;renderHighlights();
      setTime(tNow);renderTray();drawPins();if(!pending&&!ended)setPlay(true);setTimeout(()=>qa('.sc').forEach(s=>s.classList.remove('on')),600)};
    q('.fm3-av').onclick=chiudi;
    window.openMissione5=()=>{if(el.classList.contains('on'))return;salto++;parlando=false;el.classList.remove('parla');dopo=null;dlg.classList.remove('on');fatte=[];scelta=-1;viste=new Set();M5.fx={st:0,m:0,so:0};
      card.hidden=true;q('.pc').classList.remove('scheda');qa('.zone polygon').forEach(p=>p.classList.remove('vista','sel'));cronologia();conta();
      q('.mi[data-mi="pc"]').classList.remove('fatto');q('.casa').classList.remove('finita');q('.casa .fmw').classList.remove('on');scheda();
      setPlay(false);el.classList.add('on');document.body.classList.add('g-in-miss');vai('casa');const s0=salto;setTimeout(()=>{if(s0===salto)parla('intro')},700)};
    const oc=onCharClick;onCharClick=function(id){if(pending&&pending.key===KEY&&id==='asso'){openMissione5();return}return oc(id)};
    /* Esc: la missione si salta e si arriva dritti alla finestra MISSIONE COMPLETATA, con le zone mai aperte contate come viste (stessi effetti) */
    addEventListener('keydown',e=>{if(e.key!=='Escape'||!el.classList.contains('on')||q('.casa .fmw.on')||document.querySelector('.inv.on,.g-dev.on'))return;
      e.preventDefault();e.stopImmediatePropagation();salto++;dlg.classList.remove('on');dopo=null;parlando=false;el.classList.remove('parla');card.hidden=true;q('.pc').classList.remove('scheda');scelta=-1;qa('.zone polygon').forEach(p=>p.classList.remove('sel'));
      ZONE.forEach((z,i)=>{if(fatte.includes(i))return;fatte.push(i);const p=q(`.zone polygon[data-z="${i}"]`);if(p)p.classList.add('vista');effetto(FX_ZONA)});cronologia();conta();
      vai('casa');q('.mi[data-mi="pc"]').classList.add('fatto');effetto({so:-3});q('.casa').classList.add('finita');q('.casa .fmw').classList.add('on');setTimeout(()=>q('.fm3-av').focus({preventScroll:true}),700)},true);
    el.addEventListener('keydown',e=>{if(e.key!=='Escape')return;e.stopPropagation();if(document.querySelector('.inv.on'))return;
      if(cur==='pc'){if(!card.hidden)chiudiScheda();else vai('casa')}});
  }
