#!/usr/bin/env python3
"""Genera game.html a partire da mappa.html.

mappa.html è il file di lavoro della mappa (stile, edifici, timeline). Il gioco usa lo stesso motore:
questo script prende mappa.html e riaccende le parti del gioco che lì sono spente
(copertina, personaggi, schede, eventi, etichette, segnaposto), tenendo mappa, storia e linea del tempo.

Uso (dalla cartella del progetto):   python3 sorgenti/build-game.py
Va rilanciato ogni volta che si modifica mappa.html.
"""
import os, re, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "mappa.html").read_text(encoding="utf-8")
s = src

def cut(pattern, what, flags=re.S):
    global s
    new, n = re.subn(pattern, "", s, count=1, flags=flags)
    if n != 1:
        sys.exit(f"build-game: non trovo «{what}» in mappa.html: controlla lo script")
    s = new

# 1. stile "solo mappa" (nasconde l'interfaccia del gioco)
cut(r'<style id="solo-mappa">.*?</style>', "stile solo-mappa")
cut(r'<script id="mappa-come-gioco">.*?</script>\n', "mappa come nel game")   # timeline e icone del game in mappa.html da sola: nel game ci sono già
# il gioco parte dal 2000, l'inizio della timeline (nella mappa del sito il tempo parte dal 2004)
T0_MAPPA = "const T0=2000, T1=2026+9/12;"
NERA_MAPPA = "const NERA=!/[?&]embed\\b/.test(location.search);"   # nel game la mappa parte nera: un luogo diventa blu quando appare il suo personaggio (EDIFICI DEI PERSONAGGI)
if NERA_MAPPA not in s: sys.exit("build-game: non trovo NERA in mappa.html")
s = s.replace(NERA_MAPPA, "const NERA=true;", 1)
if T0_MAPPA not in s: sys.exit("build-game: non trovo T0 in mappa.html")
s = s.replace(T0_MAPPA, "const T0=2000, T1=2026+11/12;", 1)   # il gioco finisce a dicembre 2026: le ultime notizie del foglio sono di ottobre e novembre
s = s.replace("<title>Mappa - Abitare il vuoto</title>", "<title>Game - Abitare il vuoto</title><style>#cover{display:none!important}html.da-sito::after{content:'';position:fixed;inset:0;z-index:99998;background:#000}</style><script>document.documentElement.classList.add('da-sito')</script>", 1)
if '<div class="cover" id="cover">' in s: s = s.replace('<div class="cover" id="cover">', '<div class="cover" id="cover" hidden>', 1)

# 2. script finale: via tutto ciò che spegne il gioco, restano storia, linee, timeline e tema scuro
cut(r"\n  const cvr=document\.getElementById\('cover'\);if\(cvr\)cvr\.hidden=true;", "copertina nascosta")
cut(r"\n  started=true;ended=true;setPlay\(false\);setTime\(T1\);", "avvio a fine partita")
cut(r"\n  // niente etichette, segnaposto, ritagli; niente schede né eventi.*?\n  renderHighlights=\(\)=>drawSel\(\);", "funzioni del gioco spente")
cut(r"\n  // tastiera: niente scorciatoie del gioco[^\n]*\n[^\n]*", "tastiera")
cut(r"\n  // cursore a manina solo sui luoghi cliccabili\n[^\n]*\n[^\n]*", "cursore")
cut(r"\n  // spostando la linea del tempo il luogo cliccato resta blu[^\n]*\n[^\n]*", "selezione fissa")

# 3. impaginazione del gioco: la linea del tempo ora è sospesa sopra la mappa (fuori dalla griglia),
#    quindi la mappa occupa tutta l'altezza e le schede dei personaggi restano sopra di lei, in basso
game_css = """<style id="game-layout">
body .app{grid-template-rows:minmax(0,1fr)!important;row-gap:0!important}
/* niente tema notte; la vecchia colonna di cronaca è sostituita dal fumetto */
.tl-theme{display:none!important}
.nstack{display:none!important}
#cover{display:none!important}
:root{--tl-lime:#DDFA0E!important;--tl-blu:#0052FE!important}
/* niente pallino d'avviso quando un personaggio chiede la task (basta il bollino sulla scheda) */
#lock{display:none!important}
/* ombra sotto la linea del tempo: la mappa sfuma nel nero in alto */
body .mapwrap::after{content:"";position:absolute;left:0;right:0;top:0;height:190px;z-index:2;pointer-events:none;background:linear-gradient(rgba(0,0,0,.78),rgba(0,0,0,.35) 45%,rgba(0,0,0,0))}
</style>
<style id="figma-ui">
__FIGMA_CSS__
</style>
<script src="librerie/lenis.min.js"></script>
<script id="game-overrides">
/* ===== GIOCO: personaggi, schede, avvio immediato, niente tema notte ===== */
(function(){
  // schede: nome, ruolo ed età; al passaggio barre di denaro, stress, socialità e ritratto
  const ORDER=[['m','Denaro'],['st','Stress'],['so','Socialità']];
  const worse=(k,d)=>k==='st'?d>0:d<0;   // per lo stress peggiora quando sale
  // scheda personaggio (Figma: Scheda Personaggio). Uso: Mappa (normale), Missione (ti chiama), Reazione (barre peggiorate), Sconfitta (fine)
  /* BARRE CHE CAMBIANO (mappa, missioni, scenari): la barra diventa rossa e scorre dal vecchio al nuovo valore, e con lei il punteggio su 100.
     Ogni barra ha data-bk (personaggio+chiave) e data-v; si confronta con l'ultimo valore mostrato nello stesso posto (kind) */
  window.BARRE=(()=>{const L={},A={},DUR=1300,HOLD=2200,E='cubic-bezier(.22,1,.36,1)';
    const html=(s,id)=>[['m','Denaro'],['st','Stress'],['so','Socialità']].map(([k,l])=>`<span><span class="lab">${l}<span class="val">${Math.round(s[k])}/100</span></span><span class="bar" data-bk="${id}${k}" data-v="${Math.round(s[k])}"><i style="width:${s[k]}%"></i></span></span>`).join('');
    const vis=root=>root.getClientRects().length>0&&!(typeof scrubbing!=='undefined'&&scrubbing);
    /* cosa è cambiato rispetto all'ultima volta che questa barra è stata disegnata qui */
    const rileva=(root,kind)=>{const out=[];if(!root)return out;const ok=vis(root);
      root.querySelectorAll('[data-bk]').forEach(b=>{const key=kind+'|'+b.dataset.bk,v=+b.dataset.v,old=L[key];L[key]=v;if(old!=null&&old!==v&&ok)out.push({bk:b.dataset.bk,da:old,a:v})});return out};
    /* da quando (t) la barra scorre da 'da' ad 'a'; prima di t resta al vecchio valore */
    const avvia=(kind,bk,da,a,t)=>{const k=kind+'|'+bk,p=A[k];A[k]={da:p&&p.a===da&&performance.now()<p.t?p.da:da,a,t:t??performance.now()}};
    const tieni=new WeakMap(),scrivi=(b,v)=>{const n=b.parentNode.querySelector('.val');if(n)n.textContent=Math.round(v)+'/100'};
    /* disegna lo stato dell'animazione sugli elementi attuali (anche se la scheda è stata ridisegnata a metà) */
    const pittura=(root,kind)=>{const vivi=[];if(!root)return vivi;const ora=performance.now();
      root.querySelectorAll('[data-bk]').forEach(b=>{const key=kind+'|'+b.dataset.bk,a=A[key];if(!a)return;
        if(a.a!==+b.dataset.v||ora-a.t>DUR+HOLD){delete A[key];b.classList.remove('bcambia');delete b.dataset.anim;const el0=b.querySelector('i:not(.was)');if(el0){el0.style.transition='';el0.style.width=b.dataset.v+'%'}scrivi(b,b.dataset.v);return}
        vivi.push(b.dataset.bk);const el=b.querySelector('i:not(.was)');if(!el||tieni.get(b)===a)return;tieni.set(b,a);
        const t=ora-a.t;
        b.dataset.anim=1;
        if(t<0){el.style.transition='none';el.style.width=a.da+'%';scrivi(b,a.da);setTimeout(()=>{if(b.isConnected){tieni.delete(b);pittura(root,kind)}},-t);return}
        b.classList.add('bcambia');
        const conta=()=>{if(!b.isConnected||tieni.get(b)!==a)return;const k=Math.min(1,(performance.now()-a.t)/DUR);scrivi(b,a.da+(a.a-a.da)*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(conta)};conta();
        const cur=a.da+(a.a-a.da)*Math.min(1,t/DUR);
        el.style.transition='none';el.style.width=cur+'%';
        requestAnimationFrame(()=>requestAnimationFrame(()=>{el.style.transition=`width ${Math.max(250,DUR-t)}ms ${E}`;el.style.width=a.a+'%'}));
        setTimeout(()=>{if(tieni.get(b)!==a&&b.isConnected&&A[key])return;b.classList.remove('bcambia');delete b.dataset.anim},DUR+HOLD-t)});
      return vivi};
    const delta=(root,kind)=>{rileva(root,kind).forEach(c=>avvia(kind,c.bk,c.da,c.a));return pittura(root,kind)};
    return {html,delta,rileva,avvia,pittura,DUR,HOLD}})();
  cardHTML=function(c){
    const s=CS[c.id],on=s.v!==null,start=ym(c.ev[0][0]),isCall=call.id===c.id,lost=ended&&on;
    const cls=['card','gcard',on?'':'off',isCall?'call':'',lost?'v-sconfitta':''].join(' ');
    const bars=ORDER.map(([k,l])=>{const d=on?(lastDelta(s,k)||0):0,v=on?s[k]:0,bad=!lost&&worse(k,d),was=v-d;
      return `<span class="fc-row"><span class="fc-lab">${l}<span class="val">${Math.round(v)}/100</span></span><span class="fc-bar${lost&&k==='st'?' full':''}" data-bk="${c.id}${k}" data-v="${Math.round(v)}"><i style="width:${v}%"></i></span></span>`}).join('');   /* il rosso compare solo mentre la barra cambia (BARRE) */
    const mid=on?`<span class="fc-bars">${bars}</span>`:`<span class="fc-soon">In scena dal ${Math.floor(start)}</span>`;
    if(!on)return `<button class="${cls}" data-c="${c.id}" aria-disabled="true" aria-label="${NAMES[c.id]}: in scena dal ${Math.floor(start)}" title="In scena dal ${Math.floor(start)}"><span class="fc-sh"></span><span class="fc-body"><span class="fc-lock"><img src="immagini/gioco/scena-personaggio/lucchetto.svg" alt=""></span></span></button>`;   // Figma: Formato=Blocked
    return `<button class="${cls}" data-c="${c.id}" ${on?'':'aria-disabled="true"'} aria-label="${NAMES[c.id]}, ${subOf(c)}${isCall?' — ti chiama':''}">
      <span class="fc-sh"></span><span class="fc-body">
        <span class="fc-head"><span class="fc-name">${NAMES[c.id]}</span><span class="fc-sub">${subOf(c)}</span><span class="fc-inv" role="button" tabindex="0" data-inv="${c.id}" aria-label="Inventario di ${NAMES[c.id]}" title="Inventario"><img src="immagini/gioco/inventario/folder.svg" alt=""></span></span>
        <span class="fc-low">${mid}<span class="fc-pt"><img src="immagini/gioco/personaggi/ritratto-${FILE_P(c.id)}.svg" alt=""></span></span>
      </span></button>`;
  };
  // niente tema notte
  document.body.classList.remove('dark');if(typeof MAP_DARK!=='undefined')MAP_DARK.value=0;
  // la partita parte dal tasto dell'intro (vedi INTRO più sotto)
  // pin dei personaggi (Figma: Pin_Personaggio): blu = normale, rosso = ti chiama (immagini esportate da Figma)
  const NS='http://www.w3.org/2000/svg',XL='http://www.w3.org/1999/xlink';
  const PIN={},PW={asso:91,comm:71,sing:71},FILE_P=id=>({oper:'paolo',fam:'luca',comm:'nicola',sing:'silvia',asso:'giovanna'})[id];   /* nomi dei file di ritratti e segnaposto */
  // punto della mappa dove sta ogni pin, copiato dal frame Figma "MAPPA GIOCO - default 2025" (51:1275): x, y in metri, z = altezza
  const PINW={comm:[-133.9,-105.7,3],fam:[-200.2,96.2,7],oper:[75.1,-74.7,11.1],asso:[297.1,-18.7,21.3]};
  const fuori=document.createElement('div');fuori.className='fuori';fuori.setAttribute('role','button');fuori.setAttribute('aria-label','Chi ti chiama è fuori dallo schermo');
  fuori.innerHTML='<i>!</i><img src="immagini/gioco/interfaccia/fuori-punta.svg" alt="">';document.body.append(fuori);
  fuori.onclick=()=>{if(call.id)onCharClick(call.id)};
  drawPins=function(){
    const root=document.getElementById('lPins');if(!root)return;
    if(expanded){root.textContent='';for(const k in PIN)delete PIN[k];fuori.classList.remove('on');return}
    let callPos=null;
    CHARS.forEach(c=>{
      let el=PIN[c.id];const FK=innerWidth/1920,w=(PW[c.id]||69)*FK,src=`immagini/gioco/personaggi/pin-${FILE_P(c.id)}${call.id===c.id||(ended&&CS[c.id]&&CS[c.id].v!==null)?'-rosso':''}.png`;
      if(!el){
        el=document.createElementNS(NS,'g');el.setAttribute('class','gpin');el.dataset.c=c.id;
        el.setAttribute('aria-label',NAMES[c.id]);el.innerHTML=`<image width="${w}" height="${84*FK}" x="${-w/2}" y="${-90*FK}"/>`;el.dataset.fk=FK;
        root.append(el);PIN[c.id]=el;
      }
      if(+el.dataset.fk!==FK){el.remove();delete PIN[c.id];return drawPins()}   // finestra ridimensionata: rifà il pin in scala
      const im=el.querySelector('image');if(im.getAttribute('href')!==src)im.setAttribute('href',src);
      let [x,y,z]=PINW[c.id]||placeTop(c.place),giu=c.id==='asso'?22*FK:0,dx=c.id==='asso'?-28*FK:0;   /* Giovanna un po' più in basso a sinistra */
      /* Paolo (Stecca) e Silvia (Corso Como): il segnaposto sta sotto il punto a cui puntano le notizie, centrato, così il box sopra non lo copre */
      if(c.id==='oper'||c.id==='sing'){const k=c.id==='sing'?'cc':(['stecca','stecca3'].find(j=>anchorOf(j))||'stecca'),a=anchorOf(k);if(a){[x,y,z]=a;const m=mapEl.getScreenCTM();giu=90*FK+10/((m&&m.d)||1);if(c.id==='oper')dx=55*FK}}   /* Paolo un po' a destra: la Stecca resta tutta visibile */
      let [sx,sy]=P(x,y,z);sy+=giu;sx+=dx;
      el.setAttribute('transform',`translate(${sx.toFixed(1)},${sy.toFixed(1)})`);
      if(call.id===c.id)callPos=[sx,sy-48];
    });
    // il pin di chi chiama sta sopra gli altri; se è fuori dallo schermo compare il richiamo sul bordo, che punta verso di lui
    const top=call.id&&PIN[call.id];if(top&&root.lastChild!==top)root.append(top);
    const r=wrap.getBoundingClientRect(),M=48,T=200,B=180;   // sotto timeline e bottone lente, sopra le schede
    if(callPos){const [x,y]=callPos,out=x<M||x>r.width-M||y<T||y>r.height-B;
      fuori.classList.toggle('on',out);
      if(out){const cx=Math.min(r.width-M,Math.max(M,x)),cy=Math.min(r.height-B,Math.max(T,y));
        fuori.style.left=(r.left+cx)+'px';fuori.style.top=(r.top+cy)+'px';
        fuori.style.setProperty('--a',Math.atan2(y-cy,x-cx)+'rad')}}
    else fuori.classList.remove('on');
  };
  document.getElementById('lPins').addEventListener('click',e=>{const g=e.target.closest('.gpin');if(g){window.DAL_PIN=true;try{onCharClick(g.dataset.c)}finally{window.DAL_PIN=false}}});

  // menu del segnaposto (Figma: MENU' SCELTA SEGNAPOSTO): al posto del pin si apre un riquadro con ENTRA (scenario) e ARCHIVIO (inventario)
  {const m=document.createElement('div');m.className='g-menu';m.setAttribute('role','dialog');
    m.innerHTML=`<span class="gm-sh"></span><div class="gm-in"><span class="gm-pt"><img alt=""></span><div class="gm-tx"><h3></h3><span class="gm-tag"></span>
      <div class="gm-az"><button type="button" data-a="entra"><i><img src="immagini/gioco/interfaccia/entra.svg" alt=""></i><span>Entra</span></button><button type="button" data-a="arch"><i><img src="immagini/gioco/inventario/folder.svg" alt=""></i><span>Inventario</span></button></div></div></div>`;
    wrap.append(m);let cur=null;
    const segui=()=>{if(!cur)return;const p=PIN[cur];if(!p||!p.isConnected||p.style.display==='none'||(!document.querySelector('.g-tut:is(.on,.fermo)')&&((window.QUIETO&&QUIETO())||document.querySelector('.inv.on,.g-scen.on,.g-mis.on,.g-info.on')))){chiudi();return}
      const wr=wrap.getBoundingClientRect(),q=p.getBoundingClientRect(),z=parseFloat(getComputedStyle(m).zoom)||1,tl=document.querySelector('.timeline'),fk=innerWidth/1920,
        tmin=(tl?tl.getBoundingClientRect().bottom-wr.top:120)+14,bmax=wr.height-150*fk;
      const x=q.left+q.width/2-wr.left-52*z,y=q.top+30*fk-wr.top-47*z;
      m.style.left=Math.min(wr.width-322*z,Math.max(16*z,x))/z+'px';m.style.top=Math.max(tmin,Math.min(bmax-m.offsetHeight*z,y))/z+'px';requestAnimationFrame(segui)};
    let eraP=false;const chiudi=()=>{if(!cur)return;cur=null;m.classList.remove('on');if(eraP){eraP=false;if(!pending&&!ended)setPlay(true)}};
    const apri=id=>{if(cur===id){chiudi();return}const c=CHARS.find(x=>x.id===id);if(!c)return;const prima=cur;cur=id;const f=m.querySelector('.gm-pt img');f.src=`immagini/gioco/personaggi/ritratto-${FILE_P(id)}.svg`;
      m.querySelector('h3').textContent=INFO[c.place]&&INFO[c.place].name||'Porta Nuova';m.querySelector('.gm-tag').textContent=NAMES[id];m.setAttribute('aria-label','Segnaposto di '+NAMES[id]);
      m.classList.add('on');if(!prima){segui();if(playing){eraP=true;setPlay(false)}}if(!document.querySelector('.g-tut:is(.on,.fermo)'))setTimeout(()=>m.querySelector('button').focus({preventScroll:true}),60)};
    m.addEventListener('click',e=>{e.stopPropagation();const b=e.target.closest('button');if(!b||!cur)return;const id=cur;chiudi();b.dataset.a==='entra'?window.openScenario&&openScenario(id):window.openInventario&&openInventario(id)});
    document.addEventListener('pointerdown',e=>{if(cur&&!document.querySelector('.g-tut:is(.on,.fermo)')&&!e.target.closest('.g-menu,.gpin'))chiudi()},true);
    addEventListener('keydown',e=>{if(e.key==='Escape'&&cur&&!document.querySelector('.g-tut:is(.on,.fermo)')){e.stopPropagation();chiudi()}},true);
    /* il menu si chiude appena il cursore esce dalla sua zona (riquadro + segnaposto, con un piccolo margine); col dito resta finché non si tocca altrove */
    document.addEventListener('pointermove',e=>{if(!cur||e.pointerType==='touch'||document.querySelector('.g-tut:is(.on,.fermo)'))return;const p=PIN[cur];if(!p)return;
      const a=m.getBoundingClientRect(),b=p.getBoundingClientRect(),G=14;
      if(e.clientX<Math.min(a.left,b.left)-G||e.clientX>Math.max(a.right,b.right)+G||e.clientY<Math.min(a.top,b.top)-G||e.clientY>Math.max(a.bottom,b.bottom)+G)chiudi()});
    /* nomi dei luoghi sulla mappa: non compaiono vicino ai segnaposto (né sopra il loro menu), altrimenti si sovrappongono */
    const CASE=new Set(['stecca','stecca3','bosco','cc','condominio','piazza']);   /* luoghi dei personaggi: il segnaposto ci sta sopra, quindi il nome compare sotto il segnaposto invece di sparire */
    window.TIP_LIBERO=(e,tip)=>{if(cur)return false;const G=10,casa=CASE.has(window.LUOGO_SU),V=casa?0:innerWidth/1920*36;let t=tip.getBoundingClientRect();
      if(casa){const s=Object.values(PIN).filter(p=>p.isConnected&&p.style.display!=='none').map(p=>p.getBoundingClientRect()).filter(b=>t.left<b.right+G&&t.right>b.left-G&&t.top<b.bottom+G&&t.bottom>b.top-G);
        if(s.length){const y=Math.max(e.clientY+22,...s.map(b=>b.bottom+G+2));tip.style.top=y-wrap.getBoundingClientRect().top+t.height*1.4+'px';t=tip.getBoundingClientRect()}}
      return !Object.values(PIN).some(p=>{if(!p.isConnected||p.style.display==='none')return false;const b=p.getBoundingClientRect();
        return (t.left<b.right+G&&t.right>b.left-G&&t.top<b.bottom+G&&t.bottom>b.top-G)||(e.clientX>b.left-V&&e.clientX<b.right+V&&e.clientY>b.top-V&&e.clientY<b.bottom+V)})};
    window.PINMENU={apri,chiudi,id:()=>cur}}

  // box cronaca e notizia (Figma: 3 TIPOLOGIE DI CRONACA, 400 px, icona rossa dentro il riquadro): fumetto sopra l'edificio, bottone avviso rosso sull'angolo
  const fbHTML=(tipo,tag,head,body,extra='')=>`<div class="fb-box"><span class="f-av ${tipo}"><img src="immagini/gioco/interfaccia/${tipo==='scelta'?'ic-scelta':'ic-cronaca'}.svg" alt=""></span><div class="fb-co"><span class="fb-tag">${tag}</span><div class="fb-tit">${head}</div><p class="fb-txt">${body}</p></div>${extra}</div>`
    +`<span class="fb-punta" aria-hidden="true"></span>`;
  let lastNews=null;
  /* il box segue l'edificio (anche se la mappa si sposta); left/top si dividono per lo zoom del box, altrimenti finiva fuori posto.
     Vicino ai bordi il box si sposta ma la punta resta sull'edificio; se sopra non c'è spazio il box va sotto, con la punta in su.
     fboxPunta decide la freccia da dove sta DAVVERO il box: verso = 1 l'edificio è sotto, -1 è sopra, 0 il box gli sta addosso o è troppo di lato (niente freccia) */
  window.fboxPunta=(el,dx,verso)=>{const m=(el.offsetWidth||400)/2,no=!verso||Math.abs(dx)>m-14;el.classList.toggle('np',no);el.classList.toggle('pu',verso<0);el.style.setProperty('--pdx',Math.max(30-m,Math.min(m-30,dx))+'px')};
  window.fboxSegui=(el,xy)=>{const giro=()=>{if(!el.isConnected)return;const p=xy();
      if(p){const wr=wrap.getBoundingClientRect(),z=parseFloat(getComputedStyle(el).zoom)||1,W=el.offsetWidth*z,H=el.offsetHeight*z,G=22*z,tl=document.querySelector('.timeline'),
          tmin=(tl?tl.getBoundingClientRect().bottom-wr.top:120)+12,bmax=wr.height-(innerWidth/1920)*150;
        const [sx,sy]=p,l=Math.min(wr.width-W/2-12,Math.max(W/2+12,sx));let giu=sy-G-H<tmin&&sy+G+H<bmax;el.classList.toggle('giu',giu);
        let alto=giu?sy+G:Math.max(tmin,sy-G-H);
        /* scheda alzata (scelta o notizia con fondino): il box le resta sopra, misurata dove arriva, non a metà animazione */
        const nf=document.body.dataset.nf;if(nf)nf.split(' ').forEach(id=>{const c=document.querySelector('#tray .gcard[data-c="'+id+'"]');if(!c)return;const r=c.getBoundingClientRect(),tf=getComputedStyle(c).transform,ty=tf&&tf!=="none"?new DOMMatrix(tf).f:0,top=r.top-ty-wr.top-14;
          if(l+W/2>r.left-wr.left-8&&l-W/2<r.right-wr.left+8&&alto+H>top){alto=Math.max(tmin,top-H);if(giu){giu=false;el.classList.remove('giu')}}});
        const vero=alto+(el._dy||0);
        const vis=sx>-40&&sx<wr.width+40&&sy>tmin-60&&sy<wr.height+40;el.style.opacity=vis?'':'0';
        el.style.left=l/z+'px';el.style.top=(giu?alto-G:alto+H+G)/z+'px';fboxPunta(el,(sx-l)/z,sy>=vero+H?1:sy<=vero?-1:0)}
      requestAnimationFrame(giro)};giro()};
  /* le notizie della Stecca escono dall'edificio blu della Stecca, dove sta il segnaposto di Paolo (stecca, dopo il 2007 stecca3) */
  const xyDi=id=>{let A=null;return ()=>{if(!A){if(/^(stecca|stecca3|zstecca)$/.test(id)){const k=['stecca','stecca3'].find(x=>anchorOf(x));if(k)id=k}const r=anchorOf(id)||anchorOf('piazza');if(!r)return null;A=[...r]}const a=A;   /* il punto si fissa quando il box compare: se il palazzo cresce, il box resta fermo */const wr=wrap.getBoundingClientRect(),[X,Y]=P(...a),m=mapEl.getScreenCTM();return [m.a*X+m.e-wr.left,m.d*Y+m.f-wr.top]}};
  window.fboxXY=xyDi;
  /* le notizie non fermano il movimento della mappa: la rotella/due dita sopra un box muovono la mappa, e trascinando partendo da un box si trascina la mappa */
  {newsLayer.addEventListener('wheel',e=>{if(!e.target.closest('.fbox'))return;e.preventDefault();mapEl.dispatchEvent(new WheelEvent('wheel',e))},{passive:false});
    let pd=null;newsLayer.addEventListener('pointerdown',e=>{const b=e.target.closest('.fbox');pd=b&&e.button===0&&!e.target.closest('button')?{id:e.pointerId,x:e.clientX,y:e.clientY,t:e.pointerType,b}:null});
    addEventListener('pointermove',e=>{if(!pd||e.pointerId!==pd.id||Math.hypot(e.clientX-pd.x,e.clientY-pd.y)<5)return;const p=pd;pd=null;p.b._trascina=1;setTimeout(()=>{p.b._trascina=0},400);
      const o={pointerId:p.id,pointerType:p.t,isPrimary:true,button:0,buttons:1,bubbles:true};mapEl.dispatchEvent(new PointerEvent('pointerdown',{...o,clientX:p.x,clientY:p.y}));mapEl.dispatchEvent(new PointerEvent('pointermove',{...o,button:-1,clientX:e.clientX,clientY:e.clientY}))});
    addEventListener('pointerup',e=>{if(pd&&e.pointerId===pd.id)pd=null},true);
    newsLayer.addEventListener('click',e=>{const b=e.target.closest('.fbox');if(b&&b._trascina){e.stopPropagation();e.preventDefault()}},true)}
  window.fboxDemo=(id,tag,head,body)=>{window.__demo=1;try{showBox('cronaca',id,tag,head,body,null,864e5)}finally{window.__demo=0}if(lastNews)lastNews.classList.add('demo');return lastNews};   /* usata dal tutorial */
  const showBox=(tipo,anchor,tag,head,body,b,ms=5000)=>{
    if(sceneOpen||expanded||(window.QUIETO&&QUIETO()&&!window.__demo))return;
    if(!(anchorOf(anchor)||anchorOf('piazza')))return;
    if(lastNews)lastNews.remove();
    const el=lastNews=document.createElement('div');el.className='fbox '+tipo;
    el.innerHTML=fbHTML(tipo,tag,head,body);
    el.onclick=()=>{if(b)selectB(b);done()};
    newsLayer.append(el);fboxSegui(el,xyDi(anchor));
    const done=()=>{if(!el.isConnected)return;el.classList.add('out');setTimeout(()=>el.remove(),400)};
    el._via=done;setTimeout(done,ms);   /* quanto resta visibile una notizia */
    return el;
  };
  // ===== NOTIZIE DEL FOGLIO "MAPPA GIOCO" (sorgenti/notizie/notizie-foglio.json + notizie-cura.json): una alla volta, nessuna saltata.
  //   pri 2: 5 secondi, il tempo scorre. pri 1: fondino nero, tempo fermo per 6 secondi e poi riparte da solo (un clic ovunque o Invio la chiude prima).
  //   pri 3: box SCELTA con due risposte. Se ne arriva una mentre un'altra è ancora su, il tempo aspetta (vedi FERMO).
  {
    const coda=[],D1=6000;let su=null;
    const NT=window.NOTIZIE={dopo:[],attive:()=>!!su||!!coda.length,attesa:()=>coda.length>0,
      svuota(){coda.length=0;document.body.classList.remove('g-lento');if(window.SCELTA)SCELTA.attesa.clear();const a=su;su=null;if(a)a.via(true)}};
    const libera=()=>!(window.QUIETO&&QUIETO())&&!window.__attesaTut&&!sceneOpen&&!expanded&&!call.id&&!document.querySelector('.g-mis.on,.g-scen.on,.inv.on,.g-dev.on,.g-info-velo.on,.g-chiama.on,.g-tut.on,.g-fum:not(.out)');   /* niente notizie mentre un personaggio chiama (scheda rossa) */
    /* se il luogo è fuori dallo schermo la mappa ci si sposta, altrimenti il tempo si fermerebbe per un box che non si vede */
    const porta=id=>{const p=xyDi(id)();if(!p||typeof panPx!=='function')return;const W=wrap.clientWidth,H=wrap.clientHeight,k=innerWidth/1920,
        dx=p[0]<260*k?260*k-p[0]:p[0]>W-260*k?W-260*k-p[0]:0,dy=p[1]<200*k?420*k-p[1]:p[1]>H-190*k?H-260*k-p[1]:0;if(!dx&&!dy)return;
      if(!window.gsap){panPx(dx,dy);return}const o={k:0};let px=0,py=0;gsap.to(o,{k:1,duration:.9,ease:'power3.inOut',onUpdate(){panPx(dx*o.k-px,dy*o.k-py);px=dx*o.k;py=dy*o.k}})};
    NT.porta=porta;
    const ZONA=NT.zona=n=>(n.chi||[]).filter(id=>CS[id]&&CS[id].v!==null);   /* i personaggi della zona della notizia (il TEMA del foglio) già in scena: solo le loro schede si alzano */
    const mostra=it=>{const n=it.n;delete document.body.dataset.su;   /* la scheda della scelta precedente scende: conta la notizia nuova */
      if(n.pri===3&&window.SCELTA&&!SCELTA.fatte[n.k]){su={via(){}};SCELTA.apri(it,()=>{su=null});NT.dopo.forEach(f=>f(it));return}
      const b1=n.pri===1;if(b1)porta(it.b);
      /* gli effetti della priorità 1 si vedono con la notizia: le schede di chi è coinvolto restano accese sopra il fondino e le barre si muovono */
      const tocca=b1?ZONA(n):[];if(b1&&n.fx)setTimeout(()=>SCELTA.arrivata(n.k,tocca),450);
      const lung=((n.h||'')+(n.t||'')+(n.br||'')).length,D2=Math.round(Math.min(13000,Math.max(8500,3000+lung*50)));
      const el=showBox('cronaca',it.b,n.h,n.t,n.br,b1?null:it.b,b1?D1:D2);if(!el)return;
      NT.dopo.forEach(f=>f(it));
      let velo=null;if(b1){velo=document.createElement('div');velo.className='g-velo notizia';newsLayer.prepend(velo);document.body.classList.add('g-notizia');if(tocca.length)document.body.dataset.nf=tocca.join(' ')}
      const t0=performance.now(),me=su={via(subito){clearInterval(tm);removeEventListener('keydown',tasto,true);document.body.classList.remove('g-notizia');delete document.body.dataset.nf;
          if(velo){velo.classList.add('out');setTimeout(()=>velo.remove(),400)}if(subito){el.remove()}else if(el.isConnected&&!el.classList.contains('out'))el._via();if(su===me){su=null;document.body.classList.remove('g-lento')}}};
      /* mentre la notizia senza fondino è a schermo il tempo scorre più piano, così si legge */
      document.body.classList.toggle('g-lento',!b1);
      const avanti=()=>{if(performance.now()-t0>500&&su===me)me.via()};
      if(b1){velo.addEventListener('pointerdown',e=>e.stopPropagation());velo.addEventListener('click',e=>{e.stopPropagation();avanti()});el.addEventListener('click',avanti)}
      const tasto=e=>{if(b1&&e.key==='Enter'){e.preventDefault();e.stopPropagation();avanti()}};addEventListener('keydown',tasto,true);
      /* il box se ne va da solo allo scadere; se una finestra lo toglie, si passa oltre */
      const tm=setInterval(()=>{if(!el.isConnected||el.classList.contains('out'))me.via()},80)};
    setInterval(()=>{if(!su&&coda.length&&libera())mostra(coda.shift())},120);
    newsBox=it=>{if(!it.n)return;coda.push(it);if(it.n.pri===1&&it.n.fx)SCELTA.attesa.add(it.n.k)};
    /* tornando indietro sulla timeline le notizie in attesa non valgono più */
    const tk=document.getElementById('track');if(tk){tk.addEventListener('pointerdown',()=>{if(!pending&&!(window.SCELTA&&SCELTA.su))NT.svuota()});tk.addEventListener('keydown',e=>{if(/Arrow|Page/.test(e.key)&&!(window.SCELTA&&SCELTA.su))NT.svuota()})}
  }
  buildTags=function(){};   /* niente più "Costruzione completata": sulla mappa compaiono solo le notizie del foglio */

  // clic su un personaggio che non chiama: si entra nel suo scenario passivo (chi chiama lo gestisce la MISSIONE più sotto)
  const oc=onCharClick;onCharClick=function(id){
    if(window.openScenario&&CS[id]&&CS[id].v!==null&&!(pending&&pending.c===id)){if(window.DAL_PIN)PINMENU.apri(id);return}   /* dalla scheda in basso no: solo dal bollino sulla mappa */
    oc(id);
  };
  // sulla mappa si possono indicare/cliccare solo gli edifici blu e pochi altri luoghi importanti
  const CLICK=new Set(['piazza','unicredit','unicreditbc','zgaribaldi','bosco','stecca','stecca3','cc','condominio',
    'stazione','parco','lombardia','unipol','gioia22']);
  const pk=pickAt;pickAt=function(x,y){const h=pk(x,y),ok=h&&CLICK.has(h.id)&&!(h.id==='parco'&&tNow<INFO.parco.from-1e-6);window.LUOGO_SU=ok?h.id:null;return ok?h:null};   /* la Biblioteca degli Alberi esiste (nome e scheda) solo dall'inaugurazione, ottobre 2018 */
  mapTag=function(){};   /* niente altre etichette sulla mappa: solo le notizie del foglio */
  // timeline più lenta: circa un mese al secondo
  speed=.45;
  // niente lampeggio giallo dell'edificio quando arriva una notizia (né del bordo)
  pulse=function(){};
  // i box gialli dei dati (prezzo al m² / cittadini) non compaiono più sulla mappa
  dataTags=function(){};
  // GRID V2 visibile premendo G (come la griglia di layout in Figma)
  const gg=document.createElement('div');gg.className='g-grid';gg.setAttribute('aria-hidden','true');
  gg.innerHTML='<div class="c">'+'<i></i>'.repeat(10)+'</div><div class="r">'+'<i></i>'.repeat(12)+'</div>';document.body.append(gg);
  document.addEventListener('keydown',e=>{if((e.key==='g'||e.key==='G')&&!e.metaKey&&!e.ctrlKey&&!(e.target.closest&&e.target.closest('input,textarea')))gg.classList.toggle('on')});
  /* a capo come nel Figma: le parole corte (di, e, a, in, per…) non restano da sole a fine riga, si legano alla parola dopo. Solo nel testo, non dentro i tag */
  window.NB=s=>String(s==null?'':s).split(/(<[^>]+>)/).map((p,i)=>i%2?p:p.replace(/(?<=^|[\s\u00a0(“«"])([A-Za-zÀ-ÿ’']{1,3})\s+(?=\S)/g,'$1\u00a0')).join('');
  /* play/pausa: l'icona resta lo stesso elemento e cambia solo immagine, così un clic a metà del cambio non va perso */
  /* box giallo dell'anno sulla linea del tempo: agli estremi (2000, 2026) scivola sopra l'etichetta dell'anno al bordo, invece di stare a metà sul bordo della traccia */
  {const rc=renderClock;renderClock=function(){rc();const l=document.getElementById('headLbl'),h=document.getElementById('head'),e=document.querySelectorAll('.tl-panel>.tl-end');if(!l||!h||e.length<2)return;
    /* agli estremi (2000, 2026) il box è più grande e sta sopra l'etichetta dell'anno al bordo, un po' più in fuori; scorrendo torna piano alla misura normale, centrato sul cursore */
    const f=Math.min(1,Math.max(0,(tNow-T0)/(T1-T0))),A=.12,ini=f<.5,d=ini?f:1-f;let dx=0,k=0;
    if(d<A){k=1-d/A;k=k*k*(3-2*k);const hx=h.getBoundingClientRect().left,r=e[ini?0:e.length-1].getBoundingClientRect();if(r.width)dx=(r.left+r.width/2-hx)*k}
    l.style.setProperty('--dx',dx.toFixed(1)+'px');l.style.setProperty('--sc',(1+.05*k).toFixed(3));
    /* l'etichetta 2000 / 2026 sparisce appena il box giallo le passa sopra, così non spunta mezza da sotto */
    {const c=h.getBoundingClientRect().left+dx,hw=l.offsetWidth*(1+.05*k)/2;e.forEach(x=>{const r=x.getBoundingClientRect();if(r.width)x.classList.toggle('via',Math.abs(c-r.left-r.width/2)<hw+r.width/2-2)});/* con l'etichetta nascosta, la linea non spunta oltre il box giallo (verso il bordo) */const rl=document.querySelector('#track .tl-rail');if(rl){const R=rl.getBoundingClientRect(),s=e[0].classList.contains('via')?Math.max(0,c-hw-R.left):0,t=e[e.length-1].classList.contains('via')?Math.max(0,R.right-c-hw):0;rl.style.clipPath=s||t?`inset(-20px ${t.toFixed(1)}px -20px ${s.toFixed(1)}px)`:''}}}}
  setPlay=function(p){playing=p;const b=document.getElementById('play');if(!b)return;let im=b.querySelector('img.pp');if(!im){b.innerHTML='<img class="pp" alt="">';im=b.firstChild}
    if(p)window.PAUSA_MIA=false;const v=p;   /* icona = azione: mentre scorre si vede la pausa (per fermarla), quando è ferma il play (per farla ripartire) */
    const s=`immagini/gioco/interfaccia/tl-${v?'pause':'play'}.svg`;if(im.getAttribute('src')!==s)im.setAttribute('src',s);b.setAttribute('aria-label',p?'Pausa':'Avvia')};
  {const b=document.getElementById('play'),oc=b&&b.onclick;if(oc)b.onclick=e=>{const pr=playing;oc.call(b,e);if(pr&&!playing){window.PAUSA_MIA=true;setPlay(false)}}}
  setPlay(typeof playing!=='undefined'&&playing);

  // ===== INVENTARIO (Figma 6mF8O2TQlj8VriE6tpASVy, pagina 6, frame "inventario"): oggetti raccolti da ogni personaggio nel tempo
  //   ogni evento della sua storia (CHARS.ev, con le variazioni di EXTRA) e le notizie della città sui suoi luoghi (CITY) diventano un oggetto;
  //   quelli che non sono ancora successi alla data della partita restano bloccati
  {
    /* 20/12: le miniature nelle caselle non sono tutte dritte e uguali: ogni fonte ha una sua piccola rotazione, spostamento e scala, sempre gli stessi (dal nome) */
    const varia=k=>{let h=2166136261;for(const c of String(k)){h^=c.charCodeAt(0);h=Math.imul(h,16777619)>>>0}const f=n=>((h=Math.imul(h^(h>>>15),2246822507)>>>0)%1000)/1000*2-1;
      return `--r:${(f()*6).toFixed(1)}deg;--dx:${(f()*5).toFixed(1)}px;--dy:${(f()*4).toFixed(1)}px;--s:${(1+f()*.05).toFixed(3)}`};
    const IMG='immagini/gioco/inventario/',MESE=['GENNAIO','FEBBRAIO','MARZO','APRILE','MAGGIO','GIUGNO','LUGLIO','AGOSTO','SETTEMBRE','OTTOBRE','NOVEMBRE','DICEMBRE'];
    const TIPI={foto:['foto-cantiere','foto-laboratorio','foto-trattoria'],giornale:['giornale-corriere','giornale-melting'],documento:['doc-mappa'],mappa:['doc-mappa']};   // solo le illustrazioni del Figma (le sagome grigie sono segnaposto)
    const LUOGHI=window.LUOGHI_INV={stecca:['stecca','stecca3','zstecca'],piazza:['piazza','unicredit','unicreditbc','zgaribaldi'],cc:['cc','piazza'],bosco:['bosco','parco'],condominio:['condominio','zgioia','gioia22'],lombardia:['lombardia']};
    const nome=id=>INFO[id]&&INFO[id].name||'Porta Nuova',cap=s=>s.charAt(0).toUpperCase()+s.slice(1);
    const tipoDi=(txt,city)=>/piano|contratt|canone|convenzion|verbal|clausol|buonuscita/i.test(txt)?(/piano/i.test(txt)&&city?'mappa':'documento'):/apre|inaugur|complet|arriva|fondo|crisi|expo|pandemia|prezzi/i.test(txt)?'giornale':'foto';
    const dividi=txt=>{const s=txt.split(/(?<=\.)\s+/);if(s.length>1)return [s[0].replace(/\.$/,''),s.slice(1).join(' ')];
      const c=txt.indexOf(':');if(c>8)return [txt.slice(0,c),cap(txt.slice(c+1).trim())];const v=txt.indexOf(',');return [v>12?txt.slice(0,v):txt.replace(/\.$/,''),txt]};
    const effetto=x=>!x?'':[[1,'Denaro'],[0,'Stress'],[2,'Socialità']].filter(([i])=>x[i]).map(([i,l])=>(x[i]>0?'+':'')+x[i]+' '+l).join(' · ');
    const SOLO_MISS=window.SOLO_MISS=new Set(['comm']);   /* Nicola: nell'inventario solo le fonti raccolte nella missione (niente eventi, cronaca, scenario) */
    const oggetti=c=>{const L=[],uso={};
      if(SOLO_MISS.has(c.id)){if(window.OGG_EXTRA)OGG_EXTRA(c.id).forEach(o=>L.push(o));L.sort((a,b)=>(a.ord??a.t)-(b.ord??b.t));return L}
      const add=o=>{const k=TIPI[o.tipo],n=uso[o.tipo]=(uso[o.tipo]||0)+1;o.img=IMG+k[(n-1)%k.length]+'.png';L.push(o)};
      c.ev.forEach((e,i)=>{const [tit,txt]=dividi(e[2]);add({t:ym(e[0]),d:e[0],b:c.place,tipo:i===0?'foto':tipoDi(e[2]),tit,txt,fonte:NAMES[c.id]+', '+nome(c.place),fx:i?effetto(e[3]):'Inizio della storia'})});
      CITY.forEach(([d,txt,b,n])=>{if(!n.chi.includes(c.id))return;const foto=n.tipo==='novita'&&INFO[b]&&INFO[b].wiki,ck=c.id+'|'+b+'|'+txt.slice(0,40);add({t:ym(d),d,b,tipo:foto?'foto':'giornale',tit:n.t,txt:n.x,br:n.br,testata:n.h,fonte:n.h,url:n.url,giorno:n.g,solo:n.solo,fx:'',citta:1,ck,nuovo:!!window.RACC&&RACC.nc.has(ck)&&!(window.MISS&&MISS.visti.has(ck))})});
      if(window.OGG_EXTRA)OGG_EXTRA(c.id).forEach(o=>L.push(o));   // documenti raccolti nelle missioni
      if(window.RACC)RACC.ogg(c.id).forEach(o=>L.push(o));   /* documenti da raccogliere nello scenario passivo */
      L.sort((a,b)=>(a.ord??a.t)-(b.ord??b.t));   /* ord: la data vera della fonte quando si sblocca in un altro momento (fonti della missione di Nicola) */
      L.forEach(o=>{if(c.id==='oper'&&o.d==='2007-02'&&!o.key){o.tipo='foto';o.img=IMG+'foto-cantiere.png';o.big=IMG+'foto-grande.png';o.vera=1}});   // come nel Figma: nella griglia la polaroid, aperta la foto vera della Stecca demolita
      return L};
    const ordine=()=>[...document.querySelectorAll('#tray .gcard')].map(e=>e.dataset.c).filter(id=>CHARS.some(c=>c.id===id));
    const el=document.createElement('div');el.className='inv';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','Inventario');el.hidden=false;
    el.innerHTML=`<div class="inv-st"><div class="inv-date"></div><button class="inv-cmd inv-x" type="button" aria-label="Chiudi l'inventario"><img src="immagini/gioco/scena-personaggio/chiudi.svg" alt=""></button>
      <div class="inv-tabs" role="tablist" style="display:contents"></div><div class="inv-sheet"></div>
      <div class="inv-head"><h2></h2><span class="inv-tag"></span></div><div class="inv-bar" aria-hidden="true"><i></i></div><div class="inv-grid" role="listbox" aria-label="Oggetti raccolti"></div>
      <div class="inv-det"><div class="doc"></div></div><button class="inv-cmd inv-link" type="button" aria-label="Apri la fonte originale" title="Apri la fonte originale"><img src="${IMG}apri-nero.svg" alt=""></button>
      <div class="inv-txt" aria-live="polite"><div class="when"><span class="inv-tag s"></span><span class="inv-tag s lime"></span></div><h3></h3><div class="body"></div><div class="fx"></div></div>
      <div class="inv-invito"><img src="immagini/gioco/inventario/vuoti/seleziona.svg" alt=""><p>Scegli una fonte<br>per aprire<br>l’approfondimento</p></div><div class="inv-ops" aria-live="polite"><img alt=""><span class="inv-tag s">Ops!</span><h3></h3><p></p></div>
      <div class="inv-pt"><img alt=""></div><span class="inv-tipf" aria-hidden="true"></span>
      <div class="inv-zoom" role="dialog" aria-label="Documento"><div class="pan"></div><div class="box"></div><button class="inv-cmd zx" type="button" aria-label="Chiudi il documento"><img src="immagini/gioco/scena-personaggio/chiudi.svg" alt=""></button></div></div>`;
    document.body.append(el);
    const q=s=>el.querySelector(s),grid=q('.inv-grid'),bar=q('.inv-bar'),thumb=q('.inv-bar i');
    let cur=null,sel=-1,L=[],eraPlay=false;
    const alto=()=>{const k=Math.min(innerWidth/1920,innerHeight/1060),h=innerHeight/k;el.style.setProperty('--ik',k);el.style.setProperty('--ih',h+'px');el.style.setProperty('--idy',Math.max(0,1130-h)+'px')};   // Figma 146:12354: la tavola prende tutta la larghezza (60 px di margine) e la scheda scende fino al fondo dello schermo; se lo schermo è basso il dettaglio sale (--idy) e la tavola si stringe solo sotto 1060
    /* il documento vero dell'oggetto: la foto del luogo (Wikipedia, o la foto del Figma), l'articolo di giornale, il documento ufficiale */
    const esc=t=>String(t||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    const TESTATE={'Cronaca':'Cronaca di Milano'};
    const gio=(o,quando)=>o.testata?`<div class="testata">${esc(o.testata)}</div><div class="riga"><span>${esc(quando)}</span><span>${esc(nome(o.b))}</span></div><h4>${esc(o.tit)}</h4><div class="cols">${esc(o.txt.length>430?o.txt.slice(0,430).replace(/\s\S*$/,"")+"…":o.txt)}</div>`:`<div class="testata">${esc(TESTATE[o.fonte.split(',')[0]]||'Il Corriere di Porta Nuova')}</div><div class="riga"><span>${esc(quando)}</span><span>${esc(nome(o.b))}</span></div>
      <h4>${esc(o.tit)}</h4><div class="cols">${esc(o.txt||o.tit)} ${esc('Il quartiere cambia volto: tra cantieri, nuove piazze e affitti in salita, chi abita qui da anni si interroga su che cosa resterà.')}</div>`;
    const docEl=o=>{const d=document.createElement('div');const [y,m]=o.d.split('-'),quando=o.solo?y:MESE[+m-1]+' '+y;
      if(o.tipo==='web'||o.web){d.className='doc web';const im=new Image();im.alt=o.tit;im.src=o.big;d.append(im);return d}   // Figma: screenshot della pagina web
      if(o.disegno){d.className='doc flip';d.tabIndex=0;d.setAttribute('role','button');d.setAttribute('aria-label','Gira: disegno o foto');   // Figma: flip immagine
        d.innerHTML=`<div class="giro"><div class="fc fr"><img src="${o.disegno}" alt="Disegno: ${esc(o.tit)}"></div><div class="fc bk"><img src="${o.big}" alt="Foto: ${esc(o.tit)}"></div></div>`;return d}
      if(o.tipo==='foto'||o.big){d.className='doc foto attesa';const im=new Image();im.alt=o.tit;d.append(im);
        const ripiego=/stecca/.test(o.b||'')?IMG+'foto-grande.png':null;   // la Stecca non ha foto su Wikipedia: la foto vera del Figma
        const fine=src=>{src=src||ripiego;if(src){im.onload=()=>d.classList.remove('attesa');im.onerror=()=>{if(src!==ripiego&&ripiego)fine(ripiego);else{d.className='doc giornale';d.innerHTML=gio(o,quando)}};im.src=src}else{d.className='doc giornale';d.innerHTML=gio(o,quando)}};
        if(o.big)fine(o.big);else if(o.b&&INFO[o.b]&&INFO[o.b].wiki)loadPhoto(o.b).then(ph=>fine(ph&&ph.src));else fine(null);
        return d}
      if(o.tipo==='giornale'){d.className='doc giornale';d.innerHTML=gio(o,quando);return d}
      d.className='doc carta';if(o.ente){d.innerHTML=`<div class="int"><span>${esc(o.ente)}</span><span>${esc(quando)}</span></div><h4>${esc(o.tt||o.tit)}</h4><p>${esc(o.txt||o.tit)}</p>`;return d}
      d.innerHTML=`<div class="int"><span>Comune di Milano<br>${o.tipo==='mappa'?'Piano di trasformazione Porta Nuova':'Atti e comunicazioni'}</span><span>${esc(quando)}<br>Prot. ${(o.t*7|0)%9000+1000}/${y}</span></div>
        <h4>${esc(o.tit)}</h4><p>${esc(o.txt||o.tit)}</p><p>Riferimento: ${esc(nome(o.b))}.</p><span class="firma">Il responsabile</span><span class="tim">Agli atti</span>`;return d};
    let mt=0;
    // archivio (Figma: archivio Empty/Full/scroll, default 2040-2044): etichetta sopra l'oggetto, testo che si apre, flip
    const etich=o=>({giornale:'cronaca',web:'cronaca'})[o.tipo]||o.tipo;
    const fxHTML=fx=>String(fx||'').split(' · ').filter(Boolean).map(t=>`<span>${esc(t)}</span>`).join('');
    const riempi=o=>{const [y,m]=o.d.split('-');q('.when .s').textContent=o.solo?y:(o.giorno?o.giorno+' ':'')+MESE[+m-1]+' '+y;q('.when .lime').textContent=o.fonte;
      const h3=q('.inv-txt h3'),bd=q('.inv-txt .body');h3.textContent=o.tit;bd.textContent=o.txt;bd.scrollTop=0;
      bd.style.maxHeight=h3.offsetHeight>30?'104.5px':'';   // titolo su due righe: il testo si accorcia (Figma default 2042)
      bd.classList.toggle('cut',bd.scrollHeight>bd.clientHeight+1);bd.tabIndex=bd.classList.contains('cut')?0:-1;
      q('.inv-txt .fx').innerHTML=fxHTML(o.fx)};
    const tipf=q('.inv-tipf');let tipSu=null;
    const tip=()=>{const s=tipSu;if(!s||!s.dataset.tip){tipf.classList.remove('on');return}   /* solo in hover/focus, centrata sotto il quadratino (Figma: archivio scroll) */
      tipf.textContent=s.dataset.tip;const y=grid.offsetTop+s.offsetTop-grid.scrollTop+139;
      tipf.style.transform=`translate(${grid.offsetLeft+s.offsetLeft+(s.offsetWidth-tipf.offsetWidth)/2}px,${y}px)`;
      tipf.classList.toggle('on',y>grid.offsetTop+100&&y<grid.offsetTop+grid.clientHeight)};
    grid.addEventListener('pointerover',e=>{const s=e.target.closest('.inv-slot');if(s!==tipSu){tipSu=s;tip()}});
    grid.addEventListener('pointerleave',()=>{tipSu=null;tip()});
    grid.addEventListener('focusin',e=>{const s=e.target.closest('.inv-slot');if(s&&s.matches(':focus-visible')){tipSu=s;tip()}});   /* da tastiera sì, col mouse solo in hover */
    grid.addEventListener('focusout',()=>{tipSu=null;tip()});
    let tW=0,blocco=0;
    const apriTesto=()=>{const st=q('.inv-st'),bd=q('.inv-txt .body');if(st.classList.contains('aperto')||!bd.classList.contains('cut'))return false;st.classList.add('aperto');blocco=performance.now()+650;return true};
    const chiudiTesto=()=>{const st=q('.inv-st');if(!st.classList.contains('aperto'))return false;st.classList.remove('aperto');q('.inv-txt .body').scrollTop=0;blocco=performance.now()+650;return true};
    // rotella sulla colonna di destra: giù il documento si rimpicciolisce e il testo sale (Figma: archivio scroll), poi il testo scorre; su, col testo in cima, torna com'era
    const ruota=(dy,t,sc)=>{if(!(t&&t.closest&&t.closest('.inv-txt,.inv-det,.inv-link')))return false;
      const ora=performance.now(),nuovo=ora-tW>220;tW=ora;if(ora<blocco)return q('.inv-st').classList.contains('aperto')||q('.inv-txt .body').classList.contains('cut');
      const bd=q('.inv-txt .body');
      if(!q('.inv-st').classList.contains('aperto'))return dy>0&&apriTesto();
      if(dy<0&&bd.scrollTop<=0){if(nuovo)chiudiTesto();return true}
      bd.scrollTop+=dy/sc;return true};
    q('.inv-txt .body').addEventListener('click',()=>apriTesto());
    q('.inv-txt .body').addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();apriTesto()||chiudiTesto()}});
    // flip: col mouse si gira passandoci sopra; al tocco e con Invio/spazio si gira e resta girato
    el.addEventListener('click',e=>{const f=e.target.closest('.doc.flip');if(f&&matchMedia('(hover:none)').matches)f.classList.toggle('girata')});
    el.addEventListener('keydown',e=>{const f=e.target.closest&&e.target.closest('.doc.flip');if(f&&(e.key==='Enter'||e.key===' ')){e.preventDefault();f.classList.toggle('girata')}});
    /* fonte bloccata (non ancora successa, o da raccogliere nello scenario): si può cliccare, a lato si legge che non è ancora sbloccata */
    const chiusa=o=>o.vuota||o.t>tNow+1e-6||o.dacogliere;
    /* Figma 232:6861 e 232:6974: OPS! Ancora troppo presto (cronometro) / Perso qualcosa? (lente e freccia sullo slot) */
    /* disegno dello stato vuoto secondo il tipo di fonte: attori, audio, giornale, testimonianze, documenti (anche web, video, foto) */
    const catVuoto=o=>o.tipo==='attore'?'attori':o.tipo==='audio'?'audio':o.tipo==='giornale'?'giornale':(/testim/.test(o.tipo||'')||(o.da&&o.tipo!=='video'))?'testimonianze':'documenti';
    const riempiChiusa=o=>{const op=q('.inv-ops'),y=o.d&&o.d.slice(0,4),persa=!!o.dacogliere&&o.t<=tNow+1e-6,X=persa?['perso','Perso qualcosa?','Questa fonte si nasconde in uno degli scenari passati.<br>Ma non temere, tocca sulla freccia per tornare sui tuoi passi e scoprire dove si nasconde.']
        :['presto','Ancora troppo presto!',o.vuota?'Questo spazio si riempirà con le prossime fonti.<br>Vai avanti nella storia per scoprire cosa si nasconde qui!':`Questa fonte si sbloccherà solo nel <b>${y}</b>.<br>Aspetta l’anno giusto per andare alla ricerca di cosa si nasconde qui!`];
      op.querySelector('img').src=`immagini/gioco/inventario/vuoti/${X[0]==='perso'?'lente':'orologio'}-${catVuoto(o)}.svg`;op.querySelector('h3').textContent=X[1];op.querySelector('p').innerHTML=X[2]};
    /* all'apertura niente è selezionato (Figma 232:6761) */
    const niente=()=>{sel=-1;mt++;chiudiTesto();grid.querySelectorAll('.inv-slot').forEach(b=>b.classList.remove('sel'));tip();const st=q('.inv-st');st.classList.remove('blocc');st.classList.add('libero')};
    const mostra=(i,subito)=>{const o=L[i]||(i>=0?{vuota:1}:null);if(!o)return;
      q('.inv-st').classList.remove('libero');
      if(chiusa(o)){sel=i;mt++;chiudiTesto();grid.querySelectorAll('.inv-slot').forEach((b,k)=>b.classList.toggle('sel',k===i));tip();q('.inv-st').classList.add('blocc');riempiChiusa(o);
        const op=q('.inv-ops');op.classList.remove('su');void op.offsetWidth;op.classList.add('su');return}
      q('.inv-st').classList.remove('blocc');sel=i;chiudiTesto();
      if(o.nuovo&&!subito){o.nuovo=false;window.MISS&&MISS.visti.add(o.key||o.ck);const nb=grid.querySelector(`.inv-slot[data-i="${i}"] .inv-new`);if(nb){nb.classList.add('via');setTimeout(()=>nb.remove(),350)}}
      grid.querySelectorAll('.inv-slot').forEach((b,k)=>{b.classList.toggle('sel',k===i);b.setAttribute('aria-selected',String(k===i))});tip();
      const det=q('.inv-det'),tx=q('.inv-txt'),id=++mt;
      const metti=()=>{if(id!==mt)return;const vec=det.querySelector('.doc'),nu=docEl(o);vec.replaceWith(nu);riempi(o);
        requestAnimationFrame(()=>requestAnimationFrame(()=>{det.classList.remove('cambia');tx.classList.remove('cambia')}))};
      if(subito){metti();return}
      det.classList.add('cambia');tx.classList.add('cambia');setTimeout(metti,220)};   // il documento esce e il nuovo entra
    /* vista ingrandita (Figma: inventario-specifico) */
    const zoom=q('.inv-zoom');
    const ingrandisci=()=>{const o=L[sel];if(!o)return;const b=zoom.querySelector('.box');b.innerHTML='';const nu=docEl(o);if(q('.inv-det .doc.girata'))nu.classList.add('girata');b.append(nu);
      q('.inv-st').classList.add('zoomed');requestAnimationFrame(()=>zoom.classList.add('on'));setTimeout(()=>zoom.querySelector('.zx').focus({preventScroll:true}),60)};
    const rimpicciolisci=()=>{if(!zoom.classList.contains('on'))return false;zoom.classList.remove('on');q('.inv-st').classList.remove('zoomed');setTimeout(()=>q('.inv-link').focus({preventScroll:true}),60);return true};
    const barra=()=>{const H=bar.clientHeight,sh=grid.scrollHeight,ch=grid.clientHeight;bar.style.visibility=sh>ch+2?'visible':'hidden';
      const th=39;   // cursore fisso come nel Figma
     thumb.style.height=th+'px';thumb.style.top=((H-th)*grid.scrollTop/Math.max(1,sh-ch))+'px'};
    const scegli=id=>{const c=CHARS.find(x=>x.id===id);if(!c)return;cur=id;L=oggetti(c);if(el.classList.contains('on')&&window.RACC)RACC.visto(id);
      el.querySelectorAll('.inv-tab').forEach(b=>{const on=b.dataset.c===id;b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1});
      q('.inv-head h2').textContent=nome(c.place);q('.inv-head .inv-tag').textContent=c.theme;
      const pt=q('.inv-pt img');pt.src=`immagini/gioco/personaggi/ritratto-${FILE_P(id)}.svg`;
      const n=Math.ceil(Math.max(L.length,4,SOLO_MISS.has(id)&&window.M3?M3.docs:0)/4)*4;let h='';   /* solo gli slot che servono: l'ultima riga si completa, niente file di slot vuoti */
      for(let i=0;i<n;i++){const o=L[i];
        if(!o){h+=`<button class="inv-slot chiuso vuoto" type="button" tabindex="-1" style="--k:${Math.min(i,24)}" role="option" data-i="${i}" aria-label="Slot vuoto"><img src="${IMG}doc-bloccato.svg" alt=""></button>`;continue}
        const y=o.d.slice(0,4);
        if(o.dacogliere&&o.t<=tNow+1e-6){h+=`<span class="inv-slot dacogliere" style="--k:${Math.min(i,24)}" role="option" tabindex="0" data-i="${i}" aria-label="${y}, oggetto ancora da raccogliere" data-tip="${y} - ???"><img src="${IMG}doc-bloccato.svg" alt="">${dentroMis()?'':`<button class="inv-rim" type="button" data-rim="${id}" aria-label="Vai a raccoglierlo" title="Vai a raccoglierlo"><img src="immagini/gioco/documenti/freccia-rimando.svg" alt=""></button>`}</span>`;continue}   /* Figma: MAPPA GIOCO - rimando oggetto */
        h+=o.t>tNow+1e-6?`<button class="inv-slot chiuso" type="button" style="--k:${Math.min(i,24)}" role="option" data-i="${i}" aria-label="Bloccato fino al ${y}" data-tip="${y} - ???"><img src="${IMG}doc-bloccato.svg" alt=""></button>`
          :`<button class="inv-slot" type="button" style="--k:${Math.min(i,24)};${varia(o.key||o.ck||o.tit||String(i))}" role="option" data-i="${i}" aria-label="${y}, ${etich(o)}: ${o.tit.replace(/"/g,'&quot;')}" data-tip="${y} - ${etich(o)}"><img src="${o.img}" alt="">${o.nuovo?'<span class="inv-new" aria-label="Nuovo"><b>NEW</b></span>':''}</button>`}
      grid.innerHTML=h;grid.scrollTop=0;tipSu=null;chiudiTesto();
      niente();requestAnimationFrame(barra)};
    const apri=id=>{alto();const [ml,y]=fmtL(tNow).split(' ');q('.inv-date').innerHTML=`${ml.slice(0,3)} <b>${y}</b>`;
      const ord=ordine();q('.inv-tabs').innerHTML=ord.map((c,k)=>{const no=!CS[c]||CS[c].v===null;return `<button class="inv-tab" type="button" role="tab" data-c="${c}" style="left:${60+364*k}px"${no?' disabled aria-disabled="true"  title="Personaggio bloccato" aria-label="Personaggio bloccato"':''}>${no?'<span class="lk"><img src="immagini/gioco/scena-personaggio/lucchetto.svg" alt=""></span>':NAMES[c]}</button>`}).join('');   // i personaggi bloccati non si possono aprire
      eraPlay=typeof playing!=='undefined'&&playing;setPlay(false);scegli(id||ord[0]);el.classList.add('on');document.body.classList.add('inv-on');window.RACC&&RACC.visto(id||ord[0]);
      setTimeout(()=>{(grid.querySelector('.inv-slot.sel')||q('.inv-x')).focus({preventScroll:true})},50)};
    const chiudi=()=>{if(!el.classList.contains('on'))return;zoom.classList.remove('on');q('.inv-st').classList.remove('zoomed');el.classList.remove('on');document.body.classList.remove('inv-on');if(eraPlay&&!pending&&!ended)setPlay(true);
      const b=document.querySelector(`.fc-inv[data-inv="${cur}"]`);if(b)b.focus({preventScroll:true})};
    window.openInventario=apri;
    /* fonti raccolte su tutte quelle dell'inventario: contano i documenti visibili dei cinque personaggi; restano fuori quelli ancora a terra e quelli delle missioni non fatte */
    window.FONTI=()=>{let tot=0,si=0;const per={video:0,test:0,img:0,doc:0};CHARS.forEach(c=>{if(c.id==='asso'&&(!CS.asso||CS.asso.v===null))return;   /* finché Giovanna non è entrata in scena le sue fonti non contano */
      const L=oggetti(c),ex=window.OGG_EXTRA?OGG_EXTRA(c.id).length:0,att={oper:window.MISS&&MISS.docs,comm:window.M3&&M3.docs}[c.id]||0;
      tot+=L.length+Math.max(0,att-ex);if(CS[c.id]&&CS[c.id].v!==null)L.filter(o=>o.t<=tNow+1e-6&&!o.dacogliere).forEach(o=>{si++;const t=o.tipo==='video'?'video':o.tipo==='foto'?'img':/attore|testim/.test(o.tipo)||o.da?'test':'doc';per[t]++})});
      return {tot,si,pct:tot?Math.round(si/tot*100):0,per}};   /* per: raccolte per tipo (video, testimonianze, immagini, documenti) per la schermata finale */
    const dentroMis=()=>!!document.querySelector('.g-mis.on');
    /* rimando: la freccia blu chiude l'inventario e porta nello scenario dove l'oggetto aspetta di essere raccolto */
    grid.addEventListener('click',e=>{const r=e.target.closest('.inv-rim');if(!r)return;e.stopPropagation();const id=r.dataset.rim;chiudi();
      setTimeout(()=>{if(window.openScenario){const sc=document.querySelector('.g-scen.on');if(sc&&sc.dataset.c===id)return;if(sc)sc.querySelector('.x').click();openScenario(id)}},sc0())},true);
    const sc0=()=>document.querySelector('.g-scen.on')?400:250;
    // tasto nella scheda: apre l'inventario di quel personaggio (senza far partire il clic sulla scheda)
    const dalTasto=e=>{const b=e.target.closest&&e.target.closest('.fc-inv');if(!b)return;e.preventDefault();e.stopPropagation();apri(b.dataset.inv)};
    document.addEventListener('click',dalTasto,true);
    document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.closest&&e.target.closest('.fc-inv'))dalTasto(e)},true);
    q('.inv-x').onclick=chiudi;
    el.addEventListener('click',e=>{const t=e.target.closest('.inv-tab');if(t&&!t.disabled&&t.dataset.c!==cur)scegli(t.dataset.c);if(e.target.closest('.inv-rim'))return;const s=e.target.closest('.inv-slot[data-i]');if(s)mostra(+s.dataset.i)});
    grid.addEventListener('keydown',e=>{const s=e.target.closest&&e.target.closest('span.inv-slot[data-i]');if(s&&(e.key==='Enter'||e.key===' ')){e.preventDefault();mostra(+s.dataset.i)}});
    q('.inv-link').onclick=()=>{const o=L[sel];if(o)open(o.url||'https://www.google.com/search?q='+encodeURIComponent(o.tit+' '+(o.fonte||'')),'_blank','noopener')};   /* il bottone porta alla fonte originale */
    q('.inv-det').addEventListener('click',e=>{const d=e.target.closest('.doc');if(d&&!d.classList.contains('bloccato')&&!(d.classList.contains('flip')&&matchMedia('(hover:none)').matches))ingrandisci()});   /* clic sull'immagine: vista ingrandita su fondo nero */
    zoom.querySelector('.zx').onclick=rimpicciolisci;zoom.querySelector('.pan').onclick=rimpicciolisci;
    grid.addEventListener('scroll',barra,{passive:true});grid.addEventListener('scroll',tip,{passive:true});addEventListener('resize',()=>{if(el.classList.contains('on')){alto();barra()}});
    el.addEventListener('wheel',e=>{if(zoom.classList.contains('on')){const w=e.target.closest&&e.target.closest('.doc.web');if(w){w.scrollTop+=e.deltaY/Math.min(innerWidth/1920,innerHeight/1247);e.preventDefault()}return}
      if(ruota(e.deltaY*(e.deltaMode===1?16:1),e.target,Math.min(innerWidth/1920,innerHeight/1247)))e.preventDefault()},{passive:false});
    // barra trascinabile
    thumb.addEventListener('pointerdown',e=>{e.preventDefault();thumb.setPointerCapture(e.pointerId);const y0=e.clientY,s0=grid.scrollTop,k=(grid.scrollHeight-grid.clientHeight)/Math.max(1,bar.clientHeight-thumb.clientHeight);
      const mv=ev=>{grid.scrollTop=s0+(ev.clientY-y0)/Math.min(innerWidth/1920,innerHeight/1247)*k};thumb.addEventListener('pointermove',mv);thumb.addEventListener('pointerup',()=>thumb.removeEventListener('pointermove',mv),{once:true})});
    // tastiera: Esc chiude, frecce tra gli oggetti e tra le linguette
    el.addEventListener('keydown',e=>{
      if(e.key==='Escape'){e.stopPropagation();if(!rimpicciolisci())chiudi();return}
      const tab=e.target.closest('.inv-tab');
      if(tab&&(e.key==='ArrowLeft'||e.key==='ArrowRight')){const ts=[...el.querySelectorAll('.inv-tab:not(:disabled)')],n=ts[(ts.indexOf(tab)+(e.key==='ArrowRight'?1:-1)+ts.length)%ts.length];scegli(n.dataset.c);n.focus();e.preventDefault();return}
      const s=e.target.closest('button.inv-slot');if(!s)return;const d={ArrowRight:1,ArrowLeft:-1,ArrowDown:4,ArrowUp:-4}[e.key];if(!d)return;e.preventDefault();
      const nx=grid.querySelector(`button.inv-slot[data-i="${+s.dataset.i+d}"]`);if(nx){nx.focus();mostra(+nx.dataset.i)}});
    // il fuoco resta dentro l'inventario
    el.addEventListener('keydown',e=>{if(e.key!=='Tab')return;const f=[...el.querySelectorAll('button:not([tabindex="-1"])')].filter(b=>b.offsetParent);if(!f.length)return;
      const a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){z.focus();e.preventDefault()}else if(!e.shiftKey&&document.activeElement===z){a.focus();e.preventDefault()}});
  }

  // ===== INTRO (Figma "intro"): a ogni apertura, prima della partita; il tasto fa partire la timeline
  {
    const el=document.createElement('div');el.className='g-intro';el.setAttribute('role','dialog');el.setAttribute('aria-label','Abitare il vuoto');
    el.innerHTML=`<div class="gi"><div class="ap-comp"><h1 class="ap-titolo"><span>Abitare<br>il vuoto</span></h1><p class="ap-frase"><span>La trasformazione di <b>Porta Nuova</b><br> tra <b>finanziarizzazione</b> dello spazio urbano<br> e <b>perdita identitaria del quartiere</b></span></p>`
      +`<button class="go" type="button">Inizia l’esperienza<img src="immagini/sito/cta-esperienza.svg" alt=""></button></div></div>`;   /* stessi box e stesso comando dell'apertura del sito, nella stessa posizione */
    el.classList.add('attesa');document.body.append(el);document.body.classList.add('g-in-intro');
    /* entrata identica al sito: il lime sale e si accende, le lettere salgono una dopo l'altra, poi il box bianco e il comando, con lo stesso movimento */
    {const parti=()=>{el.classList.remove('attesa');if(!window.gsap||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
        const E2='power3.out',tl=gsap.timeline(),h1=el.querySelector('.ap-titolo>span'),go=el.querySelector('.go');gsap.set(go,{transition:'none'});
        tl.from(el.querySelector('.ap-titolo'),{autoAlpha:0,y:50,duration:1.5,ease:E2},0);
        if(window.SplitText&&h1){const sp=SplitText.create(h1,{type:'lines,chars',mask:'lines',linesClass:'split-line'});tl.from(sp.chars,{yPercent:110,duration:1.4,ease:E2,stagger:.05},.3)}
        tl.from(el.querySelector('.ap-frase'),{autoAlpha:0,y:50,duration:1.4,ease:E2},.95)
          .from(go,{autoAlpha:0,y:50,duration:1.4,ease:E2,clearProps:'opacity,visibility,transform,transition'},1.3)};
      window.__introParti=parti}
    const alto=()=>el.style.setProperty('--gi-h',(innerHeight*1920/innerWidth)+'px');alto();addEventListener('resize',alto);
    setPlay(false);
    const b=el.querySelector('.go');
    b.onclick=()=>{el.classList.add('via');document.body.classList.remove('g-in-intro');const go=document.getElementById('startBtn');if(go)go.click();else setPlay(true);setTimeout(()=>el.remove(),700)};
    /* INGRESSO: la pagina parte nera; si aspetta che font e mappa siano pronti e che il computer si calmi (fotogrammi regolari),
       poi il nero sfuma e parte l'animazione dell'intro (dal sito, game.html?subito: niente intro, parte la timeline) */
    const subito=new URLSearchParams(location.search).has('subito');
    if(subito){document.body.classList.add('g-attesa');el.style.display='none';try{history.replaceState(null,'',location.pathname)}catch(_){}}
    const nero=document.createElement('div');nero.className='g-entra';document.body.append(nero);document.documentElement.classList.remove('da-sito');   /* il nero della prima pittura passa al velo che sfuma */
    const ridotto=matchMedia('(prefers-reduced-motion: reduce)').matches;
    const calmo=cb=>{const t0=performance.now();let ult=t0,ok=0;const f=t=>{const d=t-ult;ult=t;ok=(typeof R3!=='undefined'&&R3&&d<24)?ok+1:0;
        if(ok>=14||t-t0>3500){cb();return}requestAnimationFrame(f)};requestAnimationFrame(f)};
    (document.fonts?document.fonts.ready:Promise.resolve()).then(()=>calmo(()=>{nero.classList.add('via');setTimeout(()=>nero.remove(),1800);
      if(subito)setTimeout(()=>b.onclick(),ridotto?0:900);else setTimeout(()=>window.__introParti&&__introParti(),ridotto?0:450)}))
  }
  // ===== RACCOLTA (Figma: Raccolta scenario / Raccolta missione / Raccolta cronaca / MAPPA GIOCO - rimando oggetto)
  //   ogni oggetto raccolto vola nella cartella del personaggio, la cartella si apre e in basso sale il box NUOVO DOCUMENTO / FOTO / ARTICOLO;
  //   la cartella torna chiusa quando si apre l'inventario, dove l'oggetto ha il bollino NEW. Nell'inventario gli oggetti dello scenario
  //   non ancora raccolti sono sagome grigie ("2011 - ???") con la freccia blu che riporta nello scenario.
  {
    const R='immagini/gioco/documenti/',FA=R+'folder-aperta.svg',FC='immagini/gioco/inventario/folder.svg';
    const RACC=window.RACC={presi:new Set(),aperte:new Set(),nc:new Set(),riceve:new Set(),su:null,spiegata:false,
      /* documenti nascosti negli scenari passivi: data-k sull'oggetto della scena */
      DOCS:{oper:[
        {key:'s-stecchetta',d:'2009-10',tipo:'foto',img:'immagini/gioco/inventario/foto-laboratorio.png',tit:'La Stecchetta',txt:'Il capannone provvisorio dove le associazioni della ex-Stecca aspettano che le trattative con il comune entrino in vigore.',fonte:'Paolo, Stecca degli artigiani',fx:'+2 Socialità'},   /* TESTO SEGNAPOSTO */
        {key:'s-lettera',d:'2011-10',tipo:'documento',img:R+'doc-lettera.png',big:R+'lettera-grande.jpg',tit:'Lettera aperta all’assessore Masseroli',
          txt:'La lettera esprime una netta opposizione al progetto urbanistico Isola-De Castillia. Il testo evidenzia come la costruzione di 9 edifici (incluso un grattacielo di 28/30 piani) sui giardini di via Confalonieri elimini l’unica area verde di prossimità del quartiere, ritenendo il previsto Campus oltre via De Castillia una soluzione inadeguata e già oggetto di cinque ricorsi al TAR. I residenti si oppongono alla demolizione dello storico edificio della “Stecca degli Artigiani”, chiedendone la messa in sicurezza e il recupero come “Centro per l’Arte e per il Quartiere”. Contestualmente, il Forum richiede la preservazione del verde attuale, lo spostamento delle volumetrie commerciali verso l’asse Garibaldi-Repubblica e la cancellazione del prolungamento di via Volturno per prevenire un aumento dell’inquinamento e del traffico locale.',
          cit:'“I residenti si oppongono alla demolizione dello storico edificio della Stecca degli Artigiani, chiedendone la messa in sicurezza e il recupero come Centro per l’Arte e per il Quartiere”',
          fonte:'Associazione “Isola dell’Arte”, Comitato “I Mille”, Associazione Genitori “F. Confalonieri”',fx:'+2 Socialità'}]},
      doc:(id,k)=>(RACC.DOCS[id]||[]).find(o=>o.key===k),
      ogg:id=>{const c=CHARS.find(x=>x.id===id);return (RACC.DOCS[id]||[]).map(o=>{const p=RACC.presi.has(o.key);return Object.assign({},o,{t:ym(o.d),b:c&&c.place,dacogliere:!p,nuovo:p&&!(window.MISS&&MISS.visti.has(o.key))})})},
      sync:()=>document.querySelectorAll('.fc-inv[data-inv]').forEach(b=>{const on=RACC.aperte.has(b.dataset.inv),i=b.querySelector('img');b.classList.toggle('aperta',on);if(i&&i.getAttribute('src')!==(on?FA:FC))i.src=on?FA:FC}),
      apri:id=>{RACC.aperte.add(id);RACC.sync();renderTray()},
      visto:id=>{if(id&&RACC.aperte.delete(id)){RACC.sync();renderTray()}via()}};
    /* scheda nel vassoio: cartella aperta; alzata finché il box racconta la raccolta */
    const chR=cardHTML;cardHTML=function(c){let h=chR(c);
      if(RACC.aperte.has(c.id))h=h.replace(FC,FA).replace('class="fc-inv"','class="fc-inv aperta"');
      if(RACC.su===c.id)h=h.replace('class="card gcard','class="card gcard racc-su');
      if(RACC.riceve.has(c.id))h=h.replace('class="fc-inv','class="fc-inv riceve');   /* durante la raccolta la cartella resta visibile anche senza il mouse sopra */
      return h};
    /* box in basso (Figma: 706 × 218, a 30% + 30 px) */
    const t=document.createElement('div');t.className='g-racc';t.setAttribute('role','status');t.setAttribute('aria-live','polite');
    t.innerHTML=`<span class="sh"></span><div class="in"><div class="pic"><img alt=""><span class="inv-new" aria-hidden="true"><b>NEW</b></span></div><div class="tx"><div><span class="ti"></span><span class="tt"></span></div><p></p></div></div>`;
    document.body.append(t);let tT=0;
    const via=()=>{clearTimeout(tT);t.classList.remove('on');if(RACC.su){RACC.su=null;renderTray()}};
    t.addEventListener('click',via);RACC.chiudi=via;
    RACC.box=(tipo,tit,txt,img,ms)=>{clearTimeout(tT);t.querySelector('.ti').textContent=tipo;t.querySelector('.tt').textContent=tit;t.querySelector('p').textContent=txt||'';t.querySelector('.pic img').src=img;
      const nb=t.querySelector('.inv-new');nb.style.animation='none';void nb.offsetWidth;nb.style.animation='';
      t.classList.remove('on');void t.offsetWidth;t.classList.add('on');tT=setTimeout(via,ms||3200);   /* visibile poco: non deve coprire il resto */
      const da=RACC._da;RACC._da=null;
      if(da&&window.gsap&&!MR.matches){   /* la miniatura esce dalla cartella e si posa nel box (posizione finale calcolata dalle misure Figma: il box sta ancora salendo) */
        const fk=innerWidth/1920,px=(606+115.5)*fk,py=innerHeight-67*fk-t.offsetHeight/2*fk;
        gsap.fromTo(t.querySelector('.pic'),{x:(da.x-px)/fk,y:(da.y-py)/fk,scale:.3,rotation:-10},{x:0,y:0,scale:1,rotation:0,duration:.7,ease:'expo.out',clearProps:'transform'})}};
    /* VOLO NELL'ARCHIVIO (il momento firma della raccolta): l'oggetto si stacca da dov'era (un'eco lime segna la presa), fa un arco fino
       alla cartella del personaggio, che compare e si apre prima che arrivi, lo inghiotte con un sobbalzo e segna +1; poi il box racconta
       cosa è stato raccolto e la sua miniatura esce dalla cartella. Il volo insegue la cartella anche se il vassoio si ridisegna.
       Con "riduci movimento": niente volo, la cartella si accende di lime. */
    const MR=matchMedia('(prefers-reduced-motion: reduce)');
    RACC.vola=(r0,img,ico,poi)=>{
      const cid=ico&&ico.closest('.gcard')?ico.closest('.gcard').dataset.c:null;
      const get=()=>ico&&ico.isConnected?ico:(cid?(ico=document.querySelector(`#tray .gcard[data-c="${cid}"] .fc-inv`)):null);
      const tieni=on=>{if(cid){on?RACC.riceve.add(cid):RACC.riceve.delete(cid)}const i=get();if(i)i.classList.toggle('riceve',on)};
      const centro=()=>{const i=get();if(!i)return null;const r=i.getBoundingClientRect();return{x:r.left+r.width/2,y:r.top+r.height/2,w:r.width}};
      if(!ico||!window.gsap){poi&&poi();return}
      tieni(true);
      const fine=()=>{const c=centro();RACC._da=c;poi&&poi();const i=get();setTimeout(()=>tieni(false),1800);return i};
      if(MR.matches){const i=fine();if(i)gsap.fromTo(i,{boxShadow:'0 0 0 5px rgba(221,250,14,1)'},{boxShadow:'0 0 0 5px rgba(221,250,14,0)',duration:1.2,ease:'power1.in',clearProps:'boxShadow'});return}
      const v=document.createElement('img');v.src=img;v.className='g-vola';Object.assign(v.style,{left:r0.left+'px',top:r0.top+'px',width:r0.width+'px',height:r0.height+'px'});document.body.append(v);
      const eco=document.createElement('span');eco.className='g-eco';Object.assign(eco.style,{left:r0.left+'px',top:r0.top+'px',width:r0.width+'px',height:r0.height+'px'});document.body.append(eco);
      gsap.fromTo(eco,{scale:.9,autoAlpha:1},{scale:1.35,autoAlpha:0,duration:.55,ease:'power2.out',onComplete:()=>eco.remove()});
      const c0={x:r0.left+r0.width/2,y:r0.top+r0.height/2};let c1=centro()||c0;
      const dist=Math.hypot(c1.x-c0.x,c1.y-c0.y),alto=Math.min(260,60+dist*.35),dur=Math.min(1,Math.max(.6,dist/1300));
      const lato=Math.max(r0.width,r0.height,1),su=Math.min(1.9,Math.max(1.12,110/lato)),s1=Math.max(.08,(c1.w||60)*.6/lato),cresce=gsap.parseEase('power3.in');   /* su: nella presa l'oggetto cresce fino a ~110 px, così si legge in volo; si rimpicciolisce solo entrando nella cartella */
      const p={t:0};let aperta=false;
      gsap.timeline({onComplete:()=>{v.remove();
          const i=fine();if(!i)return;   /* fine() apre la cartella (il vassoio si ridisegna): il sobbalzo va sulla cartella nuova */
          gsap.fromTo(i,{scaleX:1.28,scaleY:.78,rotation:0},{scaleX:1,scaleY:1,duration:.6,ease:'back.out(3)',clearProps:'transform'});
          const b=document.createElement('span');b.className='g-piu';b.textContent='+1';document.body.append(b);
          const asse=()=>{const c=centro();if(c){b.style.left=c.x+'px';b.style.top=c.y-c.w/2+'px'}};asse();   /* sempre sull'asse dell'icona dell'archivio, anche se la scheda si muove */
          gsap.timeline({onUpdate:asse,onComplete:()=>b.remove()}).fromTo(b,{xPercent:-50,yPercent:-50,y:0,scale:.5,autoAlpha:0},{y:-26*innerWidth/1920,scale:1,autoAlpha:1,duration:.35,ease:'back.out(2.4)'}).to(b,{y:-46*innerWidth/1920,autoAlpha:0,duration:.35,ease:'power2.in'},'+=.9')}})
        .to(v,{y:-22,scale:su,rotation:-6,duration:.28,ease:'power2.out'})
        .to(p,{t:1,duration:dur,ease:'power2.inOut',onUpdate(){
          const k=p.t,c=centro()||c1,u=1-k;c1=c;
          const mx=(c0.x+c.x)/2,my=Math.min(c0.y,c.y)-alto,x=u*u*c0.x+2*u*k*mx+k*k*c.x,y=u*u*(c0.y-22)+2*u*k*my+k*k*c.y;
          gsap.set(v,{x:x-c0.x,y:y-c0.y,scale:su+(s1-su)*cresce(k),rotation:-6+20*k,autoAlpha:k>.85?1-(k-.85)/.15:1});
          if(!aperta&&k>.55){aperta=true;const i=get();   /* la cartella si apre prima che l'oggetto arrivi */
            if(i){const im=i.querySelector('img');if(im)im.src=FA;gsap.to(i,{scale:1.18,rotation:-8,duration:.22,ease:'power2.out'})}}}})};
    /* raccolto: id = personaggio; o = {tipo:'NUOVO DOCUMENTO', tit, txt, img}; da = rettangolo di partenza; ico = cartella d'arrivo */
    RACC.prendi=(id,o,da,ico)=>RACC.vola(da,o.img,ico,()=>RACC.apri(id));
    /* missioni: finita un'interazione la fonte parte dal personaggio con cui si è parlato (o dal tasto) e vola nella cartella della scheda in basso */
    RACC.daMissione=(root,k)=>{const sc=root.querySelector('.sc.on')||root,b=sc.querySelector(`.mi[data-mi="${k}"]`)||root.querySelector(`.mi[data-mi="${k}"]`);
      const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).opacity>.1};
      if(b&&vis(b)){const rb=b.getBoundingClientRect(),cx=rb.left+rb.width/2,cy=rb.top+rb.height/2;let best=null,bd=1e9;
        sc.querySelectorAll('img.fg').forEach(f=>{if(!vis(f))return;const r=f.getBoundingClientRect(),d=Math.hypot(r.left+r.width/2-cx,r.top+r.height*.35-cy);if(d<bd&&d<innerWidth*.22){bd=d;best=r}});
        if(best){const w=Math.min(110,best.width*.7);return new DOMRect(best.left+best.width/2-w/2,best.top+best.height*.28-w/2,w,w)}return rb}
      return new DOMRect(innerWidth/2-55,innerHeight/2-55,110,110)};
    RACC.inMissione=(root,k,id,img,poi)=>{const ico=root.querySelector('.sc.on .box .fc-inv')||root.querySelector('.box .fc-inv');const fatto=()=>{RACC.apri(id);poi&&poi()};
      if(!ico||!img){fatto();return}RACC.vola(RACC.daMissione(root,k),img,ico,fatto)};
    /* cronaca: la notizia sul luogo di un personaggio va diretta nella sua cartella, senza animazione (la cartella si apre e la fonte ha il NEW) */
    NOTIZIE.dopo.push(it=>{const chi=it.n.chi.filter(id=>CS[id]&&CS[id].v!==null&&!(window.SOLO_MISS&&SOLO_MISS.has(id)));   /* la cronaca non va nella cartella di Nicola */
      if(!chi.length)return;chi.forEach(id=>{RACC.nc.add(id+'|'+it.b+'|'+String(it.txt).slice(0,40));RACC.aperte.add(id)});RACC.sync()});
  }
  // ===== FONTI NELLO SCENARIO (la cartella si apre al passaggio) e messaggi di blocco dentro le scene. Nelle missioni le fonti vanno da sole nell'inventario (17/12/2026)
  //   lontano: bordo lime · vicino al personaggio: tinta di lime · hover: etichetta con tipo e titolo, e la cartella si apre · clic: vola nella cartella, +1
  const VICINO=260;
  const cartella=(b,ico)=>{const su=()=>{const i=ico();if(i&&i.querySelector('img'))i.querySelector('img').src='immagini/gioco/documenti/folder-aperta.svg'},giu=()=>{const i=ico();if(i&&i.querySelector('img')&&!RACC.aperte.has(i.dataset.inv))i.querySelector('img').src='immagini/gioco/inventario/folder.svg'};
    b.addEventListener('pointerenter',su);b.addEventListener('focus',su);b.addEventListener('pointerleave',giu);b.addEventListener('blur',giu)};
  /* velo scuro sulla scena: restano accesi solo gli elementi di "su"; in basso un riquadro (ATTENZIONE o TUTORIAL). Un clic o la freccia lo chiudono */
  const SCENA={giu:null,vela(sc,su,{img='',tag='Attenzione',lime=false,tit='',txt='',freccia=false,poi}={}){
    if(SCENA.giu)SCENA.giu();const host=sc.querySelector('.w')||sc.querySelector('.st'),v=document.createElement('span'),b=document.createElement('div');v.className='vs-velo';host.append(v);
    b.className='vs-box'+(freccia?' tut':'');b.setAttribute('role','status');b.innerHTML=`<span class="vs-sh"></span><div class="vs-in"><span class="vs-im">${img}</span><div class="vs-tx"><span class="vs-tag${lime?' lime':''}">${tag}</span>${tit?`<h4>${tit}</h4>`:''}<p>${NB(txt)}</p></div></div>${freccia?'<button class="av" type="button" aria-label="Ho capito"><img src="immagini/gioco/missione-paolo/avanti.svg" alt=""></button>':''}`;
    sc.querySelector('.ui').append(b);su.forEach(e=>e.classList.add('vs-su'));sc.classList.add('velata');const t0=performance.now();
    {const B=b.getBoundingClientRect();if(su.some(e=>{const r=e.getBoundingClientRect();return r.left<B.right+20&&r.right>B.left-20&&r.bottom>B.top-40&&r.top<B.bottom+20}))b.classList.add('alto')}
    const giu=()=>{if(SCENA.giu!==giu)return;SCENA.giu=null;v.remove();b.remove();su.forEach(e=>e.classList.remove('vs-su'));sc.classList.remove('velata');poi&&poi()};
    SCENA.giu=giu;const clic=e=>{e.stopPropagation();if(performance.now()-t0>350)giu()};v.addEventListener('click',clic);b.addEventListener('click',clic);
    if(freccia)setTimeout(()=>b.isConnected&&b.querySelector('.av').focus({preventScroll:true}),400);return giu}};
  const LUCCO='<img class="lk" src="immagini/gioco/interfaccia/lucchetto.svg" alt="">';
  /* foto da rivelare strofinando (Figma: Foto A / Foto2): si trascina il cerchio sul disegno e sotto compare la foto; poi sale l'approfondimento */
  const rivelaHTML=(cls,disegno,foto,fl,ft,fw,fh,pi,tit,txt)=>{const M='immagini/gioco/missione-nicola/',O='immagini/gioco/missione-paolo/';return `<section class="sc ${cls} rivela"><div class="st">${disegno}<span class="cornice" style="left:${fl}px;top:${ft}px;width:${fw}px;height:${fh}px"></span>
        <span class="velo-f"><img src="${M}velo-foto.svg" alt=""></span>
        <span class="foto" style="left:${fl}px;top:${ft}px;width:${fw}px;height:${fh}px"><img src="${foto}" alt="" style="height:${pi[0]}%;left:${pi[1]}%;top:${pi[2]}%;width:${pi[3]}%"></span><div class="istr" style="left:${fl}px;top:${ft}px">Trascina il cursore per rivelare l’immagine</div>
        <img class="cerchio" src="${M}cerchio.svg" alt=""><img class="sh-b" src="${O}ombra-basso.png" alt=""><img class="sh-t" src="${O}ombra-alto.png" alt=""></div>
        <div class="ui"><button class="xg" type="button" aria-label="Chiudi"><img src="immagini/gioco/interfaccia/cmd-x-grigio.svg" alt=""></button>
        <div class="apf"><span class="ap-sh"></span><div class="ap-in"><span class="ti">Approfondimento</span><h4>${tit}</h4><p>${txt}</p></div></div></div></section>`};
  const rivelaMotore=(el,vai)=>{
    const apri=cls=>{const sc=el.querySelector('.'+cls);sc.classList.remove('vista','tocca');const f=sc.querySelector('.foto');
      const cv=document.createElement('canvas');cv.width=287;cv.height=184;const cx=cv.getContext('2d',{willReadFrequently:true});sc._cv=cv;sc._cx=cx;f.style.webkitMaskImage=f.style.maskImage=`url(${cv.toDataURL()})`;
      vai(cls)};
    const finita=sc=>{sc.classList.add('vista');sc.querySelector('.foto').style.webkitMaskImage=sc.querySelector('.foto').style.maskImage='';setTimeout(()=>sc.querySelector('.xg').focus({preventScroll:true}),600)};
    [...el.querySelectorAll('.rivela')].forEach(sc=>{const st=sc.querySelector('.st'),f=sc.querySelector('.foto'),ce=sc.querySelector('.cerchio');let giu=false,raf=0,ultimo=null;
      const scena=e=>{const r=st.getBoundingClientRect();return [(e.clientX-r.left)/r.width*1920,(e.clientY-r.top)/r.height*1247]};
      const muovi=e=>{const [x,y]=scena(e);ce.style.translate=`${x-125}px ${y-125}px`;sc.classList.add('cur');
        if(!giu||sc.classList.contains('vista'))return;const cv=sc._cv,cx=sc._cx,fx=(x-243)/1433*cv.width,fy=(y-158.5)/920*cv.height,R=125/1433*cv.width;
        cx.fillStyle='#000';cx.beginPath();if(ultimo){cx.lineWidth=R*2;cx.lineCap='round';cx.strokeStyle='#000';cx.moveTo(ultimo[0],ultimo[1]);cx.lineTo(fx,fy);cx.stroke();cx.beginPath()}cx.arc(fx,fy,R,0,7);cx.fill();ultimo=[fx,fy];
        if(!raf)raf=requestAnimationFrame(()=>{raf=0;f.style.webkitMaskImage=f.style.maskImage=`url(${cv.toDataURL()})`;
          const d=cx.getImageData(0,0,cv.width,cv.height).data;let n=0,t=0;for(let i=3;i<d.length;i+=32){t++;if(d[i]>0)n++}if(n/t>.6)finita(sc)})};
      st.addEventListener('pointerdown',e=>{if(e.button!==0||sc.classList.contains('vista'))return;e.preventDefault();giu=true;sc.classList.add('tocca');   /* appena si comincia a trascinare l'istruzione sparisce */ultimo=null;try{st.setPointerCapture(e.pointerId)}catch(_){}muovi(e)});
      st.addEventListener('pointermove',muovi);
      const su=()=>{giu=false;ultimo=null};st.addEventListener('pointerup',su);st.addEventListener('pointercancel',su);st.addEventListener('pointerleave',()=>sc.classList.remove('cur'));
      sc.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&!sc.classList.contains('vista')&&e.target.closest('.st')){e.preventDefault();finita(sc)}});
      st.tabIndex=0;st.setAttribute('role','button');st.setAttribute('aria-label','Rivela la foto (Invio)')});
    return apri};
  /* finestra MISSIONE COMPLETATA: uguale per tutte, cambiano il nome dell'edificio e i numeri */
  /* (Figma M3 - Fine Missione) due pagine: prima i numeri, poi con la freccia il racconto di come finisce; la freccia successiva fa quello che faceva prima */
  document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.fmw.on .fm3-av');if(!b)return;const w=b.closest('.fmw');if(!w.querySelector('.fm3-rac')||w.classList.contains('rac'))return;e.stopImmediatePropagation();e.preventDefault();w.classList.add('rac');setTimeout(()=>b.focus({preventScroll:true}),400)},true);
  new MutationObserver(m=>m.forEach(x=>{const w=x.target;if(w.classList&&w.classList.contains('rac')&&!w.classList.contains('on'))w.classList.remove('rac')   /* solo se c'è: remove() riscrive l'attributo comunque e l'osservatore si richiamerebbe all'infinito */})).observe(document.documentElement,{subtree:true,attributes:true,attributeFilter:['class']});
  const fineHTML=(tit,fonti,tot,rac)=>`<div class="fmw" role="dialog" aria-modal="true" aria-label="Missione completata"><div class="fmf">
          <span class="fm3-sh"></span><span class="fm3-bx"></span>
          <img class="fm3-stelle" src="immagini/gioco/missione-nicola/stelle.svg" alt="Tre stelle">
          <h2 class="fm3-tit"><span>${tit}</span></h2><p class="fm3-tag">Missione completata</p>
          <div class="fm3-txt"><p><b>+${fonti}</b> fonti raccolte</p><p><b>+1</b> personaggio sbloccato</p></div>${rac?`<p class="fm3-rac">${NB(rac)}</p>`:''}
          <div class="fm3-cnt"><span>${tot}/${tot}</span></div>
          <button class="fm3-av" type="button" aria-label="Avanti"><img src="immagini/gioco/missione-paolo/avanti.svg" alt=""></button>
        </div></div>`;
  // ===== PERCORSI A PIEDI: griglia del terreno libero, strada più corta (A*) e punto raggiungibile più vicino a un oggetto. Li usano lo scenario passivo e le missioni
  const PASSI_SU=libero=>{const W=1920,H=1247,G=20,NX=W/G,NY=Math.ceil(H/G),griglia=new Uint8Array(NX*NY),cella=i=>[(i%NX+.5)*G,((i/NX|0)+.5)*G];
    const aggiorna=()=>{for(let i=0;i<griglia.length;i++)griglia[i]=libero(...cella(i))?1:0};aggiorna();
    const vicina=(x,y,max)=>{let m=-1,d0=max;for(let i=0;i<griglia.length;i++)if(griglia[i]){const [a,b]=cella(i),d=Math.hypot(a-x,b-y);if(d<d0){d0=d;m=i}}return m};
    const vista=(a,b)=>{const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/7);for(let k=1;k<n;k++)if(!libero(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))return false;return true};
    /* A* sulla griglia, poi il percorso si tende: restano solo i punti dove serve girare */
    const strada=(a,b)=>{if(libero(...a)&&vista(a,b))return [b];const s=vicina(a[0],a[1],1e9),f=vicina(b[0],b[1],140);if(s<0||f<0)return null;
      const g=new Float64Array(griglia.length).fill(1e9),da=new Int32Array(griglia.length).fill(-1),ap=[s],fatto=new Uint8Array(griglia.length),[fx,fy]=cella(f),h=i=>{const [x,y]=cella(i);return Math.hypot(x-fx,y-fy)};g[s]=0;
      while(ap.length){let k=0;for(let i=1;i<ap.length;i++)if(g[ap[i]]+h(ap[i])<g[ap[k]]+h(ap[k]))k=i;const c=ap.splice(k,1)[0];if(c===f)break;if(fatto[c])continue;fatto[c]=1;const cx=c%NX,cy=c/NX|0;
        for(let dy=-1;dy<2;dy++)for(let dx=-1;dx<2;dx++){const x=cx+dx,y=cy+dy;if((!dx&&!dy)||x<0||y<0||x>=NX||y>=NY)continue;const q=y*NX+x;if(!griglia[q]||fatto[q]||(dx&&dy&&!(griglia[cy*NX+x]&&griglia[y*NX+cx])))continue;
          const w=g[c]+(dx&&dy?1.4142:1)*G;if(w<g[q]){g[q]=w;da[q]=c;ap.push(q)}}}
      if(s!==f&&da[f]<0)return null;const P=[b];for(let i=f;i!==-1;i=da[i])P.unshift(cella(i));P.unshift(a);
      const out=[];let i=0;while(i<P.length-1){let j=P.length-1;while(j>i+1&&!vista(P[i],P[j]))j--;out.push(P[j]);i=j}return out};
    /* il punto più vicino a p tra quelli dove si può davvero arrivare partendo da a */
    const accanto=(a,p)=>{const s=vicina(a[0],a[1],1e9);if(s<0)return null;const visto=new Uint8Array(griglia.length),c=[s];visto[s]=1;let m=s,d0=1e9;
      while(c.length){const i=c.pop(),[x,y]=cella(i),d=Math.hypot(x-p[0],y-p[1]);if(d<d0){d0=d;m=i}const cx=i%NX,cy=i/NX|0;
        for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const u=cx+dx,v=cy+dy,q=v*NX+u;if(u<0||v<0||u>=NX||v>=NY||visto[q]||!griglia[q])continue;visto[q]=1;c.push(q)}}
      return cella(m)};
    /* il personaggio non arriva addosso al punto: si ferma "via" px di strada prima (se è già così vicino non si muove) */
    const fermati=(da,s,via)=>{if(!s)return null;const P=[da,...s];let resta=-via;for(let i=1;i<P.length;i++)resta+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);const out=[];
      for(let i=1;i<P.length&&resta>1;i++){const [a,b]=[P[i-1],P[i]],d=Math.hypot(b[0]-a[0],b[1]-a[1]);if(d<=resta){out.push(b);resta-=d}else{out.push([a[0]+(b[0]-a[0])*resta/d,a[1]+(b[1]-a[1])*resta/d]);resta=0}}return out.length?out:null};
    return {griglia,cella,aggiorna,vicina,vista,strada,accanto,fermati}};
  // ===== SCENARIO PASSIVO (Figma "SCENARIO PASSIVO"): cliccando un personaggio che non chiama si entra nel suo luogo e lo si esplora
  //   Paolo ha l'illustrazione della Stecca; gli altri, finché non hanno la loro, vedono il loro luogo sulla mappa, da vicino
  {
    const SC='immagini/gioco/scena-personaggio/';
    const ILL={oper:{bg:SC+'stecca.png',fig:SC+'paolo-in-piedi.png',testo:'Qui nella Stecchetta le associazioni della ex-Stecca aspettano che le trattative con il comune entrino in vigore.'},
      asso:{bg:'immagini/gioco/missione-giovanna/stanza.jpg',scena:'stanza',fig:SC+'giovanna-in-piedi.png'}};   /* Giovanna: il suo soggiorno, la stessa stanza della missione */
    /* luoghi con due immagini, prima e dopo la missione del personaggio. Luca e Silvia non hanno ancora la missione giocabile: il cambio avviene alla data del loro pallino sulla timeline.
       Figure intere (cartella __IN PIEDI, riportate al formato di nicola-fronte: 439 × 700, corpo alto 640 px): Nicola di fronte, Luca e Giovanna di spalle, Silvia di fronte */
    const LUOGHI={comm:{nome:'bosco',dopo:()=>!!(window.M3&&M3.done)&&tNow>=ym('2018-12')-1e-6,fig:'immagini/gioco/missione-nicola/nicola-fronte.png',muto:'2020-03'},   /* muto: da quella data niente fumetto */
      sing:{nome:'corso',dopo:()=>tNow>=ym('2023-06')-1e-6,fig:SC+'silvia-in-piedi.png'},fam:{nome:'gae',dopo:()=>tNow>=ym('2012-12')-1e-6,fig:SC+'luca-in-piedi.png',prima:'Per ora è solo un cantiere. Dicono che qui ci sarà una piazza, e poi un grande parco.'}};
    const illDi=id=>{if(id==='oper'&&window.MISS&&MISS.done&&tNow>=ym('2007-04')-1e-6)return {...ILL.oper,bg:SC+'stecca-dopo.jpg',scena:'stecca-dopo'};   /* Paolo dopo la missione: la nuova Stecca (21/12) */
      if(ILL[id])return ILL[id];const L=LUOGHI[id];if(!L)return null;const n=L.nome+(L.dopo()?'-dopo':'-prima');return {bg:SC+n+'.jpg',fig:L.fig,muto:L.muto,scena:n}};
    const el=document.createElement('div');el.className='g-scen';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');
    el.innerHTML=`<div class="st"><img class="bg" alt=""><img class="bg davanti" alt="" aria-hidden="true"><span class="ombra" aria-hidden="true"><img src="${SC}ombra.svg" alt=""></span><img class="gamba gs" alt="" aria-hidden="true"><img class="gamba gd" alt="" aria-hidden="true"><img class="fig" alt="">
      <button class="ogg g1" type="button" data-tipo="documento" data-k="s-lettera" aria-label="Raccogli la fonte"><span class="at-og"><img class="pic" src="immagini/gioco/documenti/doc-terra.png" alt=""><i style="--im:url(immagini/gioco/documenti/doc-terra.png)"></i></span><span class="at-tag"><b></b><em></em></span></button>
      <button class="ogg g2" type="button" data-tipo="foto" data-k="s-stecchetta" aria-label="Raccogli la fonte"><span class="at-og"><img class="pic" src="${SC}foto.png" alt=""><i style="--im:url(immagini/gioco/scena-personaggio/foto.png)"></i></span><span class="at-tag"><b></b><em></em></span></button>
      <button class="ogg g3" type="button" data-tipo="foto" data-k="s-parco2020" aria-label="Raccogli la fonte"><span class="at-og"><img class="pic" src="immagini/gioco/documenti/terra-foto.svg" alt=""><i style="--im:url(immagini/gioco/documenti/terra-foto.svg)"></i></span><span class="at-tag"><b></b><em></em></span></button>
            <div class="fum" aria-live="polite"><img class="sh" src="${SC}fumetto-ombra.svg" alt=""><img src="${SC}fumetto.svg" alt=""><p><span></span></p></div></div>
      <div class="ui"><div class="fum"><img class="sh" src="${SC}fumetto-ombra.svg" alt=""><img src="${SC}fumetto.svg" alt=""><p><span></span></p></div><div class="date"></div><button class="x" type="button" aria-label="Esci dallo scenario"><img src="${SC}chiudi.svg" alt=""></button>
      <div class="box"><span class="sh"></span><div class="bd"><div><div class="nm"></div><div class="sb"></div><span class="fc-inv" role="button" tabindex="0" aria-label="Inventario"><img src="immagini/gioco/inventario/folder.svg" alt=""></span></div>
        <div class="lo"><div class="bars" style="align-self:stretch"></div></div></div></div></div>`;
    document.body.append(el);
    const q=s=>el.querySelector(s);let cur=null,eraPlay=false,cam0=null,versoOgg=(o,poi)=>poi();
    const ultimo=c=>{let t='';c.ev.forEach(e=>{if(ym(e[0])<=tNow+1e-6)t=e[2]});return t};
    const apri=id=>{const c=CHARS.find(x=>x.id===id),s=CS[id];if(!c||!s)return;cur=id;
      const I=illDi(id);el.classList.toggle('ill',!!I);el.classList.toggle('nofig',!!I&&!I.fig);if(I&&I.scena)el.dataset.scena=I.scena;else delete el.dataset.scena;
      el.dataset.c=id;if(I){el.querySelectorAll('.bg').forEach(b=>b.src=I.bg);if(I.fig)q('.fig').src=I.fig;el.querySelectorAll('.ogg').forEach(o=>{const d=window.RACC&&RACC.doc(id,o.dataset.k),c=!d||tNow<ym(d.d)-1e-6||RACC.presi.has(d.key);o.classList.toggle('preso',c);o.classList.toggle('subito',c);o.hidden=!d||tNow<ym(d.d)-1e-6;if(d){o.querySelector('.at-tag b').textContent=d.tipo==='foto'?'Nuova foto':'Nuovo documento';o.querySelector('.at-tag em').textContent=d.tit}})}
      else{const a=anchorOf(c.place);cam0={...cam};if(a&&window.animateCam)animateCam({...cam,tx:a[0],ty:a[1],zoom:Math.min(ZOOM_MAX,4)},900)}   // senza illustrazione: la mappa si avvicina al suo luogo
      el.querySelectorAll('.fum span').forEach(x=>x.textContent=(I&&tNow>=2007&&I.testo)||ultimo(c)||(LUOGHI[id]&&LUOGHI[id].prima)||'Qui è dove vive la sua storia.');
      q('.st>.fum').hidden=!!(I&&I.muto&&tNow>=ym(I.muto)-1e-6);
      /* il fumetto si apre all'inizio (animato) e dopo qualche secondo sparisce */
      const fu=el.querySelectorAll('.fum');fu.forEach(f=>f.classList.remove('via'));clearTimeout(el._fum);
      const lun=(el.querySelector('.fum span')||{}).textContent||'';el._fum=setTimeout(()=>fu.forEach(f=>f.classList.add('via')),Math.min(9000,Math.max(4500,1400+lun.length*45)));
      const [ml,y]=fmtL(tNow).split(' ');q('.date').innerHTML=`${ml.slice(0,3)} <b>${y}</b>`;
      q('.nm').textContent=NAMES[id];q('.sb').textContent=subOf(c);q('.box .fc-inv').dataset.inv=id;window.RACC&&RACC.sync();q('.box .fc-inv').setAttribute('aria-label','Inventario di '+NAMES[id]);
      q('.bars').innerHTML=BARRE.html(s,id);BARRE.delta(q('.bars'),'scen');
      el.setAttribute('aria-label','Scenario di '+NAMES[id]);
      eraPlay=typeof playing!=='undefined'&&playing;setPlay(false);el.classList.add('on');document.body.classList.add('g-in-scen');
      setTimeout(()=>q('.x').focus({preventScroll:true}),60)};
    const chiudi=()=>{if(!el.classList.contains('on'))return;el.classList.remove('on');document.body.classList.remove('g-in-scen');
      if(cam0&&window.animateCam){animateCam(cam0,900);cam0=null}
      const rip=eraPlay||window.SCEN_RIPARTI;window.SCEN_RIPARTI=false;if(rip&&!pending&&!ended)setPlay(true)};   /* anche se lo scenario l'ha aperto il tutorial (tempo già fermo), uscendo la linea del tempo riparte */
    const scala=()=>el.style.setProperty('--sk',Math.max(innerWidth/1920,innerHeight/1247));scala();addEventListener('resize',scala);   // la scena copre lo schermo
    window.openScenario=apri;
    q('.x').onclick=chiudi;
    /* raccolto: l'oggetto vola dentro l'icona dell'inventario nel box del personaggio (l'inventario non si apre) */
    const raccogli=o=>{if(o.classList.contains('preso'))return;const pic=o.querySelector('.pic'),ico=q('.box .fc-inv'),r0=pic.getBoundingClientRect(),d=RACC.doc(cur,o.dataset.k);
      o.classList.add('preso','subito');if(d)RACC.presi.add(d.key);
      RACC.prendi(cur,{tipo:d&&d.tipo==='foto'?'Nuova foto':'Nuovo documento',tit:d?d.tit:'',txt:d?('cit' in d?d.cit:d.txt):'',img:d?(d.pic||d.img):pic.src},r0,ico)};
    el.querySelectorAll('.ogg').forEach(o=>{o.onclick=()=>{if(!o.classList.contains('preso'))versoOgg(o,()=>raccogli(o))};cartella(o,()=>q('.box .fc-inv'))});
    el.addEventListener('keydown',e=>{if(e.key==='Escape'&&!document.querySelector('.inv.on')){e.stopPropagation();chiudi()}});
    // --- CAMMINATA: tieni premuto e trascina sulla scena, il personaggio segue il percorso disegnato (un clic: va dritto lì); frecce da tastiera
    {const st=q('.st'),fig=q('.fig'),omb=q('.ombra'),fum=q('.st>.fum'),gambe=[...el.querySelectorAll('.gamba')],K=1920/1400;
      /* per ogni illustrazione: dove poggiano i piedi nel frame Figma e il terreno libero (px della scena 1920 × 1247) */
      /* 20/12: tutti i personaggi alti uguale nel proprio scenario, come Paolo (la sua figura base equivale a l = 205) */
      const LP=205;
      const POSE={oper:{piedi:[1583.4,1143.2],suolo:[[0,490],[330,690],[505,785],[518,930],[858,690],[945,612],[1190,716],[1400,600],[1400,1044],[0,1044]].map(([x,y])=>[x*K,y*K-179.9])},
        /* Nicola davanti al Bosco: l = larghezza della figura; davanti = il lampione, che gli passa davanti */
        'bosco-prima':{l:LP,piedi:[1300,850],suolo:[[470,1247],[620,1170],[840,1030],[1040,890],[1230,745],[1400,625],[1560,515],[1690,420],[1690,770],[1480,970],[1190,1240]]},
        'bosco-dopo':{l:LP,piedi:[1370,1150],suolo:[[0,945],[560,1025],[575,1075],[850,1118],[910,1075],[960,985],[1370,1010],[1560,910],[1800,790],[1800,1010],[1680,1040],[1665,1205],[1600,1232],[1535,1205],[1525,1060],[1480,1060],[1470,1235],[0,1235]],
          davanti:'1088px 780px,1105px 765px,1160px 755px,1215px 765px,1230px 780px,1215px 800px,1182px 898px,1182px 925px,1174px 930px,1174px 1247px,1146px 1247px,1146px 930px,1140px 925px,1140px 898px,1103px 800px'},
        /* Luca, Silvia, Giovanna (20/12/2026): l scelta a occhio sulle misure delle scene (porte, recinzioni, sedie) */
        'gae-prima':{l:LP,piedi:[960,1010],suolo:[[790,1247],[790,700],[720,570],[1110,570],[1160,930],[1300,960],[1600,870],[1780,960],[1780,1247]]},
        'gae-dopo':{l:LP,piedi:[840,1215],suolo:[[100,965],[500,990],[950,965],[1060,1000],[1060,1247],[620,1247],[360,1085],[100,1045]]},
        'corso-prima':{l:LP,piedi:[1150,800],suolo:[[0,860],[400,760],[800,700],[1300,620],[1920,545],[1920,680],[1500,760],[1200,840],[900,905],[500,975],[0,1040]]},
        'corso-dopo':{l:LP,piedi:[1150,800],suolo:[[0,860],[400,760],[800,700],[1300,620],[1920,545],[1920,680],[1500,760],[1200,840],[900,905],[500,975],[0,1040]]},
        'stecca-dopo':{l:150,piedi:[1430,920],suolo:[[571,865],[775,759],[1020,677],[1290,881],[1665,677],[1714,767],[1388,1020],[1159,1126],[963,1184]]},   /* la piazza lastricata sotto e davanti al nuovo edificio */
        stanza:{l:LP,piedi:[1180,1120],suolo:[[200,1247],[150,1120],[520,930],[560,1030],[740,1090],[900,1060],[950,900],[1000,650],[1080,610],[1100,940],[1450,960],[1700,890],[1800,960],[1800,1247]]}};
      const vesti=ps=>{if(ps.l){st.style.setProperty('--px',ps.piedi[0]+'px');st.style.setProperty('--py',ps.piedi[1]+'px');st.style.setProperty('--pl',ps.l+'px');st.style.setProperty('--ps',ps.l/170)}   /* --ps: l'ombra cresce con la figura */   /* misure lette dal CSS: l'animazione d'ingresso cancella gli stili dei singoli pezzi */
        const d=q('.davanti');d.style.clipPath=ps.davanti?`polygon(${ps.davanti})`:'';d.hidden=!ps.davanti};
      let PIEDI=POSE.oper.piedi,SUOLO=POSE.oper.suolo;
      const dentro=([x,y])=>{let o=false;for(let i=0,j=SUOLO.length-1;i<SUOLO.length;j=i++){const [xi,yi]=SUOLO[i],[xj,yj]=SUOLO[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)o=!o}return o};
      /* ostacoli: il corpo del personaggio (124 × 318 sopra i piedi) non può sovrapporsi agli oggetti ancora da raccogliere */
      const ostacolo=([x,y])=>[...el.querySelectorAll('.ogg:not(.preso)')].some(o=>{const l=o.offsetLeft-10,t=o.offsetTop-10,r=l+o.offsetWidth+20,b=t+o.offsetHeight+20;return x+62>l&&x-62<r&&y>t&&y-318<b});
      const libero=p=>dentro(p)&&!ostacolo(p);
      const ns='http://www.w3.org/2000/svg',sv=document.createElementNS(ns,'svg');sv.setAttribute('class','scia');sv.setAttribute('viewBox','0 0 1920 1247');sv.setAttribute('aria-hidden','true');
      const pl=document.createElementNS(ns,'polyline');sv.append(pl);st.insertBefore(sv,omb);
      let pos=[...PIEDI],dir=-1,coda=[],trac=false,raf=0,ult=0,passo=0,arrivo=null,vel=0;
      const lenta=matchMedia('(prefers-reduced-motion: reduce)').matches;
      const vicini=()=>el.querySelectorAll('.ogg:not(.preso)').forEach(o=>o.classList.toggle('vicino',Math.hypot(o.offsetLeft+o.offsetWidth/2-pos[0],o.offsetTop+o.offsetHeight/2-pos[1])<VICINO));   /* chi gioca è vicino: la fonte si tinge di lime */
      const disegna=bob=>{vicini();const dx=pos[0]-PIEDI[0],dy=pos[1]-PIEDI[1];
        const T=(n,v)=>n.style.setProperty('translate',v,'important');T(fig,`${dx}px ${dy-bob}px`);T(omb,`${dx}px ${dy}px`);T(fum,`${dx}px ${dy}px`);[fig,...gambe].forEach(n=>{T(n,`${dx}px ${dy-bob}px`);n.style.setProperty('scale',dir<0?'1 1':'-1 1','important')});   /* translate/scale a parte: l'animazione d'ingresso (GSAP) usa transform */
        pl.setAttribute('points',[pos,...coda].map(p=>p.join(',')).join(' '))};
      const scena=e=>{const r=st.getBoundingClientRect();return [(e.clientX-r.left)/r.width*1920,(e.clientY-r.top)/r.height*1247]};
      const vai=t=>{const dt=Math.max(0,Math.min(.05,(t-ult)/1000));ult=t;if(!el.classList.contains('on')){coda=[];arrivo=null}
        /* passo naturale: parte piano, prende velocità, rallenta prima di fermarsi */
        const resta=coda.reduce((a,p,i)=>a+Math.hypot(p[0]-(i?coda[i-1][0]:pos[0]),p[1]-(i?coda[i-1][1]:pos[1])),0);vel=Math.min(1,vel+dt*4);
        let v=(arrivo?490:430)*dt*Math.max(.25,Math.min(vel,trac?1:resta/120));
        while(v>0&&coda.length){const [x,y]=coda[0],dx=x-pos[0],dy=y-pos[1],d=Math.hypot(dx,dy);
          if(d>3&&Math.abs(dx)/d>.25)dir=dx>0?1:-1;   /* sui tratti quasi verticali non si gira avanti e indietro */
          if(d<=v){pos=[x,y];coda.shift();v-=d}else{pos=[pos[0]+dx/d*v,pos[1]+dy/d*v];v=0}}
        const muove=coda.length>0;if(muove)passo+=dt*10*Math.max(.5,vel);else vel=0;
        disegna(muove&&!lenta?Math.abs(Math.sin(passo))*7:0);st.classList.toggle('cammina',muove);
        raf=muove||trac?requestAnimationFrame(vai):0;
        if(arrivo&&!coda.length){const a=arrivo;arrivo=null;dir=a.x>pos[0]?1:-1;st.classList.remove('cammina');disegna(0);a.f()}};
      const parti=()=>{if(!raf){ult=performance.now();raf=requestAnimationFrame(vai)}};
      /* clic su una fonte: il personaggio la raggiunge a piedi, poi la raccoglie */
      versoOgg=(o,poi)=>{if(!el.classList.contains('ill')){poi();return}const p=[o.offsetLeft+o.offsetWidth/2,o.offsetTop+o.offsetHeight/2],N=PASSI_SU((x,y)=>libero([x,y])),q2=N.accanto(pos,p),d=x=>Math.hypot(x[0]-p[0],x[1]-p[1]);
        const s=q2&&d(pos)>d(q2)+45?N.fermati(pos,N.strada(pos,q2),35):null;trac=false;if(!s){coda=[];arrivo=null;dir=p[0]>pos[0]?1:-1;disegna(0);poi();return}coda=s;arrivo={x:p[0],f:poi};parti()};
      const aggiungi=p=>{const l=coda.length?coda[coda.length-1]:pos,d=Math.hypot(p[0]-l[0],p[1]-l[1]);if(d<6)return libero(p);
        let ok=null;for(let k=1,n=Math.ceil(d/8);k<=n;k++){const q2=[l[0]+(p[0]-l[0])*k/n,l[1]+(p[1]-l[1])*k/n];if(!libero(q2))break;ok=q2}   /* si ferma prima dell'ostacolo */
        if(ok){coda.push(ok);parti()}return !!ok&&ok[0]===p[0]&&ok[1]===p[1]};
      st.addEventListener('pointerdown',e=>{if(!el.classList.contains('ill')||e.button!==0||e.target.closest('.ogg'))return;const p=scena(e);if(!dentro(p))return;
        e.preventDefault();coda=[];arrivo=null;trac=true;try{st.setPointerCapture(e.pointerId)}catch(_){}aggiungi(p)});
      st.addEventListener('pointermove',e=>{const p=scena(e);if(trac){if(!aggiungi(p))trac=false}else st.classList.toggle('suolo',dentro(p)&&!e.target.closest('.ogg'))});   // fuori dal terreno il percorso si interrompe
      const fine=()=>{trac=false};st.addEventListener('pointerup',fine);st.addEventListener('pointercancel',fine);
      el.addEventListener('keydown',e=>{const M={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];if(!M||!el.classList.contains('on')||!el.classList.contains('ill'))return;e.preventDefault();
        const p=[pos[0]+M[0]*60,pos[1]+M[1]*60];coda=[];arrivo=null;aggiungi(p)});
      const ap=window.openScenario;window.openScenario=id=>{ap(id);const ps=POSE[el.dataset.scena]||(el.classList.contains('nofig')?{piedi:[0,0],suolo:[]}:POSE.oper);vesti(ps);PIEDI=ps.piedi;SUOLO=ps.suolo;pos=[...PIEDI];dir=-1;coda=[];arrivo=null;trac=false;if(fig.src)gambe.forEach(g=>g.src=fig.src);disegna(0);st.classList.remove('cammina')}}
  }
  // ===== SCHEDA EDIFICIO: cliccando un edificio colorato si apre la stessa scheda della mappa di index.html
  {
    const PROPRIETA={lombardia:'Regione Lombardia (pubblico)',stazione:'Gruppo FS Italiane (pubblico)',stecca:'Comune di Milano (pubblico)',stecca3:'Comune di Milano, spazi dati in uso ad associazioni',
      parco:'Comune di Milano, gestione affidata a privati',piazza:'Privata, ad uso pubblico',bosco:'Appartamenti di privati',isola:'Privati e case popolari'};
    const esc=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    const el=document.createElement('aside');el.className='g-info';el.setAttribute('aria-live','polite');document.body.append(el);
    let open=null,lastY=0;
    /* con la scheda aperta lo schermo si scurisce e la timeline si ferma; un clic sul velo la chiude */
    const velo=document.createElement('div');velo.className='g-info-velo';document.body.append(velo);velo.onclick=()=>chiudi();
    let eraPlay=false;const sp=setPlay;setPlay=function(p,...r){if(p&&open)return;return sp(p,...r)};
    const chiudi=()=>{const era=open;el.classList.remove('on');velo.classList.remove('on');open=null;selected=null;renderHighlights();
      if(era&&eraPlay&&!pending&&!ended&&!document.querySelector('.g-mis.on,.g-scen.on,.inv.on'))setPlay(true);eraPlay=false};
    const mostra=id=>{const inf=INFO[id];if(!inf)return;if(!open){eraPlay=playing;setPlay(false)}open=id;velo.classList.add('on');const y=Math.min(2026,tNow),A=inf.area&&PRICES[inf.area];lastY=Math.floor(tNow+1e-6);
      const p=A?Math.round(lerpSeries(A.v,y)/50)*50:0,v=A?Math.round((lerpSeries(A.v,y)/lerpSeries(A.v,2004)-1)*100):0;
      const rows=Object.entries(Object.assign(PROPRIETA[id]?{Proprietà:PROPRIETA[id]}:{},inf.data||{})).map(([k,x])=>`<dt>${esc(k)}</dt><dd>${esc(x)}</dd>`).join('');
      el.innerHTML=`<button class="x" type="button" aria-label="Chiudi"><img src="immagini/gioco/interfaccia/cmd-x-grigio.svg" alt=""></button><h3>${esc(inf.name)}</h3>
        ${p?`<div class="price"><b>${String(p).replace(/\B(?=(\d{3})+(?!\d))/g,'.')} €<span> al m²</span></b><small>${esc(A.name)} · ${lastY}</small><em>${v>0?'+':''}${v}% rispetto al 2004</em></div>`:''}
        ${rows?`<dl>${rows}</dl>`:''}${inf.desc?`<p>${esc(inf.desc)}</p>`:''}`;
      el.querySelector('.x').onclick=chiudi;el.classList.add('on')};
    /* EDIFICI DEI PERSONAGGI: la mappa è tutta nera; quando un personaggio appare il suo luogo diventa blu (attributo aEd, come il menu di mappa.html) */
    {const PERS={oper:['stecca','stecca3'],fam:['piazza','unicredit','unicreditbc','zgaribaldi'],comm:['bosco'],sing:['cc'],asso:['condominio']};let chiave=null;const accesi=new Set();
      const attr=(g,n)=>{let a=g.attributes[n];if(!a||a.count!==g.attributes.position.count){a=new THREE.BufferAttribute(new Float32Array(g.attributes.position.count),1);g.setAttribute(n,a)}return a};
      /* di zgaribaldi è di Luca solo il basamento curvo: gli altri edifici della zona (box, esagono, ovale) restano neri come tutti, prima si coloravano solo nei contorni */
      const piccolo=bi=>ED_PICCOLO(bi);
      const accendi=(g,v0,v1)=>{const a=attr(g,'aEd');attr(g,'aSel');a.array.fill(1,v0,v1);a.needsUpdate=true;accesi.add(a)};
      const colora=()=>{if(!R3||!R3.staticMeshes)return;const chi=started?CHARS.filter(c=>CS[c.id]&&CS[c.id].v!==null).map(c=>c.id):[],k=chi.join()+'|'+(R3.dyn||[]).length;if(k===chiave)return;chiave=k;
        accesi.forEach(a=>{a.array.fill(0);a.needsUpdate=true});accesi.clear();ED_ON.clear();chi.forEach(c=>(PERS[c]||[]).forEach(x=>ED_ON.add(x)));
        if(ED_ON.size){R3.staticMeshes.forEach(m=>{const {ranges,off}=m.userData;ranges.forEach(G=>{if(!ED_ON.has(OBJ[G.bi].id)||piccolo(G.bi))return;for(let k=0;k<G.a.length;k++)if(G.z[k]>G.a[k])accendi(m.geometry,(off[k]+G.a[k])*3,(off[k]+G.z[k])*3)})});
          R3.scene.traverse(o=>{if(!o.isMesh||o.isInstancedMesh||!o.geometry||!o.geometry.attributes.position)return;let u=o,id=null;
            let bi=null;while(u&&!id){id=u.userData.ed||(u.userData.bi!=null&&u.userData.bi>=0&&OBJ[u.userData.bi]?OBJ[u.userData.bi].id:null)||(u.userData.id==='piazza'?'piazza':null);if(id&&u.userData.bi!=null)bi=u.userData.bi;u=u.parent}
            if(id&&ED_ON.has(id)&&!piccolo(bi))accendi(o.geometry,0,o.geometry.attributes.position.count)})}
        edColori();requestRender()};
      setInterval(colora,250)}
    {const lit=[],selAttr=g=>{let a=g.attributes.aSel;if(!a||a.count!==g.attributes.position.count){a=new THREE.BufferAttribute(new Float32Array(g.attributes.position.count),1);g.setAttribute('aSel',a)}return a};
      const on=(g,v0,v1)=>{const a=selAttr(g);a.array.fill(1,v0,v1);a.needsUpdate=true;if(!lit.includes(a))lit.push(a)};
      let prato=null;   /* la Biblioteca degli Alberi è un parco: si colora il prato, non i padiglioni dentro */
      drawSel=()=>{if(!R3)return;lit.forEach(a=>{a.array.fill(0);a.needsUpdate=true});lit.length=0;if(prato){prato.visible=false}
        if(selected==='parco'&&typeof BAM!=='undefined'&&BAM){if(!prato){prato=flatMesh([BAM.poly],new THREE.MeshBasicMaterial({color:HT_SELCOL.value,transparent:true,opacity:.48,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2}),.6);prato.renderOrder=2;R3.scene.add(prato)}prato.visible=true;requestRender();return}
        if(selected){const ids=new Set(selected==='stecca'||selected==='stecca3'?['stecca','stecca3']:[selected]);
          R3.staticMeshes.forEach(m=>{const {ranges,off}=m.userData;ranges.forEach(Rg=>{if(!ids.has(OBJ[Rg.bi].id))return;for(let k=0;k<Rg.a.length;k++)if(Rg.z[k]>Rg.a[k])on(m.geometry,(off[k]+Rg.a[k])*3,(off[k]+Rg.z[k])*3)})});
          (R3.dyn||[]).forEach(o=>{if(ids.has(o.id)&&o.mesh)on(o.mesh.geometry,0,o.mesh.geometry.attributes.position.count)});
          if(ids.has('piazza'))R3.pick.forEach(o=>{if(o.userData.id==='piazza')on(o.geometry,0,o.geometry.attributes.position.count)})}
        requestRender()};
      renderHighlights=()=>drawSel()}
    selectB=function(id){if(open===id){chiudi();return}selected=id;renderHighlights();mostra(id)};
    setInterval(()=>{if(open&&Math.floor(tNow+1e-6)!==lastY)mostra(open)},400);   // il prezzo segue l'anno della timeline
    addEventListener('keydown',e=>{if(e.key==='Escape'&&open&&!document.querySelector('.inv.on,.g-scen.on,.g-mis.on'))chiudi()});
  }
  // ===== FINE DEL GIOCO (Figma 232:8121 "da implementare / modificare"): ottobre 2026, sei momenti uno dopo l'altro (classe p1 … p6 su .g-fine)
  //   p1 schede alzate e rosse, velo, GIOCO COMPLETATO · p2 epilogo (freccia) · p3 mappa blu, conta delle fonti · p4 stelle e medaglia ·
  //   p5 percentuale, CONDIVIDI e freccia · p6 menu: torna alla home / esplora l'inventario / ricomincia
  {
    showPanel=()=>{};const bp=document.getElementById('bpanel');if(bp)bp.hidden=true;
    /* TESTO DI EPILOGO: nel Figma c'è il segnaposto "Testo di epilogo"; si cambia qui */
    const EPILOGO=NB('<b>Tutti i personaggi sembrano essere entrati in uno stato di crisi!</b> Nonostante il tuo prezioso aiuto, puoi notare che il loro benessere è compromesso.<br>Ora ognuno si trova davanti alla stessa domanda: restare o andarsene? C’è chi è già costretto a cercare un posto altrove e chi ancora spera di poter rimanere. Mentre il quartiere cambia volto, per molti abitare a Porta Nuova è diventato un privilegio, non più una possibilità.');
    const D='immagini/gioco/finale/',TAG='<span class="fi-tag">Sconfitta</span>',AV=t=>`<button class="fi-av" type="button" aria-label="${t}"><img src="${D}avanti.svg" alt=""></button>`,el=document.createElement('div');
    el.className='g-fine';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','Gioco completato');
    const SCO='<span class="fi-tag">Sconfitta</span>';
    /* MEDAGLIA finale: «Esploratore» in alto, il livello in basso, secondo la percentuale di fonti raccolte.
       Disegnata in SVG nello stile della vecchia medaglia (immagini/gioco/finale/attivista.png): cerchio nero con ombra, forme lime, scritte curve.
       Soglie: da 0 esordiente, dal 50% determinato, dall'85% instancabile */
    const LIVELLI=[[0,'Esordiente'],[50,'Determinato'],[85,'Instancabile']];
    const livello=pct=>LIVELLI.filter(([d])=>pct>=d).pop()[1];
    const MED=liv=>{const cx=370,cy=364,T=(id,t,fs)=>`<text font-family="IBM Plex Mono, ui-monospace, monospace" font-weight="700" font-size="${fs}" letter-spacing="1" fill="#000"><textPath href="#${id}" startOffset="50%" text-anchor="middle">${t}</textPath></text>`;
      return `<svg class="att" viewBox="0 0 740 740" role="img" aria-label="Medaglia: esploratore ${liv.toLowerCase()}"><defs>
        <clipPath id="medC"><circle cx="${cx}" cy="${cy}" r="344"/></clipPath>
        <path id="medA" d="M ${cx-232} ${cy} A 232 232 0 0 1 ${cx+232} ${cy}"/><path id="medB" d="M ${cx-292} ${cy} A 292 292 0 0 0 ${cx+292} ${cy}"/></defs>
        <circle cx="${cx-8}" cy="${cy+10}" r="352" fill="#000"/><circle cx="${cx}" cy="${cy}" r="350" fill="#fff"/>
        <g clip-path="url(#medC)" fill="#DDFA0E">
          <g transform="rotate(-25 ${cx} ${cy})"><rect x="${cx+120}" y="${cy-45}" width="330" height="90"/></g>
          <g transform="rotate(-62 ${cx} ${cy})"><rect x="${cx+120}" y="${cy-40}" width="330" height="80"/></g>
          <g transform="rotate(200 ${cx} ${cy})"><rect x="${cx+120}" y="${cy-45}" width="330" height="90"/></g>
          <circle cx="${cx+20}" cy="${cy-20}" r="190"/><circle cx="${cx+20}" cy="${cy-20}" r="118" fill="#fff"/>
          <g transform="rotate(130 ${cx+20} ${cy-20})"><rect x="${cx+190}" y="${cy-82}" width="260" height="124"/></g></g>
        <circle cx="${cx}" cy="${cy}" r="343" fill="none" stroke="#000" stroke-width="14"/>
        ${T('medA','ESPLORATORE',90)}${T('medB',liv.toUpperCase(),liv.length>11?84:90)}</svg>`};   /* Figma MAPPA GIOCO - fine: prima la sconfitta di tutti, poi il punteggio del giocatore */
    el.innerHTML=`<div class="fi-blu" aria-hidden="true"></div><div class="fi fi-solo">${SCO}</div>
      <div class="fi fi-epi">${SCO}<div class="fi-bx"><p>${EPILOGO}</p>${AV('Avanti')}</div></div>
      <div class="fi fi-box"><div class="fi-bx">${TAG}
        <div class="cn calc"><img class="stc" src="${D}stelle-calcolo.svg" alt=""><ul class="c4"></ul><p class="cal">Calcolando i tuoi progressi...</p>
          <div class="pb"><span class="pb-sh"></span><span class="pb-in"><span class="pb-tr"><i></i></span><b>0%</b></span></div></div>
        <div class="cn prem"><img class="st3" src="${D}stelle-tre.svg" alt="Tre stelle"><p class="cg"><b>Congratulazioni!</b><br>Ti sei dimostrato un</p>${MED('Instancabile')}
          <div class="ris"><p class="r1"></p><p class="r2"></p></div></div>
        <button class="fi-con" type="button">Condividi</button>${AV('Avanti')}</div></div>
      <div class="fi fi-menu"><button type="button" data-v="home">Torna alla home</button><button type="button" data-v="inv">Esplora l’inventario</button><button type="button" data-v="rico">Ricomincia</button></div>`;
    document.body.append(el);
    const q=s=>el.querySelector(s),misura=()=>el.style.setProperty('--mk',Math.min(innerWidth/1920,innerHeight/1000));misura();addEventListener('resize',misura);
    let tm=[],p=0,F=null;const dopo=(ms,f)=>tm.push(setTimeout(f,ms)),ridotto=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
    const PRIMO={2:'.fi-epi .fi-av',5:'.fi-box .fi-av',6:'.fi-menu button'};
    let dalP=0;const passo=n=>{p=n;dalP=performance.now();for(let i=1;i<7;i++)el.classList.toggle('p'+i,i===n);el.classList.toggle('blu',n>2);const b=PRIMO[n];if(b)setTimeout(()=>p===n&&q(b).focus({preventScroll:true}),700)};
    const chiudi=()=>{tm.forEach(clearTimeout);tm=[];passo(0);el.classList.remove('on');document.body.classList.remove('g-in-fine','g-fine-carte','g-terminato')};
    const calcola=()=>{passo(3);q('.att').outerHTML=MED(livello(F.pct));document.body.classList.remove('g-fine-carte');document.body.classList.add('g-terminato');const P=F.per;
      q('.c4').innerHTML=[['video','Video'],['test','Testimonianze'],['img','Immagini'],['doc','Documenti']].map(([k,l],i)=>`<li style="--o:${[.35,.5,.7,1][i]};animation-delay:${.35+i*.25}s"><b data-n="${P[k]}">0</b> ${l}</li>`).join('');
      q('.ris .r1').innerHTML=`Hai raccolto ben<br>${/^(1|8|11|8\d)$/.test(F.pct)?'l’':'il '}<b>${F.pct}%</b> delle fonti!`;
      /* nel Figma: "Sei nel 10% dei nostri migliori giocatori". Il gioco non ha dati sugli altri giocatori: si dice il numero vero delle fonti */
      q('.ris .r2').innerHTML=F.si<F.tot?`Sono <b>${F.si}</b> su ${F.tot}: le altre sono rimaste nascoste nel quartiere.`:`Sono <b>tutte e ${F.tot}</b>: non te n’è sfuggita nessuna.`;
      q('.pb-tr i').style.width='0%';q('.pb b').textContent='0%';q('.pb b').style.left='0%';
      const t0=performance.now()+(ridotto()?0:900),D1=ridotto()?10:2800;const giro=()=>{const k=Math.max(0,Math.min(1,(performance.now()-t0)/D1)),e=1-Math.pow(1-k,3);
        el.querySelectorAll('.c4 b').forEach(b=>b.textContent=Math.round(+b.dataset.n*e));
        const x=F.pct*e;q('.pb-tr i').style.width=x+'%';q('.pb b').style.left=x+'%';q('.pb b').textContent=Math.round(x)+'%';
        if(k<1&&p===3)requestAnimationFrame(giro);else if(k>=1&&p===3&&window.SUONO)SUONO('barra')};requestAnimationFrame(giro);   /* barra arrivata: suono (suoni/prova.html) */
      dopo(ridotto()?900:5000,()=>passo(4));dopo(ridotto()?1800:8200,()=>passo(5))};
    const apri=()=>{if(!ended||pending||el.classList.contains('on')||document.body.classList.contains('g-fine-carte')||document.querySelector('.g-mis.on,.g-scen.on,.inv.on,.g-dev.on'))return;
      const x=document.querySelector('.g-info.on .x');if(x)x.click();if(window.PINMENU)PINMENU.chiudi();
      F=FONTI();F.per=F.per||{video:0,test:0,img:0,doc:0};
      /* le schede dei personaggi salgono (rosse), poi il velo con GIOCO COMPLETATO, poi l'epilogo */
      document.body.classList.add('g-fine-carte');renderTray();drawPins();
      dopo(ridotto()?300:2400,()=>{el.classList.add('on');document.body.classList.add('g-in-fine');passo(1)});
      dopo(ridotto()?900:5000,()=>passo(2))};
    /* si apre una volta sola quando si arriva in fondo; se ci si arriva trascinando la timeline aspetta che venga lasciata */
    let att=null;const tenta=()=>{clearInterval(att);att=setInterval(()=>{if(!ended){clearInterval(att);return}if(scrubbing||document.querySelector('.g-mis.on,.g-scen.on,.inv.on,.g-dev.on'))return;clearInterval(att);apri()},250)};
    const se=showEnding,he=hideEnding;showEnding=function(){const prima=ended;se();if(!prima&&ended)tenta()};hideEnding=function(){he();clearInterval(att);chiudi()};
    q('.fi-epi .fi-av').onclick=()=>{if(p===2)calcola()};
    q('.fi-box .fi-av').onclick=()=>{if(p===5)passo(6)};
    el.addEventListener('click',e=>{if(e.target.closest('button')||performance.now()-dalP<600)return;if(p===2)calcola();else if(p===5)passo(6)});   /* avanti cliccando ovunque */
    /* CONDIVIDI: il pannello di condivisione del dispositivo, altrimenti il testo finisce negli appunti */
    const con=q('.fi-con');con.onclick=async()=>{const text=`Ho finito “Abitare il vuoto” raccogliendo il ${F.pct}% delle fonti sulla trasformazione di Porta Nuova.`,url=/^http/.test(location.protocol)?new URL('index.html',location.href).href:'';
      const dì=t=>{con.textContent=t;clearTimeout(con._t);con._t=setTimeout(()=>con.textContent='Condividi',2200)};
      if(navigator.share){try{await navigator.share(Object.assign({title:'Abitare il vuoto',text},url?{url}:{}));return}catch(e){if(e&&e.name==='AbortError')return}}
      try{await navigator.clipboard.writeText(text+(url?' '+url:''));dì('Testo copiato')}catch(_){dì('Non riuscito')}};
    q('.fi-menu').addEventListener('click',e=>{const b=e.target.closest('button');if(!b||p!==6)return;
      if(b.dataset.v==='home')location.href='index.html';else if(b.dataset.v==='inv')openInventario();else location.href=location.pathname+'?subito'});
    document.addEventListener('keydown',e=>{if(!el.classList.contains('on')||document.querySelector('.inv.on,.g-scen.on'))return;
      if(e.key==='Escape'){e.stopPropagation();e.preventDefault();return}if(e.key!=='Tab'&&!/^Arrow/.test(e.key))return;e.preventDefault();
      const L=[...el.querySelectorAll({2:'.fi-epi button',5:'.fi-box button',6:'.fi-menu button'}[p]||'none')];if(!L.length)return;const i=L.indexOf(document.activeElement);L[(i+(e.shiftKey||/Up|Left/.test(e.key)?L.length-1:1))%L.length].focus()},true);
  }
  // ===== TIMELINE: trascinando o con le frecce si torna indietro e poi di nuovo avanti, ma mai oltre il punto più lontano già raggiunto (TMAX).
  //   Oltre quel punto il tempo va avanti solo da sé, con il play (niente spoiler sul futuro).
  {
    window.TMAX=T0;const alza=()=>{if(tNow>TMAX)TMAX=tNow};setInterval(alza,100);
    const tx=tFromX;tFromX=function(cx){alza();return Math.min(tx(cx),TMAX)};
    const tk=document.getElementById('track');
    if(tk)tk.addEventListener('keydown',e=>{if(!/^(ArrowRight|ArrowUp|PageUp|End)$/.test(e.key))return;e.preventDefault();e.stopImmediatePropagation();alza();
      if(pending){flashLock();return}const d=e.key==='PageUp'?1:e.key==='End'?1e3:1/12,nt=Math.min(TMAX,Math.round((tNow+d-T0)*12)/12+T0);if(nt>tNow+1e-6)setTime(nt)},true);
  }
  // ===== DIALOGHI: si va avanti cliccando ovunque, non solo sulla freccia. Finché la conversazione non è finita i clic non arrivano alla scena.
  const dialogoOvunque=(el,occupato)=>{const dlg=el.querySelector('.dlg'),av=dlg.querySelector('.av');let da=0;
    new MutationObserver(()=>{if(dlg.classList.contains('on')){if(!da)da=performance.now()}else da=0}).observe(dlg,{attributes:true,attributeFilter:['class']});
    el.addEventListener('click',e=>{if(!occupato()||e.target.closest('.dlg .av'))return;e.stopPropagation();e.preventDefault();
      if(da&&performance.now()-da>300)av.click()},true)};   /* 300 ms: un doppio clic non salta la battuta appena comparsa */
  // ===== AVANTI OVUNQUE: quando c'è una sola cosa da fare (chiudere un primo piano o la foto strofinata, MISSIONE COMPLETATA, video finale)
  //   basta un clic in qualsiasi punto, oppure Invio. Il clic vale solo se è iniziato quando la schermata era già lì da un attimo.
  const avantiOvunque=el=>{let su=null,da=0,ok=null;const q=s=>el.querySelector(s);
    const tasto=()=>{if(!el.classList.contains('on')||q('.rim.on')||document.querySelector('.inv.on,.g-dev.on'))return null;
      if(q('.mvid.on'))return q('.mvid .av');if(q('.sc.on .fmw.on'))return q('.sc.on .fm3-av');
      return q('.sc.on:is(.vol,.tel,.fcs,.rivela.vista,.foglie.pulito) .xg')};
    const guarda=()=>{const b=tasto();if(b!==su){su=b;da=performance.now()}};new MutationObserver(guarda).observe(el,{attributes:true,attributeFilter:['class'],subtree:true});
    const pronto=()=>{guarda();return su&&performance.now()-da>500?su:null};
    el.addEventListener('pointerdown',e=>{ok=e.button===0?pronto():null},true);
    el.addEventListener('click',e=>{const b=ok;ok=null;if(!b||b!==tasto()||e.target.closest('button,.fc-inv,.av-no'))return;b.click()});
    addEventListener('keydown',e=>{if(e.key!=='Enter'||!el.classList.contains('on')||document.querySelector('.inv.on,.g-dev.on'))return;
      if(e.repeat){e.preventDefault();e.stopImmediatePropagation();return}   /* Invio tenuto premuto: un passo solo */
      if(!tasto()||(e.target.closest&&e.target.closest('.av-no')))return;e.preventDefault();e.stopImmediatePropagation();const b=pronto();if(b)b.click()},true)};
  // ===== CAMMINATA NELLE MISSIONI: clic sul terreno e il personaggio ci va girando attorno agli ostacoli; tenendo premuto segue il cursore; frecce da tastiera.
  //   cammina(el,{scena:{area:[...punti del terreno],ost:[[x,y,rx,ry]],davanti:[[z,[...ritaglio]]]}},occupato): le figure che si muovono sono i gruppi .gioc (ombra .om/.om3 + figura .fg)
  const FIGURE={   /* px, py = punto d'appoggio dei piedi (frazione dell'immagine); verso = dove guarda; h = altezza nella scena; gs/gd = ritaglio delle due gambe */
    'paolo-in-piedi.png':{px:.57,py:.92,w:123.8,h:318.2,gs:'0 69%,50% 69%,50% 100%,0 100%',gd:'50% 69%,100% 69%,100% 100%,50% 100%',giu:'figura-b.png'},
    'figura-b.png':{px:.54,py:.92,w:150.7,h:332,gs:'0 69%,51% 69%,51% 100%,0 100%',gd:'51% 69%,100% 69%,100% 100%,51% 100%',su:'paolo-in-piedi.png'},
    'nicola.png':{px:.505,py:.92,w:215,h:343,gs:'0 69%,47.5% 69%,47.5% 100%,0 100%',gd:'47.5% 69%,100% 69%,100% 100%,47.5% 100%',giu:'nicola-fronte.png'},
    'nicola-fronte.png':{px:.43,py:.93,w:213,h:339,sx:1,gs:'0 69%,47% 69%,45% 94%,0 94%',gd:'47% 69%,100% 69%,100% 100%,0 100%,0 94%,45% 94%',su:'nicola.png'}};
  {const S='immagini/gioco/scena-personaggio/',M1='immagini/gioco/missione-paolo/',M3='immagini/gioco/missione-nicola/';for(const [k,d] of [['paolo-in-piedi.png',S],['figura-b.png',M1],['nicola.png',M3],['nicola-fronte.png',M3]])FIGURE[k].src=d+k}
  const cammina=(el,SCENE,occupato)=>{
    const W=1920,H=1247,VEL=430,lenta=matchMedia('(prefers-reduced-motion: reduce)').matches,ns='http://www.w3.org/2000/svg',CAM={};
    for(const nome in SCENE){const sc=el.querySelector('.sc.'+nome),st=sc.querySelector('.w')||sc.querySelector('.st'),{area,ost=[],davanti=[]}=SCENE[nome];
      const dentro=(x,y)=>{let o=false;for(let i=0,j=area.length-1;i<area.length;j=i++){const [xi,yi]=area[i],[xj,yj]=area[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)o=!o}return o};
      const libero=(x,y)=>x>30&&x<W-30&&y<H-12&&dentro(x,y)&&!ost.some(([a,b,rx,ry])=>((x-a)/rx)**2+((y-b)/ry)**2<1);
      const {griglia,cella,vicina,vista,strada,accanto,fermati}=PASSI_SU(libero);
      const sv=document.createElementNS(ns,'svg'),pl=document.createElementNS(ns,'polyline');sv.setAttribute('class','scia');sv.setAttribute('viewBox',`0 0 ${W} ${H}`);sv.setAttribute('aria-hidden','true');sv.append(pl);
      /* ogni gruppo ricorda come l'ha messo il Figma: si riparte sempre da lì */
      const gruppi=[...st.querySelectorAll('.gioc')].map(n=>{const fig=n.querySelector('.fg'),k=fig.getAttribute('src').split('/').pop(),F=FIGURE[k],mir=fig.classList.contains('mir'),L=parseFloat(fig.style.left),T=parseFloat(fig.style.top),w=parseFloat(fig.style.width),h=parseFloat(fig.style.height);
        const gambe=['gs','gd'].map(c=>{const g=document.createElement('img');g.alt='';g.draggable=false;g.className='gamba '+c;n.insertBefore(g,fig);return g});
        return {n,fig,gambe,k0:k,mir0:mir,css0:fig.style.cssText,w0:w,h0:h,s:parseFloat(fig.dataset.s)||1,base:[L+(mir?1-F.px:F.px)*w,T+F.py*h]}});
      st.insertBefore(sv,gruppi[0].n);
      [...st.children].forEach(n=>{if(n.matches('.fg,.per3:not(.gioc)')){const f=n.matches('.fg')?n:n.querySelector('.fg');n.style.zIndex=Math.round(parseFloat(f.style.top)+parseFloat(f.style.height)*.92)}});   /* chi sta più in basso sta davanti */
      /* oggetti dello sfondo che stanno davanti a chi ci passa dietro: lo stesso sfondo, ritagliato e messo sopra */
      davanti.forEach(([z,P])=>{const o=st.querySelector('.bgc'),c=o.cloneNode(true),l=parseFloat(o.style.left),t=parseFloat(o.style.top);c.style.zIndex=z;c.style.pointerEvents='none';c.style.clipPath=`polygon(${P.map(([x,y])=>`${x-l}px ${y-t}px`).join(',')})`;st.append(c)});
      let g=gruppi[0],pos=[...g.base],fk=g.k0,mir=g.mir0,coda=[],trac=false,mira=null,raf=0,ult=0,passo=0,arrivo=null,guarda=null,vel=0;const tasti=new Set();
      const vesti=()=>{const F=FIGURE[fk],orig=fk===g.k0,w=orig?g.w0:F.w*g.s,h=orig?g.h0:F.h*g.s,l=g.base[0]-(mir?1-F.px:F.px)*w,t=g.base[1]-F.py*h;
        [g.fig,...g.gambe].forEach(i=>{if(i.getAttribute('src')!==F.src)i.src=F.src;i.classList.toggle('mir',mir);i.style.left=l+'px';i.style.top=t+'px';i.style.width=w+'px';i.style.height=h+'px'});
        g.gambe[0].style.clipPath=`polygon(${F.gs})`;g.gambe[1].style.clipPath=`polygon(${F.gd})`};
      const disegna=bob=>{g.n.style.translate=`${pos[0]-g.base[0]}px ${pos[1]-g.base[1]}px`;g.n.style.zIndex=Math.round(pos[1]);g.fig.style.translate=bob?`0 ${-bob}px`:'';
        pl.setAttribute('points',coda.length?[pos,...coda].map(p=>p.join(',')).join(' '):'')};
      /* verso: di spalle quando sale, di fronte quando scende; destra/sinistra specchiando la figura */
      const gira=(dx,dy)=>{const F0=FIGURE[fk];let k=fk;if(dy<-.38&&F0.su)k=F0.su;else if(dy>.38&&F0.giu)k=F0.giu;   /* soglie larghe: sulle diagonali non cambia verso a ogni passo */
        let m=mir;const sx=FIGURE[k].sx?1:0;if(Math.abs(dx)>.22)m=sx?dx>0:dx<0;else if(k!==fk)m=(!!F0.sx!==!!sx)?!mir:mir;if(k!==fk||m!==mir){fk=k;mir=m;vesti()}};
      const attiva=()=>el.classList.contains('on')&&sc.classList.contains('on')&&!sc.classList.contains('finita')&&!sc.classList.contains('velata')&&!sc.dataset.fermo&&!occupato()&&!document.querySelector('.inv.on,.g-dev.on');
      const giro=t=>{const dt=Math.max(0,Math.min(.05,(t-ult)/1000));ult=t;
        /* passo naturale: parte piano, prende velocità e rallenta negli ultimi passi prima di fermarsi */
        const resta=coda.length?coda.reduce((a,p,i)=>a+Math.hypot(p[0]-(i?coda[i-1][0]:pos[0]),p[1]-(i?coda[i-1][1]:pos[1])),0):1e9;vel=Math.min(1,vel+dt*4);
        let v=(arrivo?VEL*1.15:VEL)*dt*Math.max(.25,Math.min(vel,trac?1:resta/120)),mosso=false;
        if(!attiva()){coda=[];trac=false;mira=null;arrivo=null;tasti.clear()}
        if(mira){const s=strada(pos,mira);if(s)coda=s;mira=null}
        if(tasti.size){coda=[];let dx=(tasti.has('ArrowRight')?1:0)-(tasti.has('ArrowLeft')?1:0),dy=(tasti.has('ArrowDown')?1:0)-(tasti.has('ArrowUp')?1:0);const d=Math.hypot(dx,dy);
          if(d){dx/=d;dy/=d;gira(dx,dy);const da=libero(...pos)?null:vicina(pos[0],pos[1],1e9);if(da!=null&&da>=0)pos=cella(da);
            for(const [a,b] of [[dx,dy],[dx,dy*.55],[dx*.55,dy],[dx,0],[0,dy],[dx,-.5*Math.abs(dx)],[dx,.5*Math.abs(dx)],[.5*Math.abs(dy),dy],[-.5*Math.abs(dy),dy]]){if((a||b)&&libero(pos[0]+a*v,pos[1]+b*v)){pos=[pos[0]+a*v,pos[1]+b*v];mosso=true;break}}}}   /* contro un bordo scivola lungo il bordo */
        else while(v>0&&coda.length){const [x,y]=coda[0],dx=x-pos[0],dy=y-pos[1],d=Math.hypot(dx,dy);if(d>3)gira(dx/d,dy/d);mosso=true;if(d<=v){pos=[x,y];coda.shift();v-=d}else{pos=[pos[0]+dx/d*v,pos[1]+dy/d*v];v=0}}
        if(mosso){passo+=dt*10*Math.max(.5,vel);CAM[nome].mosso=true}else vel=0
        disegna(mosso&&!lenta?Math.abs(Math.sin(passo))*7:0);g.n.classList.toggle('cammina',mosso);
        raf=mosso||trac||tasti.size||coda.length?requestAnimationFrame(giro):0;
        if(arrivo&&!coda.length&&!mira){const f=arrivo;arrivo=null;g.n.classList.remove('cammina');disegna(0);gira(Math.sign(guarda[0]-pos[0])||1,0);f()}};
      const parti=()=>{if(!raf){ult=performance.now();raf=requestAnimationFrame(giro)}};
      const punto=e=>{const r=st.getBoundingClientRect();return [(e.clientX-r.left)/r.width*W,(e.clientY-r.top)/r.height*H]};
      const meta=p=>{if(libero(...p))return p;const i=vicina(p[0],p[1],140);return i<0?null:cella(i)};   /* appena fuori dal terreno: va nel punto libero più vicino */
      /* INTERAZIONI: prima ci si avvicina a piedi, poi succede (poi). b = il tasto o la fonte, oppure un punto della scena */
      /* chi = dove poggia i piedi il personaggio con cui parlare: ci si mette al suo fianco (non addosso), alla stessa altezza, e lo si guarda */
      const fianco=chi=>{let m=null,lm=1e9;for(const [ox,oy] of [[-210,15],[210,15],[-180,70],[180,70],[-240,-35],[240,-35],[-150,120],[150,120]]){const c=[chi[0]+ox,chi[1]+oy];if(!libero(...c))continue;
          const s=Math.hypot(c[0]-pos[0],c[1]-pos[1])<8?[]:strada(pos,c);if(!s)continue;let l=0,a=pos;s.forEach(p=>{l+=Math.hypot(p[0]-a[0],p[1]-a[1]);a=p});if(l<lm){lm=l;m=s}}return m};
      const verso=(b,poi,chi)=>{const p=Array.isArray(b)?b:(()=>{const r=b.getBoundingClientRect();return punto({clientX:r.left+r.width/2,clientY:r.top+r.height/2})})();
        if(!attiva()){poi();return}
        if(chi){const s=fianco(chi);if(s){trac=false;mira=null;tasti.clear();guarda=chi;if(!s.length){coda=[];arrivo=null;gira(Math.sign(chi[0]-pos[0])||1,0);poi();return}coda=s;arrivo=poi;parti();return}}const q=accanto(pos,p),d=x=>Math.hypot(x[0]-p[0],x[1]-p[1]);
        const s=q&&d(pos)>d(q)+45?fermati(pos,strada(pos,q),150):null;   /* 150 px prima di Parla / Guarda / Entra */trac=false;mira=null;tasti.clear();guarda=p;
        if(!s){coda=[];arrivo=null;gira(Math.sign(p[0]-pos[0])||1,0);poi();return}coda=s;arrivo=poi;parti()};
      const suUI=e=>e.target.closest('button,[role="button"],.box,.cnt,.date');
      sc.addEventListener('pointerdown',e=>{if(e.button!==0||suUI(e)||!attiva())return;const p=meta(punto(e));if(!p)return;e.preventDefault();trac=true;arrivo=null;mira=p;try{st.setPointerCapture(e.pointerId)}catch(_){}parti()});
      sc.addEventListener('pointermove',e=>{const ok=attiva()&&!suUI(e);if(trac){const p=meta(punto(e));if(p){mira=p;parti()}}else sc.classList.toggle('suolo',!!ok&&!!meta(punto(e)))});
      const su=()=>{trac=false};['pointerup','pointercancel','lostpointercapture'].forEach(t=>sc.addEventListener(t,su));
      addEventListener('keydown',e=>{if(!/^Arrow(Left|Right|Up|Down)$/.test(e.key)||e.metaKey||e.ctrlKey||e.altKey||!attiva())return;e.preventDefault();arrivo=null;tasti.add(e.key);parti()});
      addEventListener('keyup',e=>tasti.delete(e.key));addEventListener('blur',()=>tasti.clear());
      const reset=i=>{if(i!=null)g=gruppi[i];coda=[];trac=false;mira=null;arrivo=null;tasti.clear();pos=[...g.base];fk=g.k0;mir=g.mir0;CAM[nome].mosso=false;vesti();disegna(0);g.n.classList.remove('cammina')};
      CAM[nome]={mosso:false,libero,vicina,strada,area,verso,pos:()=>pos,ferma:()=>{sc.dataset.fermo=1},
        reset:()=>{delete sc.dataset.fermo;for(let i=gruppi.length-1;i>=0;i--)reset(i)},usa:id=>{const i=gruppi.findIndex(x=>x.n.dataset.p===id);if(i>=0)reset(i)}};
      CAM[nome].reset()}
    return CAM};
  // ===== MISSIONE DI PAOLO (Figma: MAPPA GIOCO - missione, MISSIONE - Introduzione / Esplorazione 3 e 4 / Fine missione / Video Finale / Rimandi,
  //   MAPPA GIOCO - Rimando mappa / Rimando inventario)
  //   ad aprile 2007 Paolo chiama; cliccandolo parte la missione. Alla fine si sblocca Luca. Poi Silvia (dopo Nicola) e Giovanna (giugno 2023).
  //   TESTI DEI DIALOGHI (PARLA / GUARDA): scritti come segnaposto, da sostituire con quelli definitivi.
  {
    const M='immagini/gioco/missione-paolo/',PE='immagini/gioco/personaggi/',SC='immagini/gioco/scena-personaggio/',TRIG=ym('2007-04'),KEY='missione-paolo';
    const MISS=window.MISS={done:false,presi:new Set(),nuovi:new Set(),fx:{st:0,m:0,so:0},visti:new Set()};
    for(const k in TASKS)delete TASKS[k];   // niente vecchie richieste: l'unica chiamata è quella della missione
    TASKS[KEY]={ask:'Aiutami a capire cosa sta succedendo alla Stecca.'};
    // documenti raccolti nella missione: finiscono nell'inventario di Paolo con il bollino NEW (Figma: Rimando inventario)
    /* da = l'interazione che la genera */
    const I='immagini/gioco/inventario/',RA='immagini/gioco/documenti/',DOCS=[
      {key:'m-sgombero',da:'a',nt:'Nuova foto',d:'2007-04',tipo:'foto',img:I+'foto-laboratorio.png',big:I+'foto-parco.jpg',tit:'La Stecca prima dello sgombero',txt:'Il prato davanti alla Stecca degli artigiani, in via de Castillia. Nell’edificio lavoravano artigiani, associazioni e laboratori del quartiere Isola.',fonte:'Paolo, Stecca degli artigiani',fx:''},
      {key:'m-melting',da:'c',nt:'Nuovo articolo',d:'2007-04',giorno:17,tipo:'web',img:I+'giornale-melting.png',big:I+'articolo-melting.jpg',tit:'Milano - Sgomberata la Stecca degli Artigiani',txt:'Il racconto evidenzia come, nonostante un recente blitz antidroga della polizia, gli spacciatori continuino a controllare indisturbati l’area tra via De Castillia e via Confalonieri, affiancati anche da attività di prostituzione al primo piano dell’edificio. Secondo l’articolo, questa situazione avrebbe ormai soffocato l’originaria esperienza creativa e culturale dello stabile: gran parte degli artisti e degli artigiani se ne sarebbe andata, mentre i pochi rimasti (insieme a realtà come Isola Tv, Apolidia e Cantiere Isola) subiscono furti intimidatori, minacce e ritorsioni se tentano di chiudere gli accessi. Di fronte a danneggiamenti continui alle auto e alla paura diffusa, una parte dei residenti (come il comitato di via De Castillia) arriva a chiedere l’abbattimento della struttura perché ritenuta ormai “fuori controllo”.',fonte:'Melting Pot Europa',fx:'-2 Denaro · +10 Stress'},
      {key:'m-forum',da:'d',nt:'Nuovo documento',d:'2007-04',tipo:'documento',img:I+'doc-mappa.png',big:M+'lettera-masseroli.jpg',tit:'Lettera aperta all’assessore Masseroli',txt:'Il Forum Isola, con le associazioni del quartiere, contesta il progetto modificato Isola-De Castillia: il verde promesso non basta e la Stecca non doveva essere demolita.',fonte:'Forum Isola',fx:'+5 Socialità'},
      {key:'m-demolizione',da:'guarda',nt:'Nuova foto',d:'2007-05',tipo:'foto',img:I+'foto-cantiere.png',disegno:I+'disegno-parco.jpg',big:I+'foto-parco.jpg',tit:'Demolizione della Stecca',txt:'Alla vigilia dello sgombero definitivo dell’edificio (dove resisteva ancora una sede di Rifondazione Comunista), la fondazione Chiamamilano — con Milly Moratti, l’architetto Jacopo Gardella e Michele Sacerdoti dei comitati — presenta un piano alternativo a “dimensione d’uomo”: mantenendo le stesse volumetrie edificabili, propone di abbassare i grattacieli sotto i 100 metri, interrare le strade, ricostruire la Stecca e raddoppiare il verde creando un grande parco da 150.000 metri quadrati (finanziato vendendo posti auto sotterranei). La proposta viene però respinta nettamente da Comune e costruttori: l’assessore Carlo Masseroli la giudica “surreale e fuori tempo massimo” a cantieri già avviati, mentre l’architetto Stefano Boeri e Manfredi Catella (Hines) difendono la sostenibilità del progetto già approvato, sebbene restino ancora aperti diversi ricorsi al TAR.',fonte:'Marco Garofalo, Via Castillia 26',fx:'-6 Socialità'},
      {key:'m-moda',da:'c2',nt:'Nuova foto',d:'2007-12',tipo:'foto',img:I+'foto-trattoria.png',big:M+'manifesto-citta-moda.jpg',tit:'No alla città della moda',txt:'Sui muri dell’Isola compaiono le scritte contro il progetto della Città della Moda e contro gli sfratti.',fonte:'Stefano Gusmeroli, quartiere Isola',fx:''}];
    MISS.docs=DOCS.length;MISS.tutte=on=>{MISS.presi.clear();if(on)DOCS.forEach(o=>{MISS.presi.add(o.key);MISS.visti.add(o.key)})};   /* menu di prova: missione già fatta = fonti già nella cartella */
    window.OGG_EXTRA=id=>id==='oper'?DOCS.filter(o=>MISS.presi.has(o.key)).map(o=>Object.assign({},o,{t:TRIG,b:'stecca',nuovo:!MISS.visti.has(o.key)})):[];   // si sbloccano con la missione (aprile 2007)
    const T_NIC=ym('2013-01'),T_GIO=ym('2023-06');
    const sbloccato=id=>id==='oper'||(id==='fam'&&MISS.done)||(id==='comm'&&MISS.done&&tNow>=T_NIC-1e-6)||(id==='sing'&&!!window.M3&&M3.done)||(id==='asso'&&!!window.M3&&M3.done&&tNow>=T_GIO-1e-6);   /* Luca dopo Paolo, Nicola (Bosco Verticale) da gennaio 2013, Silvia (id 'sing') dopo la missione di Nicola, Giovanna (id 'asso') da giugno 2023 */
    /* personaggio appena sbloccato: il tempo si ferma, la scheda sale con il NEW e sopra compare un fumetto con la sua storia.
       Si chiude con un clic, con Invio o da solo; se c'è altro sullo schermo aspetta. TESTI SEGNAPOSTO */
    const STORIE={
      fam:'Ciao! Sono Luca. Vieni a trovarmi in piazza Gae Aulenti, porto spesso lì i miei bambini a giocare.',
      comm:'Ciao! Sono Nicola. Lavoro per un’impresa di pulizie, mi trovi spesso al Bosco Verticale.',
      sing:'Ciao! Sono Silvia. Vieni a trovarmi in Corso Como, sono spesso lì a fare le commissioni.',
      asso:'Ciao! Sono Giovanna. Vieni a trovarmi nel mio condominio, ci vivo in affitto da tanti anni.'};
    let codaS=[],fineS=null;MISS.zitto=false;
    const altro=()=>!!pending||!!window.__invPoi||(window.QUIETO&&QUIETO())||!!document.querySelector('.g-mis.on,.g-scen.on,.inv.on,.g-dev.on,.g-info-velo.on,.g-chiama.on,.g-tut.on,.g-velo:not(.out),.fbox.cronaca:not(.out)');
    const prossima=()=>{clearTimeout(MISS._giu);if(fineS||!codaS.length)return;if(MISS.zitto||ended){codaS=[];return}if(altro()){MISS._giu=setTimeout(prossima,200);return}MISS.storia(codaS.shift())};
    MISS.alza=ids=>{if(MISS.zitto||ended)return;ids.forEach(i=>{if(!codaS.includes(i))codaS.push(i)});prossima()};
    MISS.storia=id=>{MISS.nuovi.add(id);MISS.alzata=true;renderTray();
      const v=document.createElement('div'),b=document.createElement('div'),t0=performance.now(),T=STORIE[id]||'';v.className='g-velo';newsLayer.prepend(v);document.body.classList.add('g-storia');
      b.className='g-fum';b.setAttribute('role','status');b.innerHTML=`<span class="gf-tag">Ciao, sono ${NAMES[id]}</span><p>${NB(T.replace(/^Ciao! Sono [^.]+\.\s*/,''))}</p><span class="gf-pt" aria-hidden="true"></span>`;document.body.append(b);
      const posa=()=>{const g=document.querySelector(`#tray .gcard[data-c="${id}"]`);if(!g)return;const z=parseFloat(getComputedStyle(b).zoom)||1,q=g.getBoundingClientRect(),cx=(q.left+q.width/2)/z,W=innerWidth/z,l=Math.max(60,Math.min(W-60-b.offsetWidth,cx-b.offsetWidth/2));b.style.left=l+'px';b.style.setProperty('--px',cx-l+'px')};
      posa();addEventListener('resize',posa);
      const via=()=>{if(fineS!==via)return;fineS=null;clearTimeout(tm);removeEventListener('resize',posa);removeEventListener('keydown',tasto,true);v.classList.add('out');b.classList.add('out');setTimeout(()=>{v.remove();b.remove()},400);
        document.body.classList.remove('g-storia');MISS.alzata=false;MISS.nuovi.clear();renderTray();prossima()};
      const avanti=()=>{if(performance.now()-t0>600)via()},tasto=e=>{if(e.key==='Enter'){e.preventDefault();e.stopImmediatePropagation();avanti()}};
      v.addEventListener('pointerdown',e=>e.stopPropagation());[v,b].forEach(x=>x.addEventListener('click',e=>{e.stopPropagation();avanti()}));addEventListener('keydown',tasto,true);
      const tm=setTimeout(via,Math.max(9000,3000+60*T.length));fineS=via};
    /* scorciatoie di prova: niente NEW e niente fumetti per chi sarebbe arrivato nel frattempo */
    MISS.salta=(v,nic=v==='fine',gio=v==='fine')=>{codaS=[];if(fineS)fineS();MISS.zitto=v==='fine';MISS.nic=nic;MISS.gio=gio;
      if(v==='fine'){MISS.nuovi.clear();if(window.RACC){RACC.nc.clear();RACC.aperte.clear();RACC.sync()}[MISS,window.M3].forEach(m=>m&&m.presi.forEach(k=>MISS.visti.add(k)))}};
    // personaggi bloccati: niente scheda né segnaposto finché non si sbloccano; Luca entra quando la missione di Paolo è finita
    const pe=processEvents;processEvents=function(live){pe(live);
      CHARS.forEach(c=>{const s=CS[c.id];if(!s)return;
        if(!sbloccato(c.id)){s.v=null;return}
        if(c.id==='asso'&&!s._in){s._in=1;s.v=c.ev.filter(e=>ym(e[0])<=tNow+1e-6).reduce((t,e)=>t+e[1],0)}   /* Giovanna arriva nel 2023 con tutto quello che le è già successo */
        if(s.v===null){const e=c.ev[0];s.v=e[1];[s.st,s.m,s.so]=e[3];s.hist=[{t:tNow,txt:e[2]}]}});
      if(!MISS.nic&&CS.comm&&CS.comm.v!==null){MISS.nic=true;setTimeout(()=>{MISS.alza(['comm']);drawPins()},0)}   /* gennaio 2013: arriva Nicola */
      if(!MISS.gio&&CS.asso&&CS.asso.v!==null){MISS.gio=true;setTimeout(()=>{MISS.alza(['asso']);drawPins()},0)}   /* giugno 2023: arriva Giovanna */
      if(MISS.done&&tNow>=TRIG&&CS.oper&&CS.oper.v!==null&&!CS.oper._mx){const s=CS.oper;s._mx=1;   /* una volta sola: processEvents(true) gira ogni mese e risommava il bonus */for(const k of ['st','m','so'])s[k]=Math.max(0,Math.min(100,s[k]+MISS.fx[k]))}};
    const dp=drawPins;drawPins=function(){dp();document.querySelectorAll('#lPins .gpin').forEach(g=>{const s=CS[g.dataset.c];g.style.display=s&&s.v!==null?'':'none'})};
    const ch=cardHTML;cardHTML=function(c){let h=ch(c);if(MISS.nuovi.has(c.id)&&!ended&&CS[c.id].v!==null)h=h.replace('class="card gcard','class="card gcard nuovo'+(MISS.alzata?' alzata':'')).replace('<span class="fc-sh"></span>','<span class="fc-sh"></span><span class="fc-new" aria-hidden="true"><b>NEW</b></span>');return h};
    document.getElementById('tray').addEventListener('click',e=>{const g=e.target.closest('.gcard');if(g&&MISS.nuovi.has(g.dataset.c)){MISS.nuovi.delete(g.dataset.c);renderTray()}},true);
    // la chiamata di Paolo: la timeline si ferma ad aprile 2007
    const chiama=()=>{if(MISS.done||!started)return;
      if(pending&&pending.key===KEY&&tNow<TRIG-1e-6){pending=null;call.id=null;updateLock();renderTray();drawPins();return}
      if(!pending&&tNow>=TRIG-1e-6&&CS.oper&&CS.oper.v!==null){tNow=TRIG;startCall('oper',KEY);renderTimeline&&renderTimeline()}};
    const rt=renderTimeline;renderTimeline=function(){rt();chiama();annuncio()};
    let ann=null;
    const annuncio=()=>{};   /* la chiamata ora apre la finestra ENTRA MISSIONE (più sotto): il vecchio box di cronaca non compare più */
    const annuncioVecchio=()=>{const su=!!(pending&&pending.key===KEY)&&!document.body.classList.contains('g-in-miss');
      if(!su){if(ann){const a=ann;ann=null;a.forEach(e=>{e.classList.add('out');setTimeout(()=>e.remove(),450)})}return}
      if(ann)return;
      const cr=document.createElement('div');cr.className='fbox cronaca miss-ann';
      cr.innerHTML=`<div class="fb-box"><div><span class="fb-tag">Il Corriere</span><div class="fb-tit">Sgomberata la Stecca degli artigiani</div></div><p class="fb-txt">Sessanta agenti hanno fatto sfollare i ventisei occupanti stranieri. Quattro di loro si sono barricati all'interno armati di coltelli.</p></div>`
        +`<span class="fb-punta" aria-hidden="true"></span><span class="f-av cronaca"><img src="immagini/gioco/interfaccia/ic-cronaca.svg" alt=""></span>`;
      cr.onclick=()=>openMissione();
      const dt=document.createElement('div');dt.className='mtag fdati miss-ann';
      dt.innerHTML=`<span class="fdato"><span class="r"><img src="immagini/gioco/interfaccia/dato-investimento.svg" alt=""><b>100.000€</b></span><span>Del piano Garibaldi</span></span>`;
      newsLayer.append(cr);ann=[cr];   /* il box giallo del dato (piano Garibaldi) non compare più */
      const segui=()=>{if(!ann)return;const wr=wrap.getBoundingClientRect(),m=mapEl.getScreenCTM();
        const xy=(id,f)=>{const a=anchorOf(id)||anchorOf(f);if(!a)return null;const [X,Y]=P(...a);return [m.a*X+m.e-wr.left,m.d*Y+m.f-wr.top]};
        const s1=xy('stecca','piazza'),s2=xy('zgaribaldi','piazza');
        if(s1){cr.style.left=Math.min(wr.width-190,Math.max(190,s1[0]))+'px';cr.style.top=Math.min(wr.height-170,Math.max(380,s1[1]-20))+'px'}
        if(s2){dt.style.left=Math.min(wr.width-130,Math.max(130,s2[0]))+'px';dt.style.top=Math.min(wr.height-120,Math.max(120,s2[1]))+'px'}
        requestAnimationFrame(segui)};segui()};
    // --- schermate
    const el=document.createElement('div');el.className='g-mis m1';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','Missione di Paolo');
    const fig=(cls,src,l,t,w,h,mir)=>`<img class="fg ${cls}${mir?' mir':''}" src="${src}" alt="" style="left:${l}px;top:${t}px;width:${w}px;height:${h}px">`;
    const om=(l,t,w,h)=>`<span class="om" style="left:${l}px;top:${t}px;width:${w}px;height:${h}px"><img src="${SC}ombra.svg" alt=""></span>`;
    const mi=(id,tipo,l,t,fx)=>`<button class="mi" type="button" data-mi="${id}" style="left:${l}px;top:${t}px">${'<span class="lb">'+tipo+'</span>'}<span class="fx">${fx.join('<br>')}</span></button>`;
    const box=`<div class="box"><span class="sh"></span><div class="bd"><div><div class="nm"></div><div class="sb"></div><span class="fc-inv" role="button" tabindex="0" data-inv="oper" aria-label="Inventario di Paolo"><img src="immagini/gioco/inventario/folder.svg" alt=""></span></div><div class="lo"><div class="bars" style="align-self:stretch"></div></div></div></div>`;
    el.innerHTML=`
      <section class="sc intro"><div class="st"><img src="${M}intro-sfondo.jpg" alt="" style="left:-68px;top:0;width:2232px;height:1246px;object-fit:cover">
        <span style="left:0;top:0;width:1920px;height:1247px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.5));backdrop-filter:blur(1.09px)"></span><img class="sh-t" src="${M}ombra-alto.png" alt="" style="height:136px;left:0;width:1920px;top:0"></div>
        <div class="ui"><div class="date"></div></div></section>
      <section class="sc es1"><div class="st"><img src="${M}strada.png" alt="" style="left:-183.4px;top:-141px;width:2111px;height:1383px">
        <img class="sh-b" src="${M}ombra-basso.png" alt=""><img class="sh-t" src="${M}ombra-alto.png" alt="">
        <span class="gioc">${om(1547,1025,126.6,85.1)}${fig('',SC+'paolo-in-piedi.png',1554.5,782,123.8,318.2,1)}</span>
        ${om(1657,692.5,133.3,89.6)}${fig('',M+'figura-a.png',1649,430,152.2,335.4,1)}
        ${om(718,984,133.3,89.6)}${fig('',M+'figura-c.png',705,721,152.2,335.4)}
        ${mi('entra','Entra',1086,445,['Prosegui nella Stecca'])}${mi('a','Parla',1631,598,['+5 Socialità','+10 Stress'])}${mi('c','Parla',788,870,['+5 Socialità'])}</div>
        <div class="ui"><div class="date"></div>${box}<div class="cnt"><span><b>0</b>/6</span></div></div></section>
      <section class="sc es2"><div class="st"><div class="w"><img src="${M}rovine.png" alt="" style="left:-69px;top:-477px;width:2558px;height:1724px;object-fit:cover">
        ${om(921.1,819.4,120.8,81.1)}${fig('',M+'figura-c.png',916,581.1,137.9,303.9,1)}
        ${om(393.1,858.7,120.8,81.1)}${fig('',M+'figura-d.png',376,621.1,137.9,303.9)}
        <span class="pao-b gioc">${om(1365,1041,126.6,85.1)}${fig('',SC+'paolo-in-piedi.png',1372.5,798,123.8,318.2,1)}</span>
        <span class="pao-f" style="opacity:0;z-index:1090">${om(1365,1041,126.6,85.1)}${fig('',M+'figura-b.png',1344,785,150.7,332)}</span>
        ${mi('guarda','Guarda',1400,549,['+5 Stress'])}${mi('d','Parla',454,766,['+5 Socialità','-5 Stress'])}${mi('c2','Parla',985,766,['+5 Socialità','+5 Stress'])}${mi('lab','Entra',742,476,['Il tuo laboratorio'])}</div>
        <img class="sh-b" src="${M}ombra-basso.png" alt=""><img class="sh-t" src="${M}ombra-alto.png" alt=""></div>
        <div class="ui"><div class="date"></div>${box}<div class="cnt"><span><b>0</b>/6</span></div></div>
        ${fineHTML('Emergenza<br>alla Stecca',5,6,'Paolo torna a casa ma senza un posto in cui ricominciare. Dopo tanti anni che lavora alla Stecca con lo sgombero non ha perso soltanto uno spazio di lavoro, ma un luogo a lui caro. Ora deve riorganizzarsi e aspettare che il Comune mantenga la promessa di ricollocare gli artigiani.')}</section>
      <section class="sc lab"><div class="st"><img src="${M}laboratorio.jpg" alt="" style="left:0;top:-165px;width:1920px;height:1440px">
        ${om(905,1078,262,150)}${fig('',SC+'paolo-in-piedi.png',915,560,254,653,1)}${mi('cassetto','Apri il cassetto',560,742,['Scegli 3 oggetti'])}
        <img class="sh-b" src="${M}ombra-basso.png" alt=""><img class="sh-t" src="${M}ombra-alto.png" alt=""></div>
        <div class="ui"><div class="date"></div>${box}<div class="cnt"><span><b>0</b>/6</span></div></div></section>
      <section class="sc tav"><div class="st"></div><div class="ui"><div class="istr"></div><div class="tv-cas"><span class="tv-n"><b>0</b>/3</span><button class="tv-sl" type="button" disabled></button><button class="tv-sl" type="button" disabled></button><button class="tv-sl" type="button" disabled></button><button class="tv-ok" type="button" disabled>Porta via</button></div></div></section>
      ${rivelaHTML('foto1','<img class="dis" src="immagini/gioco/inventario/disegno-parco.jpg" alt="" style="left:0;top:-16px;width:1920px;height:1280px">','immagini/gioco/inventario/foto-parco.jpg',243,158.5,1433,920,[141.5,-16.4,-20.9,134],'La Stecca degli artigiani, via De Castillia 26','Il lungo edificio dietro il prato è la Stecca, alla vigilia della demolizione. La fondazione Chiamamilano propone un piano alternativo: ricostruirla, abbassare i grattacieli e raddoppiare il verde. Comune e costruttori lo respingono: i cantieri sono già avviati.')}
      <section class="sc mvid"><div class="st"><img class="vbg" src="${M}video-sfondo.jpg" alt=""><span class="vdim"></span>
        <div class="ft f1"><img src="${M}video-1.png" alt=""></div><div class="ft f2"><img src="${M}video-2.png" alt=""></div><div class="ft f3"><img src="${M}video-3.png" alt=""></div></div>
        <div class="ui"><div class="cap">Nei mesi successivi la Stecca verrà demolita contro le proteste delle associazioni</div><button class="av" type="button" aria-label="Avanti"><img src="${M}avanti.svg" alt=""></button><div class="bar"><i></i></div></div></section>
      <section class="sc rim"><div class="rim-b"><button class="rb gioco" type="button">Torna alla mappa</button><button class="rb vedi" type="button">Mostra inventario</button></div></section>
      <div class="dsc" aria-hidden="true"><div class="st"><img class="bg" alt=""><span class="vel"></span><img class="sh-t" src="${M}ombra-alto.png" alt="">
        <span class="pp"><img class="fo-o" src="${PE}sagoma-paolo.svg" alt=""><img class="fo-b" src="${PE}sagoma-paolo.svg" alt=""><img class="fi" src="${PE}ritratto-paolo.svg" alt=""></span>
        <span class="ar"><img class="fo" src="${M}dialoghi/armido-sagoma.svg" alt=""><img class="fi" src="${M}dialoghi/armido.svg" alt=""></span>
        <span class="fr"><img class="fo" src="${M}dialoghi/francesco-sagoma.svg" alt=""><img class="fi" src="${M}dialoghi/francesco.svg" alt=""></span>
        <span class="vo fgd"><img class="fo" src="${M}figura-d.png" alt=""><img class="fi" src="${M}figura-d.png" alt=""></span><span class="ea"><img class="fo" src="${M}dialoghi/artigiano.png" alt=""><img class="fi" src="${M}dialoghi/artigiano.png" alt=""></span></div></div>
      <div class="ui"><div class="dlg"><div class="busto"><img class="o" src="${PE}sagoma-paolo.svg" alt=""><img class="p" src="${PE}ritratto-paolo.svg" alt=""></div>
        <div class="nm"><b></b><small></small></div><div class="bx"><div class="in"><div class="tx"></div></div><button class="av" type="button" aria-label="Avanti"><img src="${M}avanti.svg" alt=""></button></div></div></div>`;
    document.body.append(el);
    const q=s=>el.querySelector(s),qa=s=>[...el.querySelectorAll(s)];
    const scala=()=>{el.style.setProperty('--sk',Math.max(innerWidth/1920,innerHeight/1247));el.style.setProperty('--mk',Math.min(innerWidth/1920,innerHeight/1247))};scala();addEventListener('resize',scala);
    // TESTI (segnaposto): chi parla, cosa dice, effetto su Paolo
    const DIALOGHI={
      intro:{nm:'Paolo',sb:'Fabbro, 42 anni',busto:1,tx:'<strong>Sono un po’ preoccupato per la mia attività!</strong>Nessuno dei miei compagni ha saputo darmi delle risposte, o rassicurazioni. Ho bisogno di andare alla Stecca e chiedere cosa sta succedendo. Aiutami a fare chiarezza sulla situazione.'},
      a:{nm:'Armido',sb:'Falegname della Stecca dal 1984',sc:'graffiti',chi:'armido',
        dom:'Ho sentito che dopo lo sgombero ti sei rifiutato di lasciare il tuo laboratorio al secondo piano. <b>Cosa farai se demoliranno davvero la Stecca?</b>',
        tx:'Ho presentato una domanda al comune, sperando di ottenere tutto il secondo piano, in sostegno agli artigiani, dopo vent’anni che lavoro qui potrei avere la possibilità di diventarne proprietario. <b>Per tutti questi anni sono stato io ad aprire al mattino e chiudere alla sera questo edificio abbandonato.</b>',
        tx2:'<b>Per riqualificare questa zona non serve raderla al suolo.</b> Ha delle potenzialità proprie, che basta solo far riemergere, riattivare. Mi sono chiesto, il comune non è interessato?',fx:{so:3,st:5},pt:1},
      c:{nm:'Francesco',sb:'Parte del comitato di Via de Castillia',sc:'rovine',chi:'francesco',
        tx:'Svegliarsi e trovare le gomme a terra o i vetri rotti era diventata la regola.<br><b>Sono d’accordo con l’abbattere la Stecca perché ormai è un’area fuori controllo che porta solo degrado e paura.</b>',fx:{so:3},pt:1},
      d:{nm:'Volontario',sb:'Associazione di quartiere',sc:'rovine',chi:'volontario',tx:'<strong>Alcuni attrezzi del tuo laboratorio li abbiamo messi al sicuro.</strong>Non tutti, però. Il Comune promette un ricollocamento per le associazioni.',fx:{so:3,st:-3},pt:2},
      c2:{nm:'Ex artigiano',sb:'Laboratorio di falegnameria',sc:'rovine',chi:'artigiano',tx:'<strong>Ricollocarci, dicono. Ma dove? E per quanto?</strong>Trent’anni di lavoro qui dentro, e adesso un capannone provvisorio.',fx:{so:3,st:3},pt:2},
    };
    DIALOGHI.lab={nm:'Paolo',sb:'Fabbro, 42 anni',busto:1,tx:'<strong>Il mio laboratorio. È rimasto tutto come l’ho lasciato.</strong>Non posso portare via ogni cosa: <b>ho posto solo per tre oggetti</b>.'};
    let punti=0,fatti=new Set(),dopo=null,eraPlay=false;
    const scheda=()=>{const s=CS.oper,c=CHARS.find(x=>x.id==='oper');qa('.box .nm').forEach(x=>x.textContent=NAMES.oper);qa('.box .sb').forEach(x=>x.textContent=subOf(c));
      qa('.box .bars').forEach((b,i)=>{b.innerHTML=BARRE.html(s,'oper');BARRE.delta(b,'mp'+i)})};
    const conta=()=>qa('.cnt').forEach(c=>{c.querySelector('b').textContent=punti;c.classList.remove('scatta');void c.offsetWidth;c.classList.add('scatta')   /* non "pop": la mappa nasconde .pop */});
    const vai=n=>{qa('.sc').forEach(s=>s.classList.toggle('on',s.classList.contains(n)||(n==='rim'&&s.classList.contains('mvid'))));   // i rimandi stanno sopra l'ultimo fotogramma del video
      const [ml,y]=fmtL(tNow).split(' ');qa('.date').forEach(d=>d.innerHTML=`${ml.slice(0,3)} <b>${y}</b>`)};
    const dlg=q('.dlg');
    /* dialoghi (Figma: INTERAZIONE - dialogo): scena a tutto schermo, Paolo a sinistra e l'altro a destra; chi ascolta è sbiadito, la targhetta sta dalla parte di chi parla */
    const dsc=q('.dsc'),SF={graffiti:M+'dialoghi/sfondo-graffiti.jpg',rovine:M+'dialoghi/sfondo-rovine.jpg'};
    const battuta=(chi,nm,sb,tx)=>{dlg.querySelector('.nm b').textContent=nm;dlg.querySelector('.nm small').textContent=sb;dlg.classList.toggle('dx',chi==='altro');dlg.querySelector('.tx').innerHTML=NB(tx);dsc.dataset.parla=chi;
      dlg.classList.add('on');setTimeout(()=>dlg.querySelector('.av').focus({preventScroll:true}),80)};
    let parlando=false,salto=0;const parla=(k,poi)=>{const D=DIALOGHI[k],scena=!!D.sc;parlando=true;const s0=salto;
      dsc.classList.toggle('on',scena);if(scena){dsc.querySelector('.bg').src=SF[D.sc];dsc.dataset.sc=D.sc;dsc.dataset.chi=D.chi||''}
      dlg.querySelector('.busto').style.display=D.busto&&!scena?'':'none';
      const passi=[];if(D.dom)passi.push(['paolo','Paolo','Fabbro, 42 anni',D.dom]);passi.push([D.nm==='Paolo'?'paolo':'altro',D.nm,D.sb,D.tx]);if(D.tx2)passi.push(['altro',D.nm,D.sb,D.tx2]);
      let i=0;const avanti=()=>{if(i<passi.length){battuta(...passi[i++]);dopo=avanti;return}dsc.classList.remove('on');dopo=null;setTimeout(()=>{if(s0!==salto)return;parlando=false;if(poi)poi()},scena?350:0)};avanti()};
    dialogoOvunque(el,()=>parlando);avantiOvunque(el);
    dlg.querySelector('.av').onclick=()=>{dlg.classList.remove('on');const f=dopo;dopo=null;if(f)setTimeout(f,250)};
    const effetto=fx=>{if(!fx)return;const s=CS.oper;for(const k in fx){MISS.fx[k]+=fx[k];s[k]=Math.max(0,Math.min(100,s[k]+fx[k]))}requestAnimationFrame(scheda);renderTray()};
    /* ogni interazione finita mette da sola la sua fonte nell'inventario di Paolo */
    const fatto=k=>{fatti.add(k);qa(`.mi[data-mi="${k}"]`).forEach(b=>b.classList.add('fatto'));blocchi()};
    const FUORI=['a','c'],DENTRO=['d','c2','guarda'],tutti=L=>L.every(x=>fatti.has(x));
    const blocchi=()=>{q('.mi[data-mi="entra"]').classList.toggle('chiusa',!tutti(FUORI));q('.mi[data-mi="lab"]').classList.toggle('chiusa',!tutti(DENTRO))};   /* lucchetto: prima si finiscono le altre interazioni della scena */
    const archivia=k=>{const o=DOCS.find(x=>x.da===k);MISS.presi.add(o.key);RACC.inMissione(el,k,'oper',o.img,()=>{punti=MISS.presi.size;conta()})};   /* la fonte vola dal personaggio nella cartella, poi il contatore sale */
    const rivela=rivelaMotore(el,n=>vai(n));
    el.addEventListener('click',e=>{const b=e.target.closest('.mi');if(!b||b.classList.contains('fatto')||dlg.classList.contains('on')||SCENA.giu)return;const k=b.dataset.mi;
      if(k==='entra'){if(b.classList.contains('chiusa')){SCENA.vela(q('.es1'),[b],{img:LUCCO,txt:'La polizia sta ancora intervenendo all’interno dell’edificio per sgomberare le ultime persone, devi tornare più tardi. Nel frattempo confrontati con i presenti e raccogli informazioni sullo stato della Stecca.'});return}
      }
      if(k==='lab'&&b.classList.contains('chiusa')){SCENA.vela(q('.es2'),[b],{img:LUCCO,txt:'La porta del tuo laboratorio è di qua.<br>Prima di entrare, completa le interazioni rimanenti in questo spazio.'});return}
      if(k==='cassetto'){TAVOLO.apri();return}
      /* prima Paolo ci arriva a piedi (VICINO_A: dove si mette, per i tasti che stanno in alto), poi parte l'interazione */
      const n=b.closest('.sc').classList.contains('es2')?'es2':'es1';CAM[n].verso(VICINO_A[k]||b,()=>{if(b.classList.contains('fatto')||parlando||SCENA.giu)return;
        if(k==='entra'){fatto(k);setTimeout(()=>{vai('es2');conta()},450);return}
        if(k==='guarda'){rivela('foto1');return}
        if(k==='lab'){q('.es2').classList.add('torna');q('.sc.lab').classList.add('intro');vai('lab');const s0=salto;setTimeout(()=>{if(s0===salto)parla('lab',()=>q('.sc.lab').classList.remove('intro'))},700);return}   /* finché Paolo parla la stanza è vuota: figura e tasto compaiono quando si va avanti */
        parla(k,()=>{fatto(k);effetto(DIALOGHI[k].fx);archivia(k)})},PERSONE[k])});
    const PERSONE={a:[1722,740],c:[785,1035],d:[445,925],c2:[985,885]};   /* dove poggiano i piedi le persone con cui si parla: Paolo si mette al loro fianco */
    const VICINO_A={entra:[1180,700],a:[1610,790],c:[905,1075],guarda:[1240,740],d:[610,900],c2:[965,875],lab:[800,660]};
    el.addEventListener('click',e=>{if(!e.target.closest('.foto1 .xg')||!q('.foto1').classList.contains('vista')||fatti.has('guarda'))return;fatto('guarda');q('.es2').classList.add('torna');vai('es2');effetto({st:5});setTimeout(()=>archivia('guarda'),500)});
    const CAM=cammina(el,{
      es1:{area:[[300,1247],[620,1040],[745,965],[1040,790],[1300,630],[1440,610],[1560,560],[1680,480],[1800,400],[1920,330],[1920,900],[1430,1247]],ost:[[785,1035,95,45],[1722,740,90,42]]},
      es2:{area:[[0,600],[200,520],[330,430],[500,480],[700,600],[950,760],[1060,700],[1250,745],[1500,840],[1700,900],[1920,980],[1920,1247],[660,1247],[580,1170],[450,1090],[300,1100],[200,1010],[0,1000]],ost:[[445,925,85,40],[985,885,85,40],[1095,915,60,35],[1170,950,60,35]]}},()=>parlando);
    /* IL TAVOLO DEL LABORATORIO (ultima interazione): Paolo può portare via solo tre oggetti. I contorni sono in px di tavolo.jpg (2304 × 1728);
       d = uno o più tracciati, nome = etichetta, art = come lo dice Paolo, fx = effetto sulle barre. TESTI ED EFFETTI SEGNAPOSTO */
    const OGGETTI=[
      {k:'lampada',nome:'Lampada',art:'la lampada',fx:{m:2},d:['M602 475a154 154 0 1 1-308 0a154 154 0 1 1 308 0Z','M922 674a142 142 0 1 1-284 0a142 142 0 1 1 284 0Z','M256 226L268 206L300 198L345 228L420 312L620 480L650 500L700 498L722 530L730 570L690 590L620 548L465 412L470 480L448 498L420 470L300 290Z']},
      {k:'carte',nome:'Carte e bollette',art:'le mie carte',fx:{st:-3},d:['M165 1076L194 1053L190 1038L222 1012L240 1024L496 931L600 1218L664 1230L661 1270L692 1337L678 1372L374 1493L334 1482Z']},
      {k:'disegno',nome:'Disegno piegato',art:'il disegno',fx:{st:-3},d:['M838 940L1155 877L1245 1338L927 1403Z']},
      {k:'lettera',nome:'Lettera aperta all’assessore',art:'la lettera',fx:{so:3},desc:'Questa è la lettera all’assessore che i comitati hanno scritto per chiedere di non costruire i 9 edifici del nuovo piano sui giardini di via Confalonieri, l’unica area verde del quartiere! Avevano chiesto anche di risparmiare la Stecca dalla demolizione e di recuperarla come Centro per l’arte. Chissà cosa succederà dopo oggi.',d:['M973 361L1225 360L1227 728L973 728Z']},
      {k:'matite',nome:'Barattolo di matite',art:'le matite',fx:{m:2},d:['M1389 336L1402 328L1416 342L1430 336L1419 284L1428 280L1442 308L1462 324L1514 316L1538 266L1545 310L1534 332L1552 345L1606 312L1601 332L1578 365L1586 420L1599 448L1590 460L1578 462L1567 495L1550 512L1490 524L1440 508L1416 480L1408 415L1418 385L1394 350Z']},
      {k:'tessera',nome:'Tessera – Comitato I Mille',art:'la tessera',fx:{so:3},desc:'Non c’erano solo laboratori alla Stecca. C’erano persone che si incontravano, si organizzavano e si battevano per mantenere vivo il quartiere: il comitato I Mille è solo uno dei tanti.',d:['M1288 710L1362 720L1372 702L1378 690L1394 652L1418 618L1470 596L1520 600L1556 634L1567 680L1561 740L1546 780L1561 840L1559 900L1541 931L1512 941L1489 926L1477 880L1489 830L1515 780L1528 740L1526 690L1505 651L1480 636L1445 645L1420 670L1406 695L1396 729L1460 746L1470 757L1446 864L1434 873L1266 841L1259 830L1280 722Z']},
      {k:'manifesto',nome:'Volantino Isola Art District',art:'il volantino',fx:{so:3},desc:'L’idea della Stecca come centro culturale e artistico è nata dai ragazzi di Isola Art Center, che hanno adibito il secondo piano a spazio di esposizione di opere d’arte ed eventi.',d:['M1685 319L2076 382L1991 934L1597 868Z']},
      {k:'calibro',nome:'Calibro',art:'il calibro',fx:{m:3},desc:'Ricordo di averne parlato con il mio collega Luigi tempo fa. Mi disse che si stava guardando intorno per un nuovo posto in cui spostarsi, ma i laboratori per gli artigiani in città stanno raggiungendo prezzi folli, specialmente dopo la moda dei loft.',d:['M1321 1010L1334 997L1387 983L1390 968L1422 964L1432 974L1461 969L1467 990L1450 1008L1443 1020L1448 1042L1459 1046L1457 1063L1449 1066L1451 1096L1472 1231L1440 1238L1418 1101L1403 1103L1392 1096L1392 1081L1400 1077L1395 1036L1334 1031L1324 1018Z']},
      {k:'scalpello',nome:'Scalpello',art:'lo scalpello',fx:{m:3},d:['M1258 999L1290 985L1308 991L1358 1160L1366 1194L1379 1215L1386 1245L1401 1265L1448 1378L1451 1396L1436 1413L1412 1414L1397 1399L1339 1246L1337 1204L1314 1151L1307 1116Z']},
      {k:'foto',nome:'Foto con il collega',art:'la foto',fx:{so:3},desc:'Eravamo in trenta, colleghi ma anche amici e compagni di lavoro. Oggi la Stecca si sta svuotando, ma speriamo in una ricollocazione il prima possibile, per poter continuare la nostra attività.',d:['M1590 990L2057 1034L2025 1364L1558 1318Z']}];
    const TAVOLO=(()=>{const st=q('.tav .st'),cas=q('.tv-cas'),SL=[...cas.querySelectorAll('.tv-sl')],ok=q('.tv-ok'),istr=q('.tav .istr'),IMG=M+'tavolo.jpg',presi=[],NOMI={m:'Denaro',st:'Stress',so:'Socialità'},TW=1498,OX=(1920-TW)/2,SU=50,SCALA=TW/2304;
      /* ogni oggetto è un PNG ritagliato (immagini/gioco/missione-paolo/oggetti/, riquadro nel sistema 2304×1728 della foto): prima era la foto intera ritagliata dieci volte, e il sollevamento con l'ombra la ridipingeva tutta */
      const BOX={lampada:[252,194,674,626],carte:[161,927,535,570],disegno:[834,873,415,534],lettera:[969,356,262,376],matite:[1385,262,225,266],tessera:[1255,592,316,353],manifesto:[1593,315,487,623],calibro:[1317,960,159,282],scalpello:[1254,981,201,437],foto:[1554,986,507,382]},PZ=k=>M+'oggetti/'+k+'.png';let scelto=false;
      const effetti=fx=>Object.entries(fx).map(([k,v])=>(v>0?'+':'')+v+' '+NOMI[k]).join(' · ');
      st.innerHTML=`<span class="tv-fondo" style="left:${OX}px;top:${SU}px;width:${TW}px;height:${TW*.75}px"></span><svg class="tv" viewBox="0 0 2304 1728" style="left:${OX}px;top:${SU}px;width:${TW}px;height:${TW*.75}px"><image href="${IMG}" width="2304" height="1728"/>
        ${OGGETTI.map(o=>`<g class="tv-o" data-o="${o.k}" tabindex="0" role="button" aria-pressed="false" aria-label="${o.nome}, ${effetti(o.fx)}"><g class="vuoto">${o.d.map(d=>`<path d="${d}"/>`).join('')}</g><g class="pezzo"><image href="${PZ(o.k)}" x="${BOX[o.k][0]}" y="${BOX[o.k][1]}" width="${BOX[o.k][2]}" height="${BOX[o.k][3]}"/></g></g>`).join('')}</svg><span class="tv-et" aria-hidden="true"><b></b><em></em><p></p></span>`;
      const et=st.querySelector('.tv-et'),nodo=k=>st.querySelector(`.tv-o[data-o="${k}"]`),og=k=>OGGETTI.find(o=>o.k===k);
      const riq=k=>{const b=nodo(k).querySelector('.vuoto').getBBox();return [b.x,b.y,b.width,b.height]};
      const mini=k=>`<img src="${PZ(k)}" alt="" decoding="async">`;
      const nota=()=>{istr.textContent='Seleziona 3 oggetti da portare via'};let tn=0;
      const disegna=()=>{SL.forEach((s,i)=>{const k=presi[i];s.disabled=!k;if(s.dataset.o!==(k||'')){s.dataset.o=k||'';s.innerHTML=k?mini(k):''}s.setAttribute('aria-label',k?'Rimetti sul tavolo: '+og(k).nome:'Posto libero')});
        OGGETTI.forEach(o=>{const p=presi.includes(o.k),n=nodo(o.k);n.classList.toggle('preso',p);n.setAttribute('aria-pressed',p)});
        q('.tv-n b').textContent=presi.length;ok.disabled=presi.length<3;q('.tav').classList.toggle('pieno',presi.length===3);if(presi.length)scelto=true;q('.tav').classList.toggle('scelto',scelto);nota()};   /* il box nero sparisce al primo oggetto scelto */
      const vola=(k,i)=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;const a=nodo(k).querySelector('.vuoto').getBoundingClientRect(),z=SL[i],b=z.getBoundingClientRect(),f=document.createElement('div');f.className='tv-vola';f.innerHTML=mini(k);
        Object.assign(f.style,{left:a.left+'px',top:a.top+'px',width:a.width+'px',height:a.height+'px'});document.body.append(f);const s=Math.min(b.width/a.width,b.height/a.height)*.86;z.classList.add('arriva');
        f.animate([{transform:'none'},{transform:'translate(0,-26px) scale(1.06)',offset:.25},{transform:`translate(${b.left+b.width/2-a.left-a.width/2}px,${b.top+b.height/2-a.top-a.height/2}px) scale(${s})`}],{duration:620,easing:'cubic-bezier(.3,0,.2,1)'}).finished.catch(()=>{}).then(()=>{f.remove();z.classList.remove('arriva')})};
      const tocca=k=>{const i=presi.indexOf(k);if(i>=0){presi.splice(i,1);disegna();return}
        if(presi.length===3){cas.classList.remove('no');void cas.offsetWidth;cas.classList.add('no');return}
        presi.push(k);disegna();vola(k,presi.length-1);if(window.SUONO)SUONO('documento')};
      const mostra=g=>{if(!g){et.classList.remove('on');return}const o=og(g.dataset.o),[x,y,w,h]=riq(o.k);et.querySelector('b').textContent=o.nome;et.querySelector('em').textContent=presi.includes(o.k)?'Rimetti a posto':effetti(o.fx);et.querySelector('p').textContent=o.desc||'';et.classList.toggle('desc',!!o.desc);et.style.left=OX+(x+w/2)*SCALA+'px';et.style.top=(y+h/2)*SCALA+SU+'px';et.classList.add('on')};
      st.addEventListener('pointerover',e=>mostra(e.target.closest('.tv-o')));st.addEventListener('pointerleave',()=>mostra(null));st.addEventListener('focusin',e=>{const g=e.target.closest('.tv-o');if(g&&g.matches(':focus-visible'))mostra(g)});
      st.addEventListener('click',e=>{const g=e.target.closest('.tv-o');if(!g||parlando)return;tocca(g.dataset.o);mostra(g)});
      st.addEventListener('keydown',e=>{const g=e.target.closest('.tv-o');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();e.stopPropagation();tocca(g.dataset.o);mostra(g)}});
      SL.forEach(s=>s.addEventListener('click',()=>{if(s.dataset.o&&!parlando)tocca(s.dataset.o)}));
      ok.addEventListener('click',()=>{if(presi.length<3||parlando)return;MISS.oggetti=[...presi];const [a,b,c]=presi.map(k=>og(k).art),frase=`${a}, ${b} e ${c}.`,fx={};presi.forEach(k=>{const f=og(k).fx;for(const x in f)fx[x]=(fx[x]||0)+f[x]});mostra(null);
        DIALOGHI.scelti={nm:'Paolo',sb:'Fabbro, 42 anni',busto:1,tx:`<strong>${frase[0].toUpperCase()+frase.slice(1)}</strong>Tutto il resto rimane qui, e <b>qui verrà demolito</b>.`};
        parla('scelti',()=>{fatto('cassetto');fatto('lab');vai('es2');setTimeout(()=>{effetto(fx);punti++;conta()},500);const s0=salto;setTimeout(()=>{if(s0===salto){panna();CAM.es2.verso([1443,1091],()=>{if(s0===salto)fine()})}},650)})});   /* fuori Paolo non resta fermo: cammina subito verso il punto da cui guarda la Stecca, poi si chiude */
      return {apri(){disegna();vai('tav');qa('.es2 img').forEach(i=>{try{i.decode().catch(()=>{})}catch(_){}})},reset(){presi.length=0;scelto=false;MISS.oggetti=[];mostra(null);disegna()}}})();
    const panna=()=>{const e=q('.es2'),w=e.querySelector('.w');if(w.style.transform)return;e.classList.remove('torna');void w.offsetWidth;w.style.transform='translateX(-354px)'};   /* la camera scorre mentre Paolo cammina, in un solo movimento (con torna lo scorrimento era istantaneo e Paolo sembrava saltare) */
    const fine=()=>{CAM.es2.ferma();panna();   // la scena scorre, Paolo si gira, poi si apre la finestra MISSIONE COMPLETATA
      setTimeout(()=>{const b=q('.pao-b'),f=q('.pao-f'),[x,y]=(b.style.translate||'0px 0px').split(' ').map(parseFloat);f.style.translate=`${x}px ${y||0}px`;   /* stessa ombra, stesso punto: niente scatto in avanti quando si gira */f.style.zIndex=Math.max(1090,parseInt(b.style.zIndex)||0);b.style.opacity=0;f.style.opacity=1},450);   /* si gira dov'è arrivato, non salta in un altro punto */setTimeout(()=>{q('.es2').classList.add('finita');q('.fmw').classList.add('on');setTimeout(()=>q('.fm3-av').focus({preventScroll:true}),700)},1400)};
    // video: se c'è il file immagini/gioco/missione-paolo/video.mp4 parte quello, altrimenti le foto del Figma si muovono come un video
    const video=()=>{vai('mvid');const V=q('.mvid');let fatto=false;const avanti=()=>{if(fatto)return;fatto=true;vai('rim');setTimeout(()=>q('.rim .gioco').focus({preventScroll:true}),400)};
      const v=document.createElement('video');v.src=M+'video.mp4';v.playsInline=true;v.autoplay=true;
      v.onerror=()=>{v.remove();V.classList.add('gira');setTimeout(()=>V.classList.add('cap-on'),4800);setTimeout(avanti,12000)};
      v.onended=avanti;v.onloadeddata=()=>{V.style.setProperty('--dur',(v.duration||12)+'s');V.classList.add('gira');V.querySelector('.st').style.visibility='hidden'};
      V.prepend(v);V.querySelector('.av').onclick=()=>{v.pause();avanti()}};
    q('.fm3-av').onclick=video;
    const chiudi=()=>{el.classList.remove('on');document.body.classList.remove('g-in-miss');MISS.done=true;MISS.alza(['fam']);pending=null;call.id=null;updateLock();
      setTime(tNow);renderTray();drawPins();if(!pending&&!ended)setPlay(true);/* come alla fine delle altre task: la timeline riparte */setTimeout(()=>{qa('.sc').forEach(s=>s.classList.remove('on'));el.querySelector('.mvid video')?.remove()},600)};
    q('.rim .gioco').onclick=chiudi;   // Rimando mappa: Luca sbloccato con il NEW, Paolo torna blu
    q('.rim .vedi').onclick=()=>{window.__invPoi=1;chiudi();setTimeout(()=>{window.openInventario&&openInventario('oper');window.__invPoi=0},350)};   // Rimando inventario: i documenti della missione con il NEW
    window.openMissione=()=>{parlando=false;for(const k in CAM)CAM[k].reset();punti=0;fatti=new Set();MISS.presi.clear();if(SCENA.giu)SCENA.giu();DOCS.forEach(o=>MISS.visti.delete(o.key));qa('.mi').forEach(b=>b.classList.remove('fatto'));blocchi();TAVOLO.reset();q('.es2').classList.remove('torna');q('.es2 .w').style.transform='';q('.pao-b').style.opacity=1;q('.pao-f').style.opacity=0;q('.pao-f').style.translate='';q('.sc.lab').classList.remove('intro');q('.fmw').classList.remove('on');q('.es2').classList.remove('finita');
      const V=q('.mvid');V.classList.remove('gira','cap-on');V.querySelector('.st').style.visibility='';conta();scheda();
      eraPlay=false;setPlay(false);el.classList.add('on');document.body.classList.add('g-in-miss');annuncio();vai('intro');const s0=salto;setTimeout(()=>{if(s0===salto)parla('intro',()=>vai('es1'))},500)};
    // clic su Paolo mentre chiama: parte la missione
    const oc3=onCharClick;onCharClick=function(id){if(pending&&pending.key===KEY&&id==='oper'){openMissione();return}return oc3(id)};
    el.addEventListener('keydown',e=>{if(e.key==='Escape')e.stopPropagation()});
    /* Esc: la missione si salta e si arriva dritti alla finestra MISSIONE COMPLETATA */
    addEventListener('keydown',e=>{if(e.key!=='Escape'||!el.classList.contains('on')||q('.es2 .w').style.transform||q('.mvid.on,.rim.on')||document.querySelector('.inv.on,.g-dev.on'))return;
      e.preventDefault();e.stopImmediatePropagation();if(SCENA.giu){SCENA.giu();return}salto++;dlg.classList.remove('on');dopo=null;parlando=false;q('.dsc').classList.remove('on');
      DOCS.forEach(o=>MISS.presi.add(o.key));fatti=new Set(['a','c','d','c2','guarda','lab','cassetto']);qa('.mi').forEach(b=>b.classList.add('fatto'));punti=6;vai('es2');conta();fine()},true);
  }
__MISSIONE3__
__MISSIONE5__
  // ===== CHIAMATA DI UNA MISSIONE: quando un personaggio chiama la mappa si scurisce e compare la finestra di introduzione con ENTRA MISSIONE
  {
    const CH={'missione-paolo':{c:'oper',luogo:'Stecca<br>degli artigiani',b:'stecca',tema:'Frattura identitaria',tag:'Paolo ha bisogno di te!',tit:'Emergenza<br>alla Stecca',sub:'Il laboratorio di Paolo',apri:()=>window.openMissione&&openMissione(),
        txt:'Questa mattina sessanta agenti hanno sgomberato la Stecca degli artigiani, l’edificio che ospita il laboratorio di falegnameria di Paolo. Seguilo mentre va a controllare di persona cosa è successo ai suoi compagni e <b>aiutalo a capire cosa ne sarà del suo laboratorio</b>.'},
      'missione-nicola':{c:'comm',luogo:'Bosco<br>Verticale',b:'bosco',tema:'Disparità',tag:'Nicola ha bisogno di te!',tit:'Dal primo<br>all’ultimo piano',sub:'I balconi del Bosco Verticale',apri:()=>window.openMissione3&&openMissione3(),
        txt:'L’impresa di pulizie per cui lavora Nicola è stata chiamata da un residente di un appartamento del Bosco Verticale. Nicola ha l’opportunità di entrare e vedere con i propri occhi come sono questi lussuosissimi edifici. <b>Attenzione! Dovrà seguire delle regole ben precise per pulire il balcone.</b>'},
      /* missioni ancora da costruire: la finestra si apre solo dal menu Canc; ENTRA MISSIONE la chiude e si torna alla mappa. TESTI SEGNAPOSTO */
      'prova-fam':{c:'fam',luogo:'Piazza<br>Gae Aulenti',b:'piazza',tema:'City marketing',prova:1,txt:'La missione di Luca non è ancora pronta: il testo è da scrivere.'},
      'prova-sing':{c:'sing',luogo:'Corso<br>Como',b:'cc',tema:'Gentrificazione',prova:1,txt:'La missione di Silvia non è ancora pronta: il testo è da scrivere.'},
      /* Giovanna (giugno 2025): finestra nel formato nuovo, come Paolo */
      'missione-giovanna':{c:'asso',px:.38,   /* il segnaposto di Giovanna sta più a destra della finestra, altrimenti finiva sotto il bordo */
        luogo:'Condominio<br>di Giovanna',b:'condominio',tema:'Privatizzazioni',tag:'Giovanna ha bisogno di te!',tit:'Il nuovo edificio<br>accanto a casa',sub:'Un appartamento nel quartiere',apri:()=>window.openMissione5&&openMissione5(),
        txt:'Accanto al condominio di Giovanna sta sorgendo un nuovo edificio, che ha portato via la luce dalle finestre la mattina e ha svalutato la sua abitazione. Giovanna ha deciso di trasferirsi, ma vuole rimanere nel quartiere in cui è cresciuta: <b>aiutala a trovare una casa a Porta Nuova</b>.'}};   /* testi dal Figma «Da aggiungere» (2681:14358) */
    /* UNA COSA ALLA VOLTA: quando un personaggio chiama il tempo si ferma subito, ma la sua scheda diventa rossa (e poi si apre la finestra)
       solo quando sulla mappa non c'è altro: notizie, fumetti, scelte, tutorial */
    window.OCCUPATO=()=>!!(window.NOTIZIE&&NOTIZIE.attive())||document.body.matches('.g-scelta,.g-storia,.g-tut-on')||!!document.querySelector('.g-fum:not(.out),.fbox:not(.out),.g-velo:not(.out),.g-tut.on,.g-mis.on,.g-scen.on,.inv.on,.g-info-velo.on');
    startCall=function(id,key){pending={c:id,key};setPlay(false);updateLock();
      const go=()=>{if(!pending||pending.c!==id||call.id)return;if(OCCUPATO()){setTimeout(go,250);return}call.id=id;renderTray();drawPins()};go()};
    const v=document.createElement('div');v.className='g-chiama';v.setAttribute('role','dialog');v.setAttribute('aria-modal','true');
    v.innerHTML=`<div class="gc-col"><span class="gc-tag">Nuova missione</span><div class="gc-box"><span class="gc-sh"></span><div class="gc-in"><img class="gc-st" src="immagini/gioco/interfaccia/stelle-grigie.svg" alt="">
      <h2 class="gc-tit"></h2><div class="gc-ct"><span class="gc-tema"></span><p class="gc-txt"></p></div><button class="gc-go" type="button">Entra nella missione</button></div></div></div><img class="gc-pin" alt="">`;
    document.body.append(v);
    let aperta=null,vista=null,dal=0;
    const libero=()=>!!call.id&&!(window.NOTIZIE&&NOTIZIE.attive())&&!document.querySelector('.g-mis.on,.g-scen.on,.inv.on,.g-dev.on,.g-intro:not(.via),.g-tut.on,.g-fine.on')&&!document.body.classList.contains('g-scelta')&&!document.body.classList.contains('g-in-intro');
    const chiudi=()=>{if(!aperta)return;aperta=null;v.classList.remove('on');document.body.classList.remove('g-chiama-on')};
    /* dietro il velo la mappa si avvicina al luogo, che resta visibile a destra del riquadro */
    let cam0=null;const avvicina=(b,px=.29)=>{const a=anchorOf(b);if(!a)return;if(!cam0)cam0={...cam};const ora={...cam};Object.assign(cam,{tx:a[0],ty:a[1],zoom:Math.min(ZOOM_MAX,3)});panPx(innerWidth*px,innerHeight*.02);const to={...cam};Object.assign(cam,ora);animateCam(to,900)};
    const allontana=()=>{if(cam0){const c=cam0;cam0=null;animateCam(c,700)}};
    /* sopra il velo restano accesi la scheda (bassa) e il segnaposto di chi chiama: il segnaposto è una copia che segue quello della mappa */
    const pin=v.querySelector('.gc-pin'),seguiPin=()=>{if(!aperta){pin.style.opacity=0;return}const p=PIN[CH[aperta].c],im=p&&p.querySelector('image');
      if(im){const r=im.getBoundingClientRect(),s=im.getAttribute('href');if(pin.getAttribute('src')!==s)pin.src=s;Object.assign(pin.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',opacity:1})}else pin.style.opacity=0;requestAnimationFrame(seguiPin)};
    const mostra=k=>{const D=CH[k];aperta=k;avvicina(D.b,D.px);seguiPin();
      v.querySelector('.gc-tag').textContent=D.tag||'Nuova missione';v.querySelector('.gc-tit').innerHTML=D.tit?'<span>'+D.tit+'</span>':D.luogo;v.querySelector('.gc-tema').textContent=D.sub||D.tema;v.classList.toggle('nuova',!!D.tit);v.querySelector('.gc-txt').innerHTML=NB(D.txt);
      if(window.RACC&&RACC.chiudi)RACC.chiudi();document.querySelectorAll('.fbox:not(.scelta)').forEach(e=>e.remove());
      v.classList.add('on');document.body.classList.add('g-chiama-on');setTimeout(()=>v.querySelector('.gc-go').focus({preventScroll:true}),500)};
    const finisci=()=>{if(!aperta||!CH[aperta].prova)return;chiudi();allontana();call.id=null;renderTray();drawPins()};
    window.CHIAMATA={chiudi:finisci,prova:id=>{const k='prova-'+id;if(!CH[k]||!CS[id]||CS[id].v===null)return;setPlay(false);call.id=id;renderTray();drawPins();mostra(k)}};
    v.querySelector('.gc-go').onclick=()=>{const k=aperta;if(!k)return;if(CH[k].prova){finisci();setPlay(true);return}chiudi();vista=k;setTimeout(()=>CH[k].apri(),250);setTimeout(allontana,1200)};
    v.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();e.preventDefault()}});
    setInterval(()=>{const k=pending&&CH[pending.key]?pending.key:null;
      if(!k){vista=null;dal=0;if(aperta&&!CH[aperta].prova){chiudi();allontana()}return}
      if(aperta||vista===k||document.body.classList.contains('g-in-miss'))return;
      if(!libero()){dal=0;return}
      if(!dal){dal=performance.now();return}
      if(performance.now()-dal>900)mostra(k)},150);
    /* clic sul personaggio che chiama (pin o scheda): si apre la finestra, non la missione direttamente */
    const oc=onCharClick;onCharClick=function(id){const k=pending&&CH[pending.key]?pending.key:null;
      if(k&&CH[k].c===id&&!aperta&&!document.body.classList.contains('g-in-miss')){mostra(k);return}return oc(id)};
    window.CHIAMATA_APERTA=()=>!!aperta;
    /* REGOLA: fondino nero = tempo fermo. Il ciclo della mappa la controlla a ogni fotogramma */
    window.FERMO=()=>!!window.__attesaTut||(!!window.NOTIZIE&&(NOTIZIE.attesa()||(tNow>T1-.09&&NOTIZIE.attive())))||!!document.querySelector('.g-tut.on,.g-info-velo.on,.g-chiama.on,.g-velo:not(.out),.inv.on,.g-scen.on,.g-mis.on,.g-dev.on,.g-fine.on');
    /* niente altri box mentre c'è una finestra che chiede attenzione */
    window.QUIETO=()=>!!aperta||document.body.matches('.g-scelta,.g-storia')||!!document.querySelector('.g-tut.on,.g-fine.on');
  }
  /* notizia aperta (data-nf): sulla scheda alzata funziona solo il tasto inventario, il resto della scheda non apre niente */
  ['click','pointerdown'].forEach(t=>document.addEventListener(t,e=>{if(!document.body.dataset.nf)return;const c=e.target.closest&&e.target.closest('#tray .gcard');if(c&&!e.target.closest('.fc-inv')){e.stopPropagation();e.preventDefault()}},true));
  // ===== TUTORIAL: nei primi istanti della partita lo schermo si scurisce e si illuminano, uno alla volta, gli elementi principali.
  //   La freccia passa al prossimo; Invio salta tutto (senza scriverlo). Il tempo resta fermo al 2000 finché il tutorial non è finito.
  {
    /* edificio da mostrare: il primo cliccabile che ha una scheda */
    const EDI=()=>['stazione','lombardia','unicredit','piazza','stecca'].find(id=>INFO[id]&&anchorOf(id));
    const SCEN=()=>document.querySelector('.g-scen'),chiudiScen=()=>{const x=document.querySelector('.g-scen.on .x');if(x)x.click()};
    /* missioni: appena una si apre, tutte le sue immagini (stanze, tavolo, foto del video) si decodificano in sottofondo, così le scene dopo si aprono senza scatti */
    addEventListener('load',()=>document.querySelectorAll('.g-mis').forEach(m=>new MutationObserver(()=>{if(!m.classList.contains('on')||m._dec)return;m._dec=1;
      m.querySelectorAll('img').forEach((i,n)=>{i.decoding='async';setTimeout(()=>{if(i.decode)i.decode().catch(()=>{})},n*40)});/* anche le immagini dentro gli svg (il tavolo) */new Set([...m.querySelectorAll('image')].map(i=>i.getAttribute('href'))).forEach(h=>{const i=new Image();i.src=h;i.decode().catch(()=>{});(m._tieni=m._tieni||[]).push(i)})}).observe(m,{attributes:true,attributeFilter:['class']})));
    /* fumetto di presentazione di Paolo (come quello degli altri personaggi), sopra la sua scheda durante il passo "I personaggi". TESTO SEGNAPOSTO */
    const FUM_PAOLO='Faccio il fabbro. Mi trovi alla Stecca degli artigiani, dove ho il mio laboratorio da più di vent’anni.';
    let fumP=null,tFum=0;const fumPaolo=on=>{if(fumP){const f=fumP;fumP=null;f.classList.add('out');setTimeout(()=>f.remove(),350)}if(!on)return;
      const b=fumP=document.createElement('div');b.className='g-fum tut';b.setAttribute('role','status');b.innerHTML=`<span class="gf-tag">Ciao, sono Paolo</span><p>${FUM_PAOLO.replace(/\s+(\S+)$/,'\u00a0$1')}</p><span class="gf-pt" aria-hidden="true"></span>`;document.body.append(b);
      const posa=()=>{if(fumP!==b)return;const g=document.querySelector('#tray .gcard[data-c="oper"]');if(g){const z=parseFloat(getComputedStyle(b).zoom)||1,q=g.getBoundingClientRect(),cx=(q.left+q.width/2)/z,W=innerWidth/z,l=Math.max(60,Math.min(W-60-b.offsetWidth,cx-b.offsetWidth/2));b.style.left=l+'px';b.style.setProperty('--px',cx-l+'px')}requestAnimationFrame(posa)};posa()};
    /* prima parte all'inizio della partita; seconda parte (scenario e raccolta delle fonti) verso il 2005, quando non c'è altro sullo schermo */
    const PASSI_A=[
      {n:'Mappa',t:'Benvenuto a Porta Nuova',x:'Come indica anche il suo nome, questa zona di Milano tra il 2000 e il 2026 è stata ricostruita totalmente fino ad assumere un nuovo volto. Esplora la mappa e monitora i cambiamenti, puoi spostarti liberamente per scoprire i diversi luoghi e i loro abitanti.'},
      {sel:'.timeline #clock,.timeline .tl-panel',pad:8,n:'Linea del tempo',t:'Il passare degli anni',x:'La storia scorre autonomamente e percorre tutte le tappe principali del cambiamento. Se vuoi soffermarti su un dettaglio puoi mettere in pausa con il tasto a sinistra.<br>Se invece vuoi rivedere qualcosa puoi riportarla indietro (Attenzione, puoi riportarla avanti solo fino a dove eri arrivato, niente spoiler sul futuro!)'},
      {sel:'#tray .gcard:not(.off),.g-fum.tut:not(.out)',pad:6,alza:true,attesa:520,n:'Personaggi',t:'Vivi le vite degli abitanti',x:'Incontra i protagonisti della storia che abitano il quartiere. Ognuno di loro ha una scheda che ti mostra il loro stato di benessere, tutte le volte che prenderai una scelta o interagirai con un elemento, le barre diventeranno rosse e cambieranno. Attenzione: ci saranno dei momenti in cui chiederanno il tuo aiuto. Sblocca tutti i personaggi e scopri la loro storia.',entra:()=>{clearTimeout(tFum);tFum=setTimeout(()=>fumPaolo(true),1150)},esci:()=>{clearTimeout(tFum);fumPaolo(false)}},   /* ordine: sale la scheda, il riquadro la evidenzia, poi entra il fumetto */
      {sel:'#tray .gcard:not(.off) .fc-inv',pad:10,alza:true,n:'Inventario',t:'Tutto ciò che incontri è reale',x:'Durante tutta l’esperienza, sarai chiamato a interagire con documenti, articoli, fotografie, ecc… Ognuno di questi verrà conservato all’interno dell’inventario di ogni personaggio, nella sua forma originale. Clicca sul bottone per consultarli più approfonditamente.'},
      {sel:'.fbox.cronaca',pad:8,padB:26,n:'Cronaca',t:'Rimani sempre aggiornato',x:'Rimanere sempre informato sui cambiamenti per noi è importante, per questo, con lo scorrere del tempo, delle notizie di cronaca appariranno sulla mappa. Anche queste verranno automaticamente inserite nell’inventario. Alcune richiederanno da parte tua una scelta, scegli con cura!',
        entra:()=>{const id=EDI();if(id)fboxDemo(id,'Il Corriere','Notizie dal quartiere','Qui compaiono le notizie di cronaca sui luoghi di Porta Nuova.')},esci:()=>document.querySelectorAll('.fbox.cronaca').forEach(e=>e.remove())},
      {n:'Ora tocca a te',t:'Sei pronto!',x:'Non abbiamo più nulla da insegnarti, ora mettiti alla prova e inizia il gioco. Buona fortuna!'}];
    const PASSI_B=[
      {sel:'.g-menu.on .gm-in',pad:10,lato:'sx',n:'Segnaposto del personaggio',t:'Un posto sulla mappa',x:'Ogni personaggio è legato a un luogo chiave di Porta Nuova, lo potrai trovare sempre lì o nei dintorni. Cliccando sul loro segnaposto avrai la possibilità di esplorare più da vicino lo scenario in cui si trovano e magari scoprire qualcosa di nuovo.',
        entra:()=>{if(window.PINMENU&&!PINMENU.id())PINMENU.apri('oper')},esci:()=>window.PINMENU&&PINMENU.chiudi()},
      {sel:'.g-scen.on .st>.fig',pad:24,n:'Scenario',t:'Esplora più nel dettaglio',x:'All’interno di ogni luogo puoi muovere il tuo personaggio liberamente cliccando sul terreno (o usando le freccette). Ricorda di esplorare gli scenari più volte, cambieranno in base all’anno in cui ti trovi e potrebbero fornirti nuove informazioni ogni volta.',
        entra:()=>{if(window.openScenario&&!document.querySelector('.g-scen.on'))openScenario('oper')}},
      {sel:'.g-scen.on .ogg.g2',pad:16,n:'Raccolta delle fonti',t:'Investiga autonomamente',x:'Negli scenari troverai elementi che avvicinandoti e toccandoli potrai raccogliere. Scopri tutte le informazioni per avere il quadro completo della situazione e ricorda che tutto ciò con cui interagisci potrebbe cambiare lo stato del tuo personaggio.',
        entra:()=>{if(window.openScenario&&!document.querySelector('.g-scen.on'))openScenario('oper');const o=document.querySelector('.g-scen .ogg.g2');if(o){o.hidden=false;o.classList.remove('preso','subito')}}}];   /* finito il tutorial si resta nello scenario, libero di esplorarlo */
    let PASSI=PASSI_A;
    const el=document.createElement('div');el.className='g-tut';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','Tutorial');
    el.innerHTML=`<span class="gt-buco"></span><div class="gt-box"><span class="gt-sh"></span><div class="gt-in"><span class="gt-n"></span><h3></h3><p></p>
      <button class="gt-go" type="button" aria-label="Avanti"><img src="immagini/gioco/missione-paolo/avanti.svg" alt=""></button></div></div>`;
    document.body.append(el);
    const buco=el.querySelector('.gt-buco'),box=el.querySelector('.gt-box');let i=-1,attivo=false,giro=0,alzata=null;
    const metti=()=>{if(!attivo)return;const P=PASSI[i],t=P.sel&&document.querySelector(P.sel),W=innerWidth,H=innerHeight,k=Math.max(.7,innerWidth/1920);
      let r=null;if(t){/* più elementi (scheda di Paolo + il suo fumetto): il riquadro acceso li comprende tutti */const qs=[...document.querySelectorAll(P.sel)].map(e=>e.getBoundingClientRect()).filter(q=>q.width&&q.height);
        if(qs.length){const pd=(P.pad||12),L=Math.min(...qs.map(q=>q.left)),T=Math.min(...qs.map(q=>q.top)),R=Math.max(...qs.map(q=>q.right)),B=Math.max(...qs.map(q=>q.bottom));r={l:L-pd,t:T-pd,w:R-L+pd*2,h:B-T+pd+(P.padB||pd)}}}
      if(P.attesa&&performance.now()-dalPasso<P.attesa){giro=requestAnimationFrame(metti);return}   /* scheda che sale e fumetto che entra: il riquadro aspetta che siano fermi, poi ci va con un solo movimento */
      if(r){Object.assign(buco.style,{left:r.l+'px',top:r.t+'px',width:r.w+'px',height:r.h+'px'});buco.classList.remove('zero')}
      else{Object.assign(buco.style,{left:W/2+'px',top:H/2+'px',width:'0px',height:'0px'});buco.classList.add('zero')}
      const br=box.getBoundingClientRect(),bw=br.width,bh=br.height;let x,y;
      if(!r){x=(W-bw)/2;y=(H-bh)/2}
      else{const giu=r.t+r.h/2<H/2;x=Math.min(W-bw-24,Math.max(24,r.l+(r.w<bw?r.w+28:r.w/2-bw/2)));if(r.w<bw&&x<r.l+r.w)x=Math.min(W-bw-24,Math.max(24,r.l+r.w/2-bw/2));y=giu?r.t+r.h+22:r.t-22-bh;if(r.w<bw&&r.l+r.w+28+bw<W){x=r.l+r.w+28;y=Math.min(H-bh-16,Math.max(16,r.t+r.h/2-bh/2))}if(P.lato==='sx'&&r.l-28-bw>=16){x=r.l-28-bw;y=r.t+r.h/2-bh/2}if(y<16)y=16;if(y+bh>H-16)y=H-bh-16}   /* lato sx: il box sta a sinistra dell'elemento. Sotto se l'elemento è in alto, sopra se è in basso; accanto se è piccolo */
      box.style.left=x/k+'px';box.style.top=y/k+'px';
      giro=requestAnimationFrame(metti)};
    const esci=()=>{const P=PASSI[i];if(P&&P.esci)try{P.esci()}catch(e){console.error(e)}};
    const vai=n=>{if(alzata){alzata.classList.remove('tut-su');alzata=null}
      if(i>=0&&n!==i)esci();   /* ogni passo rimette a posto quello che ha aperto (scheda edificio, notizia, scenario) */
      if(n>=PASSI.length){fine();return}i=n;dalPasso=performance.now();const P=PASSI[i];if(P.entra)try{P.entra()}catch(e){console.error(e)}
      if(P.alza){const g=document.querySelector('#tray .gcard:not(.off)');if(g){g.classList.add('tut-su');alzata=g}}
      el.querySelector('.gt-n').textContent=`${P.n} ${i+1}/${PASSI.length}`;el.querySelector('h3').textContent=P.t;el.querySelector('p').innerHTML=NB(P.x);   /* etichetta come nel Figma: «Personaggi 3/9» */
      el.querySelector('.gt-go').setAttribute('aria-label',i===PASSI.length-1?(PASSI===PASSI_A?'Inizia':'Continua'):'Avanti');
      box.classList.remove('entra');void box.offsetWidth;box.classList.add('entra');
      setTimeout(()=>el.querySelector('.gt-go').focus({preventScroll:true}),80)};
    let eraPlay=false;
    /* entrata: riquadro e box si mettono subito al loro posto (senza scivolare dall'ultima posizione), poi il velo sfuma dentro */
    const accendi=()=>{el.classList.add('fermo','primo');vai(0);metti();requestAnimationFrame(()=>requestAnimationFrame(()=>{el.classList.add('on');document.body.classList.remove('g-attesa');setTimeout(()=>el.classList.remove('fermo'),900);setTimeout(()=>el.classList.remove('primo'),1600)}))};   /* il velo sfuma piano, poi il box sale */
    const fine=()=>{if(!attivo)return;esci();const resta=PASSI===PASSI_B;if(!resta&&document.querySelector('.g-scen.on'))chiudiScen();if(resta)window.SCEN_RIPARTI=true;attivo=false;cancelAnimationFrame(giro);el.classList.remove('on');document.body.classList.remove('g-tut-on');
      if(alzata){alzata.classList.remove('tut-su');alzata=null}
      setTimeout(()=>{if(!pending&&!ended&&!playing&&!document.querySelector('.g-scen.on'))setPlay(true)},350)};
    const parti=()=>{window.__attesaTut=false;const sblocca=()=>document.body.classList.remove('g-attesa');if(attivo||window.__tutFatto){sblocca();return}window.__tutFatto=true;
      if(document.querySelector('.g-mis.on,.g-scen.on,.inv.on,.g-dev.on')){sblocca();return}
      PASSI=PASSI_A;attivo=true;i=-1;setPlay(false);   /* fondino nero = tempo fermo: si parte dal 2000 quando il tutorial è finito */document.body.classList.add('g-tut-on');
      processEvents(true);renderMap(true);renderTray();drawPins();   /* Paolo è già in scena: il tutorial mostra la sua scheda e il suo segnaposto */
      accendi()};
    /* seconda parte: dal 2005, appena la mappa è libera (niente notizie, chiamate, finestre aperte) */
    const T_B=ym('2005-01');
    const parti2=()=>{if(attivo||window.__tut2Fatto)return;window.__tut2Fatto=true;PASSI=PASSI_B;attivo=true;i=-1;setPlay(false);document.body.classList.add('g-tut-on');accendi()};
    setInterval(()=>{if(attivo||window.__tut2Fatto||!window.__tutFatto||typeof tNow==='undefined'||tNow<T_B||!playing||pending||ended)return;
      if(sceneOpen||expanded||(window.QUIETO&&QUIETO())||(window.NOTIZIE&&NOTIZIE.attive())||document.querySelector('.g-mis.on,.g-scen.on,.inv.on,.g-dev.on,.g-info-velo.on,.g-chiama.on,.g-velo:not(.out),.g-menu.on,.g-fum:not(.out),.fbox:not(.out)'))return;
      parti2()},400);
    window.TUTORIAL={parti,parti2,fine,attivo:()=>attivo};
    el.querySelector('.gt-go').onclick=()=>vai(i+1);
    let dalPasso=0;el.addEventListener('click',e=>{e.stopPropagation();if(attivo&&!e.target.closest('.gt-go')&&performance.now()-dalPasso>400)vai(i+1)});   /* si va avanti cliccando ovunque */
    addEventListener('keydown',e=>{if(!attivo)return;if(e.key==='Enter'){e.preventDefault();e.stopImmediatePropagation();fine()}
      else if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation()}
      else if(e.key==='ArrowRight'||e.key===' '){e.preventDefault();e.stopImmediatePropagation();vai(i+1)}},true);
    /* parte poco dopo l'inizio della partita (dall'intro o arrivando dal sito) */
    const go=document.querySelector('.g-intro .go');
    if(go){const oc=go.onclick;go.onclick=function(...a){const r=oc&&oc.apply(this,a);window.__attesaTut=!window.__tutFatto;if(window.__attesaTut)document.body.classList.add('g-attesa');setTimeout(parti,1800);return r}}   /* finché non parte il tutorial non si clicca niente */
  }
  // ===== BOX SULLA MAPPA SENZA SOVRAPPOSIZIONI: cronaca, notizie, dati, annunci delle missioni e scelta non si coprono mai;
  //   chi arriva dopo si sposta sopra (o sotto, se sopra non c'è spazio) di quelli già presenti. La scelta e gli annunci non si spostano.
  {
    const prio=e=>e.classList.contains('scelta')?3:e.classList.contains('miss-ann')?2:0,PAD=14,TOP=130;
    const sopra=(a,b)=>a.left<b.right+PAD&&a.right>b.left-PAD&&a.top<b.bottom+PAD&&a.bottom>b.top-PAD;
    const libera=()=>{const els=[...newsLayer.children].filter(e=>!e.classList.contains('g-velo')&&!e.classList.contains('out')&&e.offsetWidth);
      els.forEach(e=>{if(e._dy){e.style.marginTop='';e._dy=0}});   /* il margine si divide per lo zoom del box */
      const ord=els.map((e,i)=>[e,i]).sort((a,b)=>prio(b[0])-prio(a[0])||a[1]-b[1]).map(x=>x[0]),fermi=[];
      ord.forEach(e=>{const r0=e.getBoundingClientRect();let dy=0;
        for(let k=0;k<10;k++){const r={left:r0.left,right:r0.right,top:r0.top+dy,bottom:r0.bottom+dy},h=fermi.find(f=>sopra(r,f));if(!h)break;
          const su=h.top-PAD-r0.height-r0.top;dy=r0.top+su>=TOP?su:h.bottom+PAD-r0.top}
        if(dy){e.style.marginTop=dy/(parseFloat(getComputedStyle(e).zoom)||1)+'px';e._dy=dy}fermi.push({left:r0.left,right:r0.right,top:r0.top+dy,bottom:r0.bottom+dy})})};
    let rq=0;const presto=()=>{cancelAnimationFrame(rq);rq=requestAnimationFrame(libera)};
    new MutationObserver(()=>{presto();setTimeout(presto,450)}).observe(newsLayer,{childList:true});
    setInterval(()=>{if(newsLayer.childElementCount)libera()},600);   /* gli annunci seguono la mappa: si ricontrolla spesso */
  }
  // ===== MENU DI PROVA (tasto Canc / Backspace): si salta allo sblocco o alla missione di ogni personaggio senza far scorrere tutta la timeline
  {
    const d=document.createElement('div');d.className='g-dev';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-label','Menu di prova: vai a un momento');
    /* t = data, p/n = missioni di Paolo e di Nicola già fatte, nic/gio = fumetto di Nicola e di Giovanna già visto, alza = chi si sblocca con il fumetto, prova = finestra d'ingresso di una missione non pronta */
    const VAI={'s-oper':{t:'2000-01'},'m-oper':{t:'2007-04'},'s-fam':{t:'2007-04',p:1,alza:'fam'},scelta:{t:'2011-10',p:1},'m-fam':{t:'2012-12',p:1,prova:'fam'},
      's-comm':{t:'2013-01',p:1},'m-comm':{t:'2018-12',p:1,nic:1},'s-sing':{t:'2018-12',p:1,n:1,nic:1,alza:'sing'},'m-sing':{t:'2023-06',p:1,n:1,nic:1,gio:1,prova:'sing'},
      's-asso':{t:'2023-06',p:1,n:1,nic:1},'m-asso':{t:'2025-06',p:1,n:1,nic:1,gio:1}};
    const btn=(v,n,q)=>`<button type="button" data-v="${v}">${n}<small>${q}</small></button>`;
    d.innerHTML=`<div class="in"><span class="t">Menu di prova</span><h2>Vai a un momento</h2><div class="gr">`
      +[['oper','Paolo','Stecca','inizio, gen 2000','apr 2007'],['fam','Luca','Gae Aulenti','apr 2007','dic 2012'],['comm','Nicola','Bosco Verticale','gen 2013','dic 2018'],['sing','Silvia','Corso Como','dic 2018','giu 2023'],['asso','Giovanna','Condominio','giu 2023','giu 2025']]
        .map(([id,n,l,a,b])=>`<span class="chi"><b>${n}</b>${l}</span>${btn('s-'+id,'Sblocco',a)}${btn('m-'+id,'Missione',b+(VAI['m-'+id].prova?' · solo ingresso':''))}`).join('')
      +`<span class="chi"><b>Altro</b></span>${btn('fine','Fine','dic 2026')}</div>
      <button type="button" class="chiudi-dev" data-v="x">Chiudi (Esc)</button></div>`;
    document.body.append(d);
    const w=ms=>new Promise(r=>setTimeout(r,ms));
    const chiudiM=()=>d.classList.remove('on');
    const apriM=()=>{if(document.querySelector('.g-mis.on'))return;d.classList.add('on');setTimeout(()=>d.querySelector('button').focus({preventScroll:true}),50)};
    const vai=async v=>{chiudiM();window.__tutFatto=true;window.__attesaTut=false;document.body.classList.remove('g-attesa');if(window.TUTORIAL&&TUTORIAL.attivo())TUTORIAL.fine();
      if(!started){const go=document.querySelector('.g-intro .go');if(go)go.click();await w(900)}
      const inv=document.querySelector('.inv.on .inv-x');if(inv)inv.click();const sc=document.querySelector('.g-scen.on .x');if(sc)sc.click();
      setPlay(false);pending=null;try{call.id=null}catch(_){}
      const V=VAI[v]||{};if(V.t&&V.t>"2004-12")window.__tut2Fatto=true;if(window.CHIAMATA)CHIAMATA.chiudi();MISS.salta(v,!!V.nic||v==='fine',!!V.gio||v==='fine');
      if(window.SCELTA)SCELTA.annulla();if(window.NOTIZIE)NOTIZIE.svuota();
      MISS.done=v==='fine'||!!V.p;if(window.M3)M3.done=v==='fine'||!!V.n;MISS.tutte(MISS.done);if(window.M3&&M3.tutte)M3.tutte(M3.done);   /* le missioni saltate contano come fatte: le loro fonti sono già raccolte */
      if(window.M5){M5.done=v==='fine';if(CS.asso)delete CS.asso._mx}
      if(V.t&&window.SCELTA)CITY.forEach(c=>{if(ym(c[0])>=ym(V.t)-1e-6)delete SCELTA.fatte[c[3].k]});   /* le scelte da lì in avanti si rifanno */
      if(v==='fine'){if(ended)hideEnding();setTime(T1-1/12);await w(60);setTime(T1);try{updateLock();renderTray();drawPins()}catch(_){}return}   /* la schermata si apre da sola quando il tempo finisce */
      if(v==='s-oper'){setTime(T0);try{updateLock();renderTray();drawPins()}catch(_){}setPlay(true);return}
      setTime(ym(V.t)-1/12);await w(60);if(v==='scelta'){setPlay(true);return}setTime(ym(V.t));try{updateLock();renderTray();drawPins()}catch(_){}
      if(v[0]==='s'){if(V.alza)MISS.alza([V.alza]);setPlay(true);return}   /* sblocco: fumetto del personaggio, poi il tempo riparte */
      await w(500);
      if(V.prova){CHIAMATA.prova(V.prova);return}
      const c=v.slice(2);if(pending&&pending.c===c)onCharClick(c)};
    d.addEventListener('click',e=>{const b=e.target.closest('button');if(!b){if(e.target===d)chiudiM();return}if(b.dataset.v==='x')chiudiM();else vai(b.dataset.v)});
    addEventListener('keydown',e=>{const t=e.target;if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)))return;
      if(e.key==='Delete'||e.key==='Backspace'){e.preventDefault();d.classList.contains('on')?chiudiM():apriM()}
      else if(e.key==='Escape'&&d.classList.contains('on')){e.stopPropagation();chiudiM()}},true);
  }
  // ===== SCELTE (Figma: componenti / MAPPA GIOCO - scelta): le notizie con priorità 3 del foglio. La timeline si ferma, la mappa si scurisce e si risponde.
  //   Gli effetti [stress, denaro, socialità] stanno in sorgenti/notizie/notizie-cura.json ("fx") e si riapplicano se si torna indietro e si riparte.
  {
    const SC=window.SCELTA={fatte:{},su:null,attesa:new Set(),annulla:()=>{}};
    /* Effetti delle notizie: priorità 1 = fx[id] [stress, denaro, socialità], per tutti; priorità 3 = fx[id] [se sì, se no], solo dopo la risposta.
       Sono uno strato sopra i valori degli eventi: prima di ogni calcolo si toglie e dopo si rimette, così avanti, indietro e saltando il risultato è sempre lo stesso.
       Da settembre 2026 le barre vanno ai valori finali fissi del personaggio (FINAL in mappa.html): da lì contano solo le notizie successive. */
    const AR=['st','m','so'],FINE=ym('2026-09')-1e-6,cento=x=>Math.max(0,Math.min(100,x));
    const togli=()=>{for(const id in CS){const s=CS[id];if(!s._e)continue;AR.forEach((k,i)=>s[k]=s._e.b[i]+(s[k]-s._e.v[i]));delete s._e}};
    const metti=()=>{CITY.forEach(([d,,,n])=>{const t=ym(d);if(!n.fx||tNow<t-1e-6||SC.attesa.has(n.k)||(tNow>=FINE&&t<FINE))return;const r=SC.fatte[n.k];if(n.pri===3&&!r)return;
      for(const id in n.fx){const s=CS[id];if(!s||s.v===null)continue;const e=n.pri===3?n.fx[id][r==='si'?0:1]:n.fx[id];s._e=s._e||{b:AR.map(k=>s[k])};AR.forEach((k,i)=>s[k]=cento(s[k]+e[i]))}});
      for(const id in CS){const s=CS[id];if(s._e)s._e.v=AR.map(k=>s[k])}};
    const pe=processEvents;processEvents=function(live){togli();pe(live);metti()};
    SC.arrivata=(k,chi)=>{if(!SC.attesa.delete(k))return;togli();metti();window.INSIEME=chi||null;renderTray();window.INSIEME=null};
    const sp=setPlay;setPlay=function(p){if(p&&SC.su)return;sp(p)};   /* durante la scelta la timeline resta ferma */
    /* e non si trascina: prima si risponde (altrimenti la domanda restava aperta mentre la partita andava avanti) */
    {const tk=document.getElementById('track'),blocca=e=>{if(!SC.su)return;if(e.type==='keydown'&&!/Arrow|Page/.test(e.key))return;e.preventDefault();e.stopImmediatePropagation();try{flashLock()}catch(_){}};
      if(tk){tk.addEventListener('pointerdown',blocca,true);tk.addEventListener('keydown',blocca,true)}}
    const chiudi=()=>{const a=SC.su;SC.su=null;document.body.classList.remove('g-scelta');delete document.body.dataset.nf;
      if(a)a.forEach(e=>{e.classList.add('out');setTimeout(()=>e.remove(),450)})};
    SC.apri=(it,fine)=>{const n=it.n,chi=NOTIZIE.zona(n).join(' ');
      SC.annulla=()=>{if(!SC.su)return;chiudi();fine()};
      const scegli=r=>{SC.fatte[n.k]=r;chiudi();fine();
        /* dopo la risposta la scheda resta su finché le barre hanno finito di muoversi, poi scende */
        if(chi){const B=document.body;B.dataset.su=chi;clearTimeout(SC.giu);SC.giu=setTimeout(()=>{delete B.dataset.su},BARRE.DUR+BARRE.HOLD-600)}
        try{setTime(tNow);renderTray();drawPins()}catch(e){console.error('scelta',e)}if(!pending&&!ended)setPlay(true)};   /* anche se qualcosa va storto nel ridisegno, la timeline riparte */
      const v=document.createElement('div');v.className='g-velo';
      const b=document.createElement('div');b.className='fbox scelta';b.setAttribute('role','dialog');b.setAttribute('aria-label','Scelta: '+n.t);
      b.innerHTML=fbHTML('scelta','Scelta',n.t,n.br,`<div class="fb-sc"><button type="button" class="si" data-r="si">${n.sc[0]}</button><button type="button" data-r="no">${n.sc[1]}</button></div>`);
      b.addEventListener('click',e=>{e.stopPropagation();const r=e.target.closest('[data-r]');if(r&&SC.su)scegli(r.dataset.r)});
      v.addEventListener('click',e=>e.stopPropagation());
      SC.su=[v,b];sp(false);document.body.classList.add('g-scelta');if(chi)document.body.dataset.nf=chi;newsLayer.prepend(v);newsLayer.append(b);
      NOTIZIE.porta(it.b);fboxSegui(b,fboxXY(it.b));
      setTimeout(()=>{const f=b.querySelector('button');if(f&&b.isConnected)f.focus({preventScroll:true})},450)};
  }
  // ===== MOVIMENTO (GSAP, con le idee di ReactBits: testo che compare parola per parola, contatore che scorre, tasti magnetici;
  //   scorrimento morbido come Lenis dentro i pannelli). Con "riduci movimento" del sistema non parte niente di tutto questo.
  (function(){
    if(!window.gsap||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    const E='power3.out',split=(el,type)=>window.SplitText?SplitText.create(el,{type}):null;
    const quando=(el,cls,fn)=>{if(!el)return;let era=el.classList.contains(cls);new MutationObserver(()=>{const ora=el.classList.contains(cls);if(ora&&!era)fn();era=ora}).observe(el,{attributes:true,attributeFilter:['class']})};
    // intro: animata solo con il CSS (niente SplitText: il titolo perdeva gli spazi e il tasto restava nascosto)
    // missione
    document.querySelectorAll('.g-mis').forEach(mis=>{mis.classList.add('gs');
      mis.querySelectorAll('.sc').forEach(sc=>quando(sc,'on',()=>{
        if(sc.classList.contains('torna'))return;   /* scena già vista: si ritrova com'era, senza spinta della camera */
        const st=sc.querySelector('.st');if(st)gsap.fromTo(st,{'--z':1.07},{'--z':1,duration:1.8,ease:'expo.out'});   /* spinta della camera */   /* scena già vista: si ritrova com'era */
        const ui=[...sc.querySelectorAll('.ui>.date,.ui>.box,.ui>.cnt,.ui>.av')];if(ui.length)gsap.from(ui,{y:24,autoAlpha:0,duration:.45,ease:E,stagger:.08,delay:.15,clearProps:'transform,opacity,visibility'});
        const mi=[...sc.querySelectorAll('.mi:not(.fatto)')];if(mi.length)gsap.from(mi,{autoAlpha:0,duration:.32,ease:'power2.out',stagger:.1,delay:.35,clearProps:'opacity,visibility'});   /* fissi: compaiono solo in dissolvenza */
        const fg=[...sc.querySelectorAll('.w>.fg,.st>.fg,.gioc:not(.via):not(.pao-b)>.fg,.per3:not(.via)>.fg')];if(fg.length)gsap.from(fg,{y:30,autoAlpha:0,duration:.55,ease:E,stagger:.1,delay:.15,clearProps:'opacity,visibility,y'});
        if(sc.classList.contains('rim'))gsap.from(sc.querySelectorAll('.rb'),{autoAlpha:0,duration:.32,ease:'power2.out',stagger:.1,delay:.12,clearProps:'opacity,visibility'})}));
      // dialoghi: la targhetta entra, il testo si accende parola per parola (ReactBits: BlurText)
      const dlg=mis.querySelector('.dlg');let sd=null;
      quando(dlg,'on',()=>{const tx=dlg.querySelector('.tx'),nuovo=tx.innerHTML;if(sd){sd.revert();sd=null;tx.innerHTML=nuovo}sd=split(tx,'words');   // revert rimette il testo del dialogo precedente: si ripristina subito quello nuovo
        gsap.from(dlg.querySelector('.nm'),{x:-30,autoAlpha:0,duration:.38,ease:E,delay:.1,clearProps:'all'});
        if(sd)gsap.from(sd.words,{autoAlpha:0,y:8,filter:'blur(6px)',duration:.32,ease:E,stagger:.025,delay:.12,clearProps:'filter'});
        const bu=dlg.querySelector('.busto');if(bu&&bu.style.display!=='none')gsap.from(bu,{y:60,autoAlpha:0,duration:.5,ease:'expo.out',clearProps:'transform,opacity,visibility'})});
      // contatore: il numero scorre al nuovo valore (ReactBits: Counter)
      mis.querySelectorAll('.cnt b').forEach(b=>{let v=+b.textContent||0,mio=b.textContent,tw=null;   // mio = ultimo valore scritto dall'animazione: quelle modifiche si ignorano
        const scrivi=x=>{mio=String(x);b.textContent=mio};
        new MutationObserver(()=>{if(b.textContent===mio)return;const n=+b.textContent;if(!isFinite(n))return;const o={x:v};v=n;if(tw)tw.kill();scrivi(Math.round(o.x));
          tw=gsap.to(o,{x:n,duration:.8,ease:E,onUpdate:()=>scrivi(Math.round(o.x)),onComplete:()=>scrivi(n)})}).observe(b,{childList:true,characterData:true,subtree:true})});
      // video: le foto entrano una dopo l'altra e poi scivolano piano (effetto Ken Burns), la didascalia sale
      const V=mis.querySelector('.mvid');quando(V,'gira',()=>{const ft=[...V.querySelectorAll('.ft')],tl=gsap.timeline();
        ft.forEach((f,i)=>{const r=parseFloat(getComputedStyle(f).getPropertyValue('--r'))||0;gsap.set(f,{rotation:r});
          tl.fromTo(f,{autoAlpha:0,y:90,scale:1.12,rotation:r-7},{autoAlpha:1,y:0,scale:1,rotation:r,duration:1.4,ease:'expo.out'},.2+i*1.5)
            .to(f,{x:i%2?14:-14,y:-12,scale:1.03,duration:9,ease:'none'},'<1.2')});
        gsap.fromTo(V.querySelector('.vbg'),{scale:1.08},{scale:1,duration:12,ease:'none'})});
      quando(V,'cap-on',()=>{const c=V.querySelector('.cap'),s=split(c,'words');gsap.from(c,{y:20,duration:.45,ease:E,clearProps:'transform'});if(s)gsap.from(s.words,{autoAlpha:0,y:10,stagger:.05,duration:.32,ease:E})});
      // MISSIONE COMPLETATA: la finestra sale, le foto cadono una sull'altra, il contatore 10/10 rimbalza
      const fmw=mis.querySelector('.fmw');quando(fmw,'on',()=>{gsap.timeline().from(fmw.querySelectorAll('.fm3-sh,.fm3-bx'),{y:40,autoAlpha:0,duration:.38,ease:E,clearProps:'all'})
          .from(fmw.querySelectorAll('.fm3-tit,.fm3-tag,.fm3-txt p,.fm3-cnt,.fm3-av'),{y:16,autoAlpha:0,duration:.5,ease:E,stagger:.08,clearProps:'all'},'-=.2')});
      /* niente tasti magnetici: i tasti restano fermi, si anima solo l'hover */
    });
    // scenario passivo: il personaggio entra, il fumetto si apre, gli oggetti rimbalzano
    const sce=document.querySelector('.g-scen');
    quando(sce,'on',()=>{if(!sce.classList.contains('ill'))return;
      gsap.from(sce.querySelectorAll('.st>.fig,.st>.ombra'),{y:40,autoAlpha:0,duration:.55,ease:'expo.out',delay:.12,clearProps:'opacity,visibility'});
      gsap.from(sce.querySelectorAll('.st>.fum'),{scale:.6,autoAlpha:0,transformOrigin:'50% 100%',duration:.4,ease:'back.out(2)',delay:.35,clearProps:'all'});
      const og=sce.querySelectorAll('.ogg:not(.preso)');if(og.length)gsap.from(og,{y:-40,autoAlpha:0,duration:.45,ease:'bounce.out',stagger:.08,delay:.45,clearProps:'all'})});
    // inventario: le linguette scendono una dopo l'altra, il titolo del luogo sale
    const inv=document.querySelector('.inv');
    quando(inv,'on',()=>{gsap.from(inv.querySelectorAll('.inv-tab'),{y:-24,autoAlpha:0,duration:.38,ease:E,stagger:.06,delay:.1,clearProps:'transform,opacity,visibility'});
      gsap.from(inv.querySelectorAll('.inv-head>*'),{y:16,autoAlpha:0,duration:.38,ease:E,stagger:.08,delay:.15,clearProps:'transform,opacity,visibility'})});
    // scheda edificio: le righe compaiono una dopo l'altra
    const gi=document.querySelector('.g-info');
    if(gi)new MutationObserver(()=>{if(gi.classList.contains('on'))gsap.from(gi.querySelectorAll(':scope>h3,:scope>.price,:scope>dl,:scope>p'),{y:12,autoAlpha:0,duration:.32,ease:E,stagger:.06,clearProps:'transform,opacity,visibility'})}).observe(gi,{childList:true});
    // scorrimento morbido con Lenis dentro la griglia dell'inventario e la scheda dell'edificio (stesso tempo di GSAP)
    const morbido=el=>{if(!el||!window.Lenis)return;const l=new Lenis({wrapper:el,content:el,lerp:.12,smoothWheel:true,autoRaf:false});gsap.ticker.add(t=>l.raf(t*1000))};
    morbido(document.querySelector('.inv-grid'));morbido(gi);
  })();
  /* SCHEDE SULLA MAPPA: quando cambiano le barre di un personaggio la sua scheda sale piano, la barra scorre in rosso con +N/−N,
     poi la scheda scende piano. Una scheda alla volta: le altre aspettano in coda */
  {
    /* la scheda non si ricrea quando cambiano solo le barre: si aggiornano i valori sulla stessa scheda (ricrearla faceva scattare
       la salita, e se succedeva mentre scendeva la rialzava e restava bloccata in alto) */
    const nuda=h=>h.replace(/(<span class="fc-sub">)[^<]*/,'$1').replace(/ data-v="[^"]*"/g,'').replace(/<i style="width:[^"]*"><\/i>/g,'<i></i>');
    const disegna=()=>{const tray=tr();if(!tray)return;tray.classList.toggle('calling',!!call.id);
      CHARS.forEach((c,i)=>{const html=cardHTML(c),el=tray.children[i];if(el&&el._h===html)return;
        const t=document.createElement('template');t.innerHTML=html.trim();const n=t.content.firstElementChild;
        if(el&&el._n&&el._n===nuda(html)){const es=el.querySelector('.fc-sub'),ns=n.querySelector('.fc-sub');if(es&&ns)es.textContent=ns.textContent;   /* l'età cambia senza ricreare la scheda */
          n.querySelectorAll('[data-bk]').forEach(nb=>{const ob=el.querySelector(`[data-bk="${nb.dataset.bk}"]`);if(!ob)return;ob.dataset.v=nb.dataset.v;
            const oi=ob.querySelector('i:not(.was)'),ni=nb.querySelector('i');if(oi&&ni&&!ob.dataset.anim)oi.style.width=ni.style.width});el._h=html;return}
        if(el&&el.tagName===n.tagName){   /* stessa scheda, contenuto nuovo: la transizione in corso (sale/scende) non si interrompe */
          const tieni=['tut-su'].filter(k=>el.classList.contains(k));
          [...el.attributes].forEach(x=>{if(!n.hasAttribute(x.name))el.removeAttribute(x.name)});[...n.attributes].forEach(x=>{if(el.getAttribute(x.name)!==x.value)el.setAttribute(x.name,x.value)});
          tieni.forEach(k=>el.classList.add(k));el.innerHTML=n.innerHTML;el._h=html;el._n=nuda(html);return}
        n._h=html;n._n=nuda(html);if(el)el.replaceWith(n);else tray.append(n)})};
    const tr=()=>document.getElementById('tray');
    /* Le schede non si alzano da sole quando cambia una barra: salgono solo con una notizia della loro zona (body[data-nf], priorità 1 e 3), insieme al fondino nero. */
    renderTray=function(){disegna();const t=tr();if(!t)return;
      BARRE.rileva(t,'t').forEach(x=>BARRE.avvia('t',x.bk,x.da,x.a,performance.now()+(window.INSIEME?350:0)));
      BARRE.pittura(t,'t')};
    let anno=0;const rtE=renderTimeline;renderTimeline=function(){rtE();const a=Math.floor(tNow+1e-6);if(a!==anno){anno=a;renderTray()}}}
  renderTray();requestRender();
})();
</script>
"""
game_css = game_css.replace("__FIGMA_CSS__", (root / "sorgenti" / "game-stile.css").read_text(encoding="utf-8") + "\n" + (root / "sorgenti" / "timeline-gioco.css").read_text(encoding="utf-8"))   # timeline: file comune con mappa.html
game_css = game_css.replace("__MISSIONE3__", (root / "sorgenti" / "game-missione-nicola.js").read_text(encoding="utf-8").rstrip("\n"))   # missione del Bosco Verticale
game_css = game_css.replace("__MISSIONE5__", (root / "sorgenti" / "game-missione-giovanna.js").read_text(encoding="utf-8").rstrip("\n"))   # missione di Giovanna (casa)
s = s.replace("<head>", "<head>\n<script>/* suoni: i gesti si ascoltano prima di tutti, perché tutorial e finestre fermano alcuni tasti */window.GESTO={tasto:-1e9,via:null};['pointerdown','keydown'].forEach(t=>addEventListener(t,()=>{if(t==='keydown')GESTO.tasto=performance.now();GESTO.via&&GESTO.via()},{capture:true,passive:true}));</script>", 1)
# cursori disegnati (immagini/gioco/interfaccia/cursore-*.svg) al posto di quelli del sistema, in tutto il gioco
game_css = "<style>:root{--cur-freccia:url(immagini/gioco/interfaccia/cursore-freccia.svg) 1 1,default;--cur-mano:url(immagini/gioco/interfaccia/cursore-mano.svg) 6 1,pointer;--cur-presa:url(immagini/gioco/interfaccia/cursore-presa.svg) 9 9,grab}html,body{cursor:var(--cur-freccia)}:where(button,input,label,a,summary){cursor:var(--cur-freccia)}</style>\n" + game_css
for a_, b_ in (("pointer", "mano"), ("default", "freccia"), ("auto", "freccia"), ("grabbing", "presa"), ("grab", "presa")):
    s, game_css = (re.sub(rf"cursor:{a_}(?![\w-])", f"cursor:var(--cur-{b_})", t) for t in (s, game_css))
s = s.replace(".style.cursor=nm?'pointer':''", ".style.cursor=nm?'var(--cur-mano)':''"); s = re.sub(r"(\.style\.cursor=[^;]{0,60}?)'pointer'", r"\1'var(--cur-mano)'", s)
game_css += '\n<script src="suoni/ricette.js"></script><script src="suoni/mixer.js"></script><script src="suoni/banco.js"></script>\n<script id="game-suoni">\n' + (root / "sorgenti" / "game-suoni.js").read_text(encoding="utf-8") + "</script>\n"   # suoni: si scelgono in suoni/prova.html; mescolatura in suoni/banco.js
i = s.rindex("</body>")
s = s[:i] + game_css + s[i:]

# 4. personaggi: cinque, nell'ordine delle schede (Paolo, Luca, Silvia, Ivan, Giovanna)
#    id interni invariati (eventi e scelte restano collegati): oper = Paolo, fam = Luca, comm = Silvia, sing = Ivan, asso = Giovanna; Fatima (ivy) esce
def rep(a, b, what):
    global s
    if s.count(a) != 1:
        sys.exit(f"build-game: non trovo «{what}» in mappa.html: controlla lo script")
    s = s.replace(a, b)

# 3a. notizie: la cronaca di mappa.html è sostituita dalla scheda MAPPA GIOCO del foglio Google.
#     sorgenti/notizie/aggiorna-notizie.py scarica il foglio (notizie-foglio.json); notizie-cura.json aggiunge testo breve, luogo sulla mappa, data precisa ed effetti delle scelte.
def notizie():
    import json
    qui = os.path.dirname(os.path.abspath(__file__))
    foglio, cura = (json.load(open(f"{qui}/notizie/notizie-{n}.json", encoding="utf-8")) for n in ("foglio", "cura"))
    TEMA = {"STECCA": ("oper", "stecca"), "BOSCO VERTICALE": ("comm", "bosco"), "GAE AULENTI": ("fam", "piazza"), "CORSO COMO": ("sing", "cc"), "CASA": ("asso", "condominio")}
    NOMI = {"paolo": "oper", "luca": "fam", "nicola": "comm", "silvia": "sing", "giovanna": "asso"}
    BARRA = {"stress": 0, "denaro": 1, "socialita": 2}
    def effetti(t):
        """«Paolo: stress +3, socialità -2; Luca: denaro -5» -> {'oper': [3, 0, -2], 'fam': [0, -5, 0]}"""
        fx, t = {}, t.lower().replace("à", "a").replace("−", "-").replace("–", "-")
        for nome, voci in re.findall(r"(paolo|luca|nicola|silvia|giovanna)\s*:([^:]*?)(?=;|\n|$|\b(?:paolo|luca|nicola|silvia|giovanna)\b)", t):
            v = fx.setdefault(NOMI[nome], [0, 0, 0])
            for k, x in re.findall(r"(stress|denaro|socialita)\s*([+-]?\s*\d+)", voci): v[BARRA[k]] += int(x.replace(" ", ""))
        return fx
    def colonna_j(o):
        """Colonna J del foglio. Priorità 1: effetti() e basta. Priorità 3: due righe «Risposta → effetti», la prima è il sì."""
        t = o.get("effetti", "").strip()
        if not t: return None
        if o["pri"] != 3: return dict(fx=effetti(t)) if effetti(t) else None
        r = [re.split(r"\s*(?:→|->)\s*", x, maxsplit=1) for x in t.split("\n") if re.search("→|->", x)]
        if len(r) != 2: return None
        a, b = effetti(r[0][1]), effetti(r[1][1])
        return dict(scelta=[r[0][0].strip(), r[1][0].strip()], fx={k: [a.get(k, [0, 0, 0]), b.get(k, [0, 0, 0])] for k in {**a, **b}})
    righe = []
    for o in foglio:
        c = cura.get(o["id"])
        data = (c or {}).get("data") or o["data"]
        if data < "2000": continue   # la timeline parte dal 2000
        if not c:
            print(f"  attenzione: «{o['tit'][:60]}» (riga {o['riga']}) non è in notizie-cura.json: testo tagliato e luogo generico")
            t = re.sub(r"\s+", " ", o["testo"])
            c = dict(testo=t if len(t) < 150 else t[:140].rsplit(" ", 1)[0] + "…", luogo=TEMA.get((o["tema"] or ["GAE AULENTI"])[0], ("fam", "piazza"))[1])
        if o.get("box"): c = dict(c, testo=re.sub(r"\s+", " ", o["box"]).strip())
        if o.get("effetti") and o["pri"] in (1, 3):
            j = colonna_j(o)
            if j: c = dict(c, **j)
            else: print(f"  attenzione: riga {o['riga']}, colonna J non leggibile: uso gli effetti di notizie-cura.json")
        pulito = lambda t: re.sub(r"[ \t]*\n\s*", " ", t).strip()
        lungo = pulito(o["didascalia"] or o["testo"])
        p = data.split("-")
        n = dict(k=o["id"], t=c.get("titolo") or o["tit"], br=c["testo"], x=lungo, h=(c.get("testata") or o["testata"]) if o["tipo"] == "cronaca" else "Novità",
                 tipo=o["tipo"], pri=o["pri"], chi=[TEMA[t][0] for t in o["tema"] if t in TEMA])
        u = re.search(r"https?://\S+", o["fonte"])
        if u: n["url"] = u[0]
        if len(o["data"]) == 4: n["solo"] = 1
        elif len(p) > 2 and not (p[2] == "01" and o["tipo"] == "novita"): n["g"] = int(p[2])
        if o["pri"] == 3:
            if c.get("scelta"): n.update(sc=c["scelta"], fx=c.get("fx", {}))
            else: n["pri"] = 2
        elif o["pri"] == 1 and c.get("fx"): n["fx"] = c["fx"]
        righe.append((data + ("-00" if len(p) < 3 else ""), ["-".join((p + ["01"])[:2]), n["t"], c["luogo"], n]))
    righe.sort(key=lambda r: r[0])
    return "const CITY=[\n" + ",\n".join(" " + json.dumps(r, ensure_ascii=False).replace("</", "<\\/") for _, r in righe) + "\n];"
s, n_city = re.subn(r"const CITY=\[.*?\n\];", lambda m: notizie(), s, count=1, flags=re.S)
if n_city != 1: sys.exit("build-game: non trovo CITY in mappa.html")
rep("CITY.forEach(([d,txt,b])=>QUEUE.push({t:ym(d),kind:'city',txt,b}));", "CITY.forEach(([d,txt,b,n])=>QUEUE.push({t:ym(d),kind:'city',txt,b,n}));", "notizie nella coda")
rep("feedItems.unshift({kind:'news',t:e.t,txt:e.txt,b:e.b});", "feedItems.unshift({kind:'news',t:e.t,txt:e.txt,b:e.b,n:e.n});", "notizie con i loro dati")

# 3b. timeline: quadratini blu = cronaca, pallini rossi = le cinque missioni, ognuno alla sua data
#     Passato/futuro si decide dalla posizione rispetto alla testina, così i colori restano coerenti con quello che si vede.
rep("""  document.getElementById('tlMarks').innerHTML=QUEUE.map((e,i)=>e.kind==='city'
    ?`<span class="mk city" data-i="${i}" style="left:${pct(e.t)}" title="${fmt(e.t)} · ${e.txt}"></span>`:'').join('');""",
    """  /* quadratini blu = le notizie con priorità 1 del foglio */
  /* i quadratini stanno alla loro data; se toccano un altro segno si scostano quanto basta. Le notizie del 2026 non vanno sotto l'etichetta «2026»:
     si fermano 42 px prima della fine della traccia (PMAX, misurato sulla traccia vera: si ricalcola quando cambia la finestra). Stesso codice in mappa.html (mappa-come-gioco) */
  const W=document.getElementById('track').getBoundingClientRect().width||1000,PMAX=100-42/W*100;
  const ppos=d=>(ym(d)-TL0)/(TL1-TL0)*100,GAP=1.35,fissi=MISS_TL.map(m=>Math.min(PMAX,ppos(m.d)));   /* anche i pallini delle missioni non vanno sotto l'etichetta «2026» */
  const q=CITY.filter(c=>c[3].pri===1).map(c=>({i:QUEUE.findIndex(e=>e.n===c[3]),p:Math.min(PMAX,ppos(c[0]))}));
  for(let g=0;g<200;g++)q.forEach((a,k)=>{fissi.forEach(f=>{if(Math.abs(a.p-f)<GAP-1e-6)a.p=a.p<f||f+GAP>PMAX?f-GAP:f+GAP});q.forEach((b,j)=>{if(j>k&&b.p-a.p<GAP-1e-6){const m=(a.p+b.p)/2;a.p=m-GAP/2;b.p=Math.min(PMAX,m+GAP/2)}})});
  document.getElementById('tlMarks').innerHTML=q.map(o=>`<span class="mk city" data-i="${o.i}" data-p="${o.p.toFixed(3)}" style="left:${o.p.toFixed(3)}%"></span>`).join('')
    +MISS_TL.map((m,k)=>`<span class="mk miss" data-m="${k}" data-p="${fissi[k].toFixed(3)}" style="left:${fissi[k].toFixed(3)}%"></span>`).join('');""", "segni della timeline")
rep("function buildTimeline(){", """/* le cinque missioni (pallini rossi): due giocabili, le altre non ancora disponibili */
const MISS_TL=[{d:'2007-04',t:'Stecca degli artigiani',ok:1},{d:'2012-12',t:'Piazza Gae Aulenti'},{d:'2018-12',t:'Bosco Verticale',ok:1},{d:'2023-06',t:'Corso Como'},{d:'2025-06',t:'Condominio',ok:1}];
/* i segni si ridispongono sulla larghezza vera della traccia: a pagina pronta (la timeline è già nel suo pannello) e quando cambia la finestra */
{const ri=()=>{try{buildTimeline();renderTimeline()}catch(e){}};addEventListener('load',ri);addEventListener('resize',()=>{clearTimeout(ri.t);ri.t=setTimeout(ri,150)})}
function buildTimeline(){""", "missioni sulla timeline")
rep("""  if(m.dataset.h!=null){const x=HL""", """  if(m.dataset.m!=null){const x=MISS_TL[m.dataset.m];t=ym(x.d);html=`<small>${fmt(t)}</small><p>${x.ok?'Missione: '+x.t:'Missione non ancora disponibile'}</p>`}
  else if(m.dataset.h!=null){const x=HL""", "tooltip missioni")
rep("tip.style.top=(e.clientY-r.top)+'px';tip.hidden=false}","tip.style.top=(e.clientY-r.top)+'px';tip.hidden=false;if(window.TIP_LIBERO&&!TIP_LIBERO(e,tip))tip.hidden=true}","nomi dei luoghi lontani dai segnaposto")
rep("""html=`<small>${fmt(t)} · Cronaca</small>`+""", """html=`<small>${fmt(t)}</small>`+""", "tooltip cronaca")
rep("  if(playing&&!scrubbing&&!pending){", "  if(playing&&!scrubbing&&!pending&&!(window.FERMO&&FERMO())){", "fondino nero = tempo fermo")
rep("""document.querySelectorAll('.mk').forEach(m=>{const past=QUEUE[m.dataset.i].t<=tNow+1e-6;""",
    """document.querySelectorAll('.mk').forEach(m=>{const past=m.dataset.p!=null?+m.dataset.p<=(Math.min(TL1,tNow)-TL0)/(TL1-TL0)*100+1e-6:QUEUE[m.dataset.i].t<=tNow+1e-6;""", "passato/futuro timeline")
rep("""  tlTip.innerHTML=html;placeTip(t);tlTip.hidden=false;""",
    """  tlTip.innerHTML=html;placeTip(t);if(m.dataset.p!=null){const f=m.dataset.p/100;tlTip.style.left=m.dataset.p+'%';tlTip.style.transform=`translateX(${f<.15?-10:f>.85?-90:-50}%)`}tlTip.hidden=false;""", "tooltip timeline")

rep("{id:'oper',role:'Operaio',", "{id:'oper',role:'Fabbro',", "ruolo Livio")
rep("{id:'asso',role:'Attivista',", "{id:'asso',role:'Inquilina',", "ruolo Amanda")
# storia di Giovanna, inquilina del condominio (TESTI SEGNAPOSTO: in mappa.html era un'attivista)
for a_, b_ in [("Associazione di quartiere: chiede spazi e servizi dentro il piano di trasformazione.", "Abita nello stesso condominio da una vita. In cortile si conoscono tutti."),
               ("Primo tavolo con le istituzioni. Molte promesse, verbali vaghi.", "Intorno aprono i cantieri. In assemblea si parla di polvere, rumore e crepe nei muri."),
               ("Le opere a scomputo vanno a servizi pensati per i nuovi residenti.", "Le torri sono finite. Il nuovo contratto d’affitto costa più del vecchio."),
               ("Le offrono uno spazio nel parco, in convenzione con il gestore privato.", "Apre il parco, a due passi da casa. Ci va ogni mattina, finché può permettersi di restare."),
               ("Il rinnovo della convenzione arriva con nuove clausole sulla comunicazione.", "Metà degli appartamenti del palazzo è in affitto breve. Sul pianerottolo non conosce più nessuno.")]:
    rep(a_, b_, "storia di Giovanna")
rep("{id:'comm',role:'Fioraia',theme:'gentrificazione',place:'cc',", "{id:'comm',role:'Addetto alle pulizie',theme:'disparità',place:'bosco',", "Nicola al Bosco Verticale (al posto di Silvia)")
rep("const NAMES={comm:'Silvia',oper:'Livio',fam:'Luca',sing:'Ivan',ivy:'Fatima',asso:'Amanda'};",
    "const NAMES={comm:'Nicola',oper:'Paolo',fam:'Luca',sing:'Silvia',ivy:'Fatima',asso:'Giovanna'};", "nomi")
rep("const ETA={comm:51,oper:49,fam:40,sing:17,ivy:16,asso:35};", """/* età di ognuno nell'anno della sua missione: prima è più giovane, dopo è più vecchio */
const ETA={comm:43,oper:42,fam:38,sing:55,ivy:16,asso:64},ANNO_ETA={oper:2007,fam:2012,comm:2018,sing:2023,asso:2025};""", "età")
rep("const subOf=c=>`${c.role}, ${ETA[c.id]} anni`;", "const etaDi=id=>ETA[id]+(ANNO_ETA[id]?Math.floor(Math.max(2000,Math.min(2026.9,tNow))+1e-6)-ANNO_ETA[id]:0);\nconst subOf=c=>`${c.role}, ${etaDi(c.id)} anni`;", "età che segue il tempo")
rep("Di giorno in fabbrica, la sera frequenta i laboratori della Stecca.", "Di giorno in officina, la sera frequenta i laboratori della Stecca.", "testo Paolo")
SILVIA_EV = ["Vive in Corso Como da sempre. Conosce per nome quasi tutti i negozianti della via.",
  "Apre la nuova piazza, a due passi da casa. Più passaggio sotto le finestre, meno facce conosciute.",
  "Il proprietario di casa annuncia un nuovo canone, quasi il doppio.",
  "Sotto casa aprono due locali alla moda. Rumore fino a tardi, e i vecchi vicini si sono trasferiti.",
  "Le offrono una buonuscita per lasciare l’appartamento. Al suo posto vogliono farne affitti brevi."]
NICOLA_EV = [l.split(",'",1)[1].rsplit("'",1)[0] for l in """  ['2004-03',70,'Lavora per un’impresa di pulizie che ha in appalto gli uffici di Porta Nuova. Turni presto al mattino.'],
  ['2012-12',-5,'Apre la nuova piazza: più uffici da pulire, la paga resta la stessa.'],
  ['2015-06',-15,'L’affitto del suo bilocale all’Isola aumenta ancora.'],
  ['2018-04',-15,'L’impresa vince l’appalto delle torri residenziali. Lavora dove non potrebbe mai abitare.'],
  ['2021-03',-20,'Cambia l’appalto: contratto più corto, stessi turni.']]},""".splitlines()]
rep("""  ['2004-03',70,'Ha un negozio di fiori in Corso Como da vent’anni. Clienti di quartiere, conti in ordine.'],
  ['2012-12',-5,'Apre la nuova piazza. Più passaggio, ma il passaggio non entra in negozio.'],
  ['2015-06',-15,'Il proprietario del locale annuncia un nuovo canone, quasi il doppio.'],
  ['2018-04',-15,'Accanto aprono due locali di brunch. I vecchi clienti si sono trasferiti.'],
  ['2021-03',-20,'Le offrono una buonuscita per lasciare il locale. Al suo posto vogliono aprire un concept store.']]},""", """  ['2004-03',70,'Lavora per un’impresa di pulizie che ha in appalto gli uffici di Porta Nuova. Turni presto al mattino.'],
  ['2012-12',-5,'Apre la nuova piazza: più uffici da pulire, la paga resta la stessa.'],
  ['2015-06',-15,'L’affitto del suo bilocale all’Isola aumenta ancora.'],
  ['2018-04',-15,'L’impresa vince l’appalto delle torri residenziali. Lavora dove non potrebbe mai abitare.'],
  ['2021-03',-20,'Cambia l’appalto: contratto più corto, stessi turni.']]},""", "storia di Nicola (segnaposto)")
rep("{id:'sing',role:'Studente',theme:'city marketing',place:'parco',", "{id:'sing',role:'Studente',theme:'disparità di interessi e narrativa',place:'bosco',", "Ivan al Bosco Verticale")
# Silvia (Figma: M3 - Nuovo Personaggio) è il quarto personaggio del gioco: prende l'id 'sing'. Nel sito quell'id resta Ivan (vedi "gioco → sito" più sotto)
a_ = s.index("{id:'sing',role:'Studente'"); b_ = s.index("{id:'comm',", a_)
IVAN = s[a_:b_]
SILVIA = ("{id:'sing',role:'Residente',theme:'gentrificazione',place:'cc',ev:[\n"
          + ",\n".join(f"  ['{d}',{v},'{t}']" for (d, v), t in zip([('2004-03', 70), ('2012-12', -5), ('2015-06', -15), ('2018-04', -15), ('2021-03', -20)], SILVIA_EV)) + "]},\n ")
s = s.replace(IVAN, SILVIA)
SING_X = (" sing:[[25,60,50],[10,-25,10],[20,-5,-30],[30,-15,-10],[10,-10,0]],", " sing:[[20,65,75],[8,-5,-5],[15,-15,-5],[10,-12,-15],[8,-8,-8]],")   # a dicembre 2018, dopo i primi quattro eventi e le notizie: intorno a Stress 60, Denaro 30, Socialità 45 come nella scheda Figma
rep(SING_X[0], SING_X[1], "barre di Silvia")
# barre equilibrate: si parte a metà strada, ogni evento sposta al massimo 20 punti, nessuno tocca 0 o 100 prima della situazione finale (settembre 2026, tutti al limite)
rep(" comm:[[30,65,80],[10,-5,-5],[25,-20,-5],[10,-15,-25],[15,-20,-20]],", " comm:[[30,60,70],[5,-3,-3],[12,-10,-5],[8,-8,-10],[12,-10,-10]],", "barre di Nicola")
rep(" oper:[[35,45,85],[25,-5,-35],[5,0,-10],[-5,0,5],[-10,-10,-15]],", " oper:[[30,50,75],[20,-8,-20],[8,-2,-8],[-6,0,8],[10,-8,-10]],", "barre di Paolo")
rep(" fam:[[40,55,55],[-10,0,15],[10,0,-10],[30,-25,-20]],", " fam:[[35,55,55],[-6,0,10],[8,0,-8],[18,-15,-12]],", "barre di Luca")
rep(" asso:[[35,30,75],[10,0,0],[15,-5,-10],[-5,10,5],[15,-5,-10]],", " asso:[[30,45,70],[5,-3,-3],[8,-5,-8],[-4,5,5],[10,-6,-6]],", "barre di Giovanna")
rep("theme:'complicità statale',place:'lombardia',", "theme:'privatizzazioni',place:'condominio',", "Giovanna al condominio")
# temi dei luoghi negli inventari (etichetta sotto il nome del luogo)
rep("theme:'frattura identitaria',place:'stecca',", "theme:'frattura identitaria e complicità',place:'stecca',", "tema Stecca")
rep("theme:'spazio escludente',place:'piazza',", "theme:'city marketing',place:'piazza',", "tema Gae Aulenti")
rep("CHARS.forEach(c=>c.ev.forEach((e,i)=>e.push(EXTRA[c.id][i])));",
    "CHARS.forEach(c=>c.ev.forEach((e,i)=>e.push(EXTRA[c.id][i])));\n"
    "{const ORD=['oper','fam','comm','sing','asso'];for(let i=CHARS.length-1;i>=0;i--)if(!ORD.includes(CHARS[i].id))CHARS.splice(i,1);CHARS.sort((a,b)=>ORD.indexOf(a.id)-ORD.indexOf(b.id))}   // gioco: cinque personaggi",
    "elenco personaggi")

# 5. il tempo scorre un po' più veloce (un mese ogni 0,56 s invece di 0,7 s)
rep("tNow=Math.min(T1,tNow+dt*speed/(520*12));", "tNow=Math.min(T1,tNow+dt*speed*(document.body.classList.contains('g-lento')?.4:1)/(420*12));", "velocità")

note = "<!-- FILE GENERATO da sorgenti/build-game.py a partire da mappa.html: non modificarlo a mano, modifica mappa.html e rilancia lo script -->"
s = s.replace("<!doctype html>", "<!doctype html>" + note, 1)   # dopo il doctype, altrimenti la pagina va in quirks mode
(root / "game.html").write_text(s, encoding="utf-8")
import json  # noqa
# segni della timeline del game (notizie del foglio + pallini delle missioni) anche per mappa.html aperta da sola (blocco mappa-come-gioco)
_city = re.search(r"const CITY=\[\n(.*?)\n\];", s, re.S).group(1)
_city = [json.loads(r.strip().rstrip(",").replace("<\\/", "</")) for r in _city.split("\n") if r.strip()]
_miss = re.search(r"const MISS_TL=(\[.*?\]);", s).group(1)
(root / "sorgenti" / "timeline-segni.js").write_text(
    "/* GENERATO da build-game.py: non modificare. Segni della linea del tempo del game per mappa.html aperta da sola */\n"
    "window.SEGNI_TL={city:" + json.dumps([[c[0], c[1], c[3].get("pri")] for c in _city], ensure_ascii=False).replace("</", "<\\/") + ",\nmiss:" + _miss + "};\n", encoding="utf-8")
print("game.html aggiornato da mappa.html")

# =====================================================================================================
# 6. INVENTARIO DEL SITO (Figma "inventario" 126:3334): pagina inventario.html, incorporata in index.html al posto dell'archivio.
#    Stessi documenti e stesso aspetto dell'inventario del gioco, ma le linguette sono i cinque luoghi e tutto è già sbloccato.
#    I dati (personaggi, cronaca, luoghi, foto) vengono da mappa.html con le modifiche del gioco qui sopra: si rigenera con lo script.
# =====================================================================================================
def blocco(a, b, what, incl=True):
    i = s.find(a)
    j = s.find(b, i)
    if i < 0 or j < 0:
        sys.exit(f"build-game: non trovo «{what}» per inventario.html")
    return s[i:j + (len(b) if incl else 0)]
# personaggi del sito come nel gioco (decisione dell'utente, 12/12/2026): Nicola (Bosco Verticale) e Silvia (residente in Corso Como) anche nell'inventario
dati = "\n".join([
    blocco("const ym=", "\n", "ym"),
    blocco("const CHARS=[", "// gioco: cinque personaggi", "personaggi"),
    blocco("const NAMES=", "\n", "nomi"),
    blocco("const CITY=[", "\n];", "cronaca"),
    "const INFO={};function info(id,o){INFO[id]=Object.assign({id},o)}",
    "\n".join(l.strip() for l in re.findall(r"^\s*info\('[^']+',\{.*\}\);[^\n]*$", s, flags=re.M)),
    blocco("const PHOTO={};", "\n  return PHOTO[id]=null;\n}", "foto"),
])
inv_html = r"""<!doctype html>
<!-- FILE GENERATO da sorgenti/build-game.py (dati da mappa.html, stile da sorgenti/game-stile.css): non modificarlo a mano -->
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Inventario · Abitare il vuoto</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;700&family=IBM+Plex+Sans:wght@400;500;600&family=Pixelify+Sans&display=swap" rel="stylesheet">
<style>
__FIGMA_CSS__
/* ---------- pagina del sito: il titolo sta in index.html (come il forum); qui la tavola del Figma parte dalle linguette.
   Il foglio va da un margine all'altro del sito (stesso --gut di index.html): la scala k la decide la larghezza,
   la tavola si allarga (--sw) e la colonna di destra si appoggia al margine destro; in altezza il documento si rimpicciolisce se serve ---------- */
*{box-sizing:border-box}
html,body{margin:0;height:100%;overflow:hidden;background:#E5E5E5}
img{max-width:none}
.inv{position:fixed;inset:0;background:#E5E5E5;opacity:1;visibility:visible;transition:none}
.inv-st,.inv:not(.on) .inv-st{left:var(--sx,0px);top:var(--sy,0px);width:var(--sw,1920px);height:var(--sh,1247px);transform:scale(var(--k,.5));transform-origin:0 0;transition:none}
.inv-sheet{width:auto;right:60px}
.inv-tab{font-size:32px}   /* tutte le linguette alla misura di "Bosco Verticale", la più lunga */
.inv-head h2{font:600 41px/1.1 var(--f-sans)}   /* il tema del luogo ("Frattura identitaria e complicità") in IBM Plex Sans */
.inv-bar{height:auto;bottom:205px}
.inv-pt{top:auto;bottom:-6px}
.inv-det{left:auto;right:186px}
.inv-det .doc{scale:var(--ds,1)}   /* scale e non zoom: con zoom Chrome posiziona male il documento nel suo riquadro e la foto scendeva sulle etichette */
.inv-txt{left:auto;right:222px;top:var(--ty,826px)}
.inv-st>.inv-link{left:auto;right:242px;top:var(--ty,826px)}   /* in alto a destra del testo, allineato alla data (Figma: archivio scroll) */
.inv-st.aperto .inv-txt,.inv-st.aperto>.inv-link{top:var(--ty2,634px)}
.inv-st.aperto .inv-det{transform:translateY(var(--dy2,-104px)) scale(.4613)}
.inv-st.aperto .inv-txt .body{max-height:var(--bh2,470px)!important}
.inv-zoom .pan{width:auto;right:60px}
.inv-zoom .box{left:50%;margin-left:-645px;top:calc(136px + (var(--sh) - 136px - 860px) / 2);scale:var(--zs,1)}
.inv-zoom .zx{left:auto;right:80px;top:156px}
.inv-grid{scroll-behavior:auto}
</style>
</head>
<body>
<div class="inv on">
  <div class="inv-st">
    <div class="inv-tabs" role="tablist" aria-label="Luoghi" style="display:contents"></div><div class="inv-sheet"></div>
    <div class="inv-head"><h2></h2><span class="inv-tag"></span></div><div class="inv-bar" aria-hidden="true"><i></i></div><div class="inv-grid" role="listbox" aria-label="Documenti"></div>
    <div class="inv-det"><div class="doc"></div></div><button class="inv-cmd inv-link" type="button" aria-label="Apri la fonte originale" title="Apri la fonte originale"><img src="immagini/gioco/inventario/apri-nero.svg" alt=""></button>
    <div class="inv-txt" aria-live="polite"><div class="when"><span class="inv-tag s"></span><span class="inv-tag s lime"></span></div><h3></h3><div class="body"></div><div class="fx"></div></div>
    <div class="inv-pt"><img src="immagini/gioco/personaggi/ritratto-paolo.svg" alt="Paolo"></div><span class="inv-tipf" aria-hidden="true"></span>
    <div class="inv-zoom" role="dialog" aria-label="Documento"><div class="pan"></div><div class="box"></div><button class="inv-cmd zx" type="button" aria-label="Chiudi il documento"><img src="immagini/gioco/scena-personaggio/chiudi.svg" alt=""></button></div>
  </div>
</div>
<script>
__DATI__
</script>
<script>
(()=>{
  // linguette: i cinque luoghi del Figma, ognuno con il suo personaggio
  const LUOGO=[['oper','Stecca'],['comm','Bosco Verticale'],['sing','Corso Como'],['fam','Gae Aulenti'],['asso','Condominio']];   /* come nel gioco: Nicola al Bosco Verticale, Silvia in Corso Como */
  const IMG='immagini/gioco/inventario/',MESE=['GENNAIO','FEBBRAIO','MARZO','APRILE','MAGGIO','GIUGNO','LUGLIO','AGOSTO','SETTEMBRE','OTTOBRE','NOVEMBRE','DICEMBRE'];
  const TIPI={foto:['foto-cantiere','foto-laboratorio','foto-trattoria'],giornale:['giornale-corriere','giornale-melting'],documento:['doc-mappa'],mappa:['doc-mappa']};
  const LUOGHI={stecca:['stecca','stecca3','zstecca'],piazza:['piazza','unicredit','unicreditbc','zgaribaldi'],cc:['cc','piazza'],bosco:['bosco','parco'],condominio:['condominio','zgioia','gioia22'],lombardia:['lombardia']};
  const nome=id=>INFO[id]&&INFO[id].name||'Porta Nuova',cap=s=>s.charAt(0).toUpperCase()+s.slice(1),parole=s=>s.replace(/(^|\s)(\S+)/g,(m,a,w)=>a+(a&&/^(di|e|del|della|la|il)$/.test(w)?w:w.charAt(0).toUpperCase()+w.slice(1)));
  const tipoDi=(txt,city)=>/piano|contratt|canone|convenzion|verbal|clausol|buonuscita/i.test(txt)?(/piano/i.test(txt)&&city?'mappa':'documento'):/apre|inaugur|complet|arriva|fondo|crisi|expo|pandemia|prezzi/i.test(txt)?'giornale':'foto';
  const dividi=txt=>{const s=txt.split(/(?<=\.)\s+/);if(s.length>1)return [s[0].replace(/\.$/,''),s.slice(1).join(' ')];
    const c=txt.indexOf(':');if(c>8)return [txt.slice(0,c),cap(txt.slice(c+1).trim())];const v=txt.indexOf(',');return [v>12?txt.slice(0,v):txt.replace(/\.$/,''),txt]};
  const effetto=x=>!x?'':[[1,'Denaro'],[0,'Stress'],[2,'Socialità']].filter(([i])=>x[i]).map(([i,l])=>(x[i]>0?'+':'')+x[i]+' '+l).join(' · ');
  const oggetti=c=>{const L=[],uso={};
    const add=o=>{const k=TIPI[o.tipo],n=uso[o.tipo]=(uso[o.tipo]||0)+1;o.img=IMG+k[(n-1)%k.length]+'.png';L.push(o)};
    c.ev.forEach((e,i)=>{const [tit,txt]=dividi(e[2]);add({t:ym(e[0]),d:e[0],b:c.place,tipo:i===0?'foto':tipoDi(e[2]),tit,txt,fonte:NAMES[c.id]+', '+nome(c.place),fx:i?effetto(e[3]):'Inizio della storia'})});
    CITY.forEach(([d,txt,b,n])=>{if(!n.chi.includes(c.id))return;const foto=n.tipo==='novita'&&INFO[b]&&INFO[b].wiki;add({t:ym(d),d,b,tipo:foto?'foto':'giornale',tit:n.t,txt:n.x,br:n.br,testata:n.h,fonte:n.h,url:n.url,giorno:n.g,solo:n.solo,fx:'',citta:1})});
    L.sort((a,b)=>a.t-b.t);
    L.forEach(o=>{if(c.id==='oper'&&o.d==='2007-02'){o.tipo='foto';o.img=IMG+'foto-cantiere.png';o.big=IMG+'foto-grande.png'}});
    return L};
  const esc=t=>String(t||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const gio=(o,quando)=>o.testata?`<div class="testata">${esc(o.testata)}</div><div class="riga"><span>${esc(quando)}</span><span>${esc(nome(o.b))}</span></div><h4>${esc(o.tit)}</h4><div class="cols">${esc(o.txt.length>430?o.txt.slice(0,430).replace(/\s\S*$/,"")+"…":o.txt)}</div>`:`<div class="testata">${o.fonte.startsWith('Cronaca')?'Cronaca di Milano':'Il Corriere di Porta Nuova'}</div><div class="riga"><span>${esc(quando)}</span><span>${esc(nome(o.b))}</span></div>
    <h4>${esc(o.tit)}</h4><div class="cols">${esc(o.txt||o.tit)} Il quartiere cambia volto: tra cantieri, nuove piazze e affitti in salita, chi abita qui da anni si interroga su che cosa resterà.</div>`;
  const docEl=o=>{const d=document.createElement('div');const [y,m]=o.d.split('-'),quando=o.solo?y:MESE[+m-1]+' '+y;
    if(o.tipo==='web'){d.className='doc web';const im=new Image();im.alt=o.tit;im.src=o.big;d.append(im);return d}
    if(o.disegno){d.className='doc flip';d.tabIndex=0;d.setAttribute('role','button');d.setAttribute('aria-label','Gira: disegno o foto');
      d.innerHTML=`<div class="giro"><div class="fc fr"><img src="${o.disegno}" alt="Disegno: ${esc(o.tit)}"></div><div class="fc bk"><img src="${o.big}" alt="Foto: ${esc(o.tit)}"></div></div>`;return d}
    if(o.tipo==='foto'){d.className='doc foto attesa';const im=new Image();im.alt=o.tit;d.append(im);
      const ripiego=/stecca/.test(o.b||'')?IMG+'foto-grande.png':null;
      const fine=src=>{src=src||ripiego;if(src){im.onload=()=>d.classList.remove('attesa');im.onerror=()=>{if(src!==ripiego&&ripiego)fine(ripiego);else{d.className='doc giornale';d.innerHTML=gio(o,quando)}};im.src=src}else{d.className='doc giornale';d.innerHTML=gio(o,quando)}};
      if(o.big)fine(o.big);else if(o.b&&INFO[o.b]&&INFO[o.b].wiki)loadPhoto(o.b).then(ph=>fine(ph&&ph.src));else fine(null);
      return d}
    if(o.tipo==='giornale'){d.className='doc giornale';d.innerHTML=gio(o,quando);return d}
    d.className='doc carta';d.innerHTML=`<div class="int"><span>Comune di Milano<br>${o.tipo==='mappa'?'Piano di trasformazione Porta Nuova':'Atti e comunicazioni'}</span><span>${esc(quando)}<br>Prot. ${(o.t*7|0)%9000+1000}/${y}</span></div>
      <h4>${esc(o.tit)}</h4><p>${esc(o.txt||o.tit)}</p><p>Riferimento: ${esc(nome(o.b))}.</p><span class="firma">Il responsabile</span><span class="tim">Agli atti</span>`;return d};

  const el=document.querySelector('.inv'),st=el.querySelector('.inv-st'),q=s=>el.querySelector(s),grid=q('.inv-grid'),bar=q('.inv-bar'),thumb=q('.inv-bar i'),zoom=q('.inv-zoom');
  let cur=null,sel=-1,L=[],k=.5,mt=0;
  // misure: margini del sito (--gut di index.html: clamp(16px,3vw,40px)); dalla tavola si vede da y 112 (24 sopra le linguette) in giù
  let TOP=112;const TXT=330;   // TXT: spazio che serve al testo sotto il documento (date, titolo su due righe, 7 righe di testo, effetti)
  const adatta=()=>{const W=innerWidth,H=innerHeight,gut=Math.max(16,Math.min(40,W*.03));
    k=Math.max(.2,Math.min((W-2*gut)/1800,H/760));   // di norma decide la larghezza; su schermi molto bassi e larghi l'altezza
    const nav=Math.min(87,Math.max(56,W*.0453)),tit=Math.min(20.25,Math.max(15,W*.01055)),aria=(nav-tit)/2;   // menu di index.html: altezza e scritta al centro
    TOP=136-aria/k;   // le linguette (a 136 nella tavola) partono a 'aria' px dalla linea del menu
    const sw=(W-2*gut)/k+120,sh=H/k+TOP;
    st.style.setProperty('--k',k);st.style.setProperty('--sw',sw+'px');st.style.setProperty('--sh',sh+'px');
    st.style.setProperty('--sx',(gut-60*k)+'px');st.style.setProperty('--sy',(-TOP*k)+'px');
    const tw=(sw-120-4*22)/5;el.querySelectorAll('.inv-tab').forEach((b,i)=>{b.style.left=(60+i*(tw+22))+'px';b.style.width=tw+'px'});
    // colonna destra: il testo sta sopra il fondo dello schermo, il documento prende lo spazio che resta (al massimo come nel Figma)
    const fondo=sh-28,ty=Math.min(826,fondo-TXT),dh=Math.max(160,ty-60-300),ds=Math.min(1,dh/500);   /* 500: altezza della foto ruotata con l'ombra, così l'angolo non arriva sulle etichette */
    const det=q('.inv-det');det.style.top='300px';det.style.height=dh+'px';det.style.setProperty('--ds',ds.toFixed(3));st.style.setProperty('--ty',ty+'px');
    // testo aperto (Figma: archivio scroll): il documento si rimpicciolisce in alto e il testo sale sotto di lui
    const pic=.4613*456*ds,cy=300+27+pic/2,ty2=Math.round(300+27+pic+76);
    st.style.setProperty('--dy2',(cy-(300+dh/2)).toFixed(1)+'px');st.style.setProperty('--ty2',ty2+'px');st.style.setProperty('--bh2',Math.max(140,fondo-ty2-180)+'px');
    st.style.setProperty('--zs',Math.min(1,(sh-136-60)/860).toFixed(3))};   // vista ingrandita: la foto sta nel pannello
  const barra=()=>{const H=bar.clientHeight,sh=grid.scrollHeight,ch=grid.clientHeight;bar.style.visibility=sh>ch+2?'visible':'hidden';thumb.style.height='39px';thumb.style.top=((H-39)*grid.scrollTop/Math.max(1,sh-ch))+'px'};
  // archivio (Figma: archivio Empty/Full/scroll, default 2040-2044): etichetta sopra l'oggetto, testo che si apre, flip
  const etich=o=>({giornale:'cronaca',web:'cronaca'})[o.tipo]||o.tipo;
  const fxHTML=fx=>String(fx||'').split(' · ').filter(Boolean).map(t=>`<span>${esc(t)}</span>`).join('');
  const riempi=o=>{const [y,m]=o.d.split('-');q('.when .s').textContent=o.solo?y:(o.giorno?o.giorno+' ':'')+MESE[+m-1]+' '+y;q('.when .lime').textContent=o.fonte;
    const h3=q('.inv-txt h3'),bd=q('.inv-txt .body');h3.textContent=o.tit;bd.textContent=o.txt;bd.scrollTop=0;
    bd.style.maxHeight=h3.offsetHeight>30?'104.5px':'';   // titolo su due righe: il testo si accorcia (Figma default 2042)
    bd.classList.toggle('cut',bd.scrollHeight>bd.clientHeight+1);bd.tabIndex=bd.classList.contains('cut')?0:-1;
    q('.inv-txt .fx').innerHTML=fxHTML(o.fx)};
  const tipf=q('.inv-tipf');let tipSu=null;
  const tip=()=>{const s=tipSu;if(!s||!s.dataset.tip){tipf.classList.remove('on');return}   /* solo in hover/focus, centrata sotto il quadratino (Figma: archivio scroll) */
    tipf.textContent=s.dataset.tip;const y=grid.offsetTop+s.offsetTop-grid.scrollTop+139;
    tipf.style.transform=`translate(${grid.offsetLeft+s.offsetLeft+(s.offsetWidth-tipf.offsetWidth)/2}px,${y}px)`;
    tipf.classList.toggle('on',y>grid.offsetTop+100&&y<grid.offsetTop+grid.clientHeight)};
  grid.addEventListener('pointerover',e=>{const s=e.target.closest('.inv-slot');if(s!==tipSu){tipSu=s;tip()}});
  grid.addEventListener('pointerleave',()=>{tipSu=null;tip()});
  grid.addEventListener('focusin',e=>{const s=e.target.closest('.inv-slot');if(s&&s.matches(':focus-visible')){tipSu=s;tip()}});   /* da tastiera sì, col mouse solo in hover */
  grid.addEventListener('focusout',()=>{tipSu=null;tip()});
  let tW=0,blocco=0;
  const apriTesto=()=>{const st=q('.inv-st'),bd=q('.inv-txt .body');if(st.classList.contains('aperto')||!bd.classList.contains('cut'))return false;st.classList.add('aperto');blocco=performance.now()+650;return true};
  const chiudiTesto=()=>{const st=q('.inv-st');if(!st.classList.contains('aperto'))return false;st.classList.remove('aperto');q('.inv-txt .body').scrollTop=0;blocco=performance.now()+650;return true};
  // rotella sulla colonna di destra: giù il documento si rimpicciolisce e il testo sale (Figma: archivio scroll), poi il testo scorre; su, col testo in cima, torna com'era
  const ruota=(dy,t,sc)=>{if(!(t&&t.closest&&t.closest('.inv-txt,.inv-det,.inv-link')))return false;
    const ora=performance.now(),nuovo=ora-tW>220;tW=ora;if(ora<blocco)return q('.inv-st').classList.contains('aperto')||q('.inv-txt .body').classList.contains('cut');
    const bd=q('.inv-txt .body');
    if(!q('.inv-st').classList.contains('aperto'))return dy>0&&apriTesto();
    if(dy<0&&bd.scrollTop<=0){if(nuovo)chiudiTesto();return true}
    bd.scrollTop+=dy/sc;return true};
  q('.inv-txt .body').addEventListener('click',()=>apriTesto());
  q('.inv-txt .body').addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();apriTesto()||chiudiTesto()}});
  // flip: col mouse si gira passandoci sopra; al tocco e con Invio/spazio si gira e resta girato
  el.addEventListener('click',e=>{const f=e.target.closest('.doc.flip');if(f&&matchMedia('(hover:none)').matches)f.classList.toggle('girata')});
  el.addEventListener('keydown',e=>{const f=e.target.closest&&e.target.closest('.doc.flip');if(f&&(e.key==='Enter'||e.key===' ')){e.preventDefault();f.classList.toggle('girata')}});
  const mostra=(i,subito)=>{const o=L[i];if(!o)return;sel=i;chiudiTesto();
    grid.querySelectorAll('.inv-slot').forEach((b,j)=>{b.classList.toggle('sel',j===i);if(b.tagName==='BUTTON')b.setAttribute('aria-selected',String(j===i))});tip();
    const det=q('.inv-det'),tx=q('.inv-txt'),id=++mt;
    const metti=()=>{if(id!==mt)return;det.querySelector('.doc').replaceWith(docEl(o));riempi(o);
      requestAnimationFrame(()=>requestAnimationFrame(()=>{det.classList.remove('cambia');tx.classList.remove('cambia')}))};
    if(subito){metti();return}
    det.classList.add('cambia');tx.classList.add('cambia');setTimeout(metti,220)};
  const scegli=id=>{const c=CHARS.find(x=>x.id===id);if(!c)return;cur=id;L=oggetti(c);
    el.querySelectorAll('.inv-tab').forEach(b=>{const on=b.dataset.c===id;b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1});
    q('.inv-head h2').textContent=parole(c.theme);q('.inv-head .inv-tag').textContent=NAMES[id];
    const file={oper:'paolo',fam:'luca',comm:'nicola',sing:'silvia',asso:'giovanna'}[id];
    const pt=q('.inv-pt img');pt.src=`immagini/gioco/personaggi/ritratto-${file}.svg`;pt.alt=NAMES[id];
    const n=Math.max(16,Math.ceil(L.length/4)*4+4);let h='';
    for(let i=0;i<n;i++){const o=L[i],kk=Math.min(i,24);
      if(!o){h+=`<span class="inv-slot vuoto" style="--k:${kk}" aria-hidden="true"></span>`;continue}
      const y=o.d.slice(0,4);
      h+=`<button class="inv-slot" type="button" style="--k:${kk}" role="option" data-i="${i}" aria-label="${y}, ${etich(o)}: ${esc(o.tit)}" data-tip="${y} - ${etich(o)}"><img src="${o.img}" alt=""></button>`}
    grid.innerHTML=h;tipSu=null;ferma();grid.scrollTop=0;gTo=0;mostra(0,true);requestAnimationFrame(barra)};
  q('.inv-tabs').innerHTML=LUOGO.map(([id,lab],i)=>`<button class="inv-tab${lab.length>12?' lungo':''}" type="button" role="tab" data-c="${id}">${lab}</button>`).join('');
  // vista ingrandita (Figma: inventario-specifico)
  const ingrandisci=()=>{const o=L[sel];if(!o)return;const b=zoom.querySelector('.box');b.innerHTML='';const nu=docEl(o);if(q('.inv-det .doc.girata'))nu.classList.add('girata');b.append(nu);st.classList.add('zoomed');requestAnimationFrame(()=>zoom.classList.add('on'));setTimeout(()=>zoom.querySelector('.zx').focus({preventScroll:true}),60)};
  const rimpicciolisci=()=>{if(!zoom.classList.contains('on'))return false;zoom.classList.remove('on');st.classList.remove('zoomed');setTimeout(()=>q('.inv-link').focus({preventScroll:true}),60);return true};
  el.addEventListener('click',e=>{const t=e.target.closest('.inv-tab');if(t&&t.dataset.c!==cur)scegli(t.dataset.c);const s=e.target.closest('button.inv-slot');if(s)mostra(+s.dataset.i)});
  q('.inv-link').onclick=()=>{const o=L[sel];if(o)open(o.url||'https://www.google.com/search?q='+encodeURIComponent(o.tit+' '+(o.fonte||'')),'_blank','noopener')};   /* il bottone porta alla fonte originale */
    q('.inv-det').addEventListener('click',e=>{const d=e.target.closest('.doc');if(d&&!(d.classList.contains('flip')&&matchMedia('(hover:none)').matches))ingrandisci()});   /* clic sull'immagine: vista ingrandita su fondo nero */
    zoom.querySelector('.zx').onclick=rimpicciolisci;zoom.querySelector('.pan').onclick=rimpicciolisci;
  grid.addEventListener('scroll',barra,{passive:true});grid.addEventListener('scroll',tip,{passive:true});addEventListener('resize',()=>{adatta();barra();tip()});
  thumb.addEventListener('pointerdown',e=>{e.preventDefault();ferma();thumb.setPointerCapture(e.pointerId);const y0=e.clientY,s0=grid.scrollTop,r=(grid.scrollHeight-grid.clientHeight)/Math.max(1,bar.clientHeight-thumb.clientHeight);
    const mv=ev=>{grid.scrollTop=s0+(ev.clientY-y0)/k*r};thumb.addEventListener('pointermove',mv);thumb.addEventListener('pointerup',()=>thumb.removeEventListener('pointermove',mv),{once:true})});
  el.addEventListener('keydown',e=>{
    if(e.key==='Escape'){rimpicciolisci();return}
    const tab=e.target.closest('.inv-tab');
    if(tab&&(e.key==='ArrowLeft'||e.key==='ArrowRight')){const ts=[...el.querySelectorAll('.inv-tab')],n=ts[(ts.indexOf(tab)+(e.key==='ArrowRight'?1:-1)+ts.length)%ts.length];scegli(n.dataset.c);n.focus();e.preventDefault();return}
    const s=e.target.closest('button.inv-slot');if(!s)return;const d={ArrowRight:1,ArrowLeft:-1,ArrowDown:4,ArrowUp:-4}[e.key];if(!d)return;e.preventDefault();
    const nx=grid.querySelector(`button.inv-slot[data-i="${+s.dataset.i+d}"]`);if(nx){nx.focus();mostra(+nx.dataset.i)}});
  // ===== SCORRIMENTO =====
  //  rotella sulla griglia dei documenti: la griglia scorre morbida (come il sito con Lenis).
  //  Un gesto che comincia con la griglia già a fine corsa (in quella direzione) passa al sito; un gesto che comincia dentro
  //  resta alla griglia fino alla fine, anche con l'inerzia del trackpad: così la pagina non parte da sola mentre si guardano i documenti.
  //  rotella fuori dalla griglia: scorre il sito. Documento ingrandito aperto: non scorre niente.
  const EMB=parent!==window,piano=matchMedia('(prefers-reduced-motion: reduce)');
  let gTo=0,gAnim=0,ultimo=0,alBordo=false;
  function ferma(){cancelAnimationFrame(gAnim);gAnim=0;gTo=grid.scrollTop}
  function scivola(){const d=gTo-grid.scrollTop;if(Math.abs(d)<.5){grid.scrollTop=gTo;gAnim=0;return}grid.scrollTop+=d*.16;gAnim=requestAnimationFrame(scivola)}
  const alSito=dy=>{if(EMB&&dy)parent.postMessage({rotella:dy},'*')};
  addEventListener('wheel',e=>{e.preventDefault();const dy=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?innerHeight:1);
    if(zoom.classList.contains('on')){const w=e.target.closest&&e.target.closest('.doc.web');if(w)w.scrollTop+=dy/k;return}   // articolo ingrandito: si legge scorrendo
    if(ruota(dy,e.target,k))return;   // colonna di destra: apre e scorre il testo
    const ora=performance.now(),nuovo=ora-ultimo>220;ultimo=ora;
    const g=e.target.closest&&e.target.closest('.inv-grid'),max=grid.scrollHeight-grid.clientHeight;
    if(!g||max<=1){alSito(dy);return}
    if(nuovo){if(!gAnim)gTo=grid.scrollTop;alBordo=dy>0?gTo>=max-1:gTo<=0}
    if(alBordo){alSito(dy);return}
    gTo=Math.max(0,Math.min(max,gTo+dy/k));
    if(piano.matches){grid.scrollTop=gTo;return}
    if(!gAnim)gAnim=requestAnimationFrame(scivola)},{passive:false});
  // tastiera: pagina su/giù, spazio, inizio/fine scorrono il sito anche quando il fuoco è dentro l'inventario
  if(EMB)addEventListener('keydown',e=>{if(zoom.classList.contains('on'))return;const H=innerHeight*.9;
    const d={PageDown:H,PageUp:-H,End:1e6,Home:-1e6}[e.key]??(e.key===' '&&!e.target.closest('button')?(e.shiftKey?-H:H):null);
    if(d!=null){e.preventDefault();alSito(d)}});
  grid.addEventListener('pointerdown',ferma);
  adatta();scegli(LUOGO[0][0]);
})();
</script>
</body>
</html>
"""
inv_html = inv_html.replace("__FIGMA_CSS__", (root / "sorgenti" / "game-stile.css").read_text(encoding="utf-8")).replace("__DATI__", dati)
import importlib.util as _iu; _sp = _iu.spec_from_file_location("cursori", root / "sorgenti" / "cursori.py"); _cu = _iu.module_from_spec(_sp); _sp.loader.exec_module(_cu)
inv_html = _cu.converti(inv_html)   # cursori personalizzati anche nell'inventario del sito
(root / "inventario.html").write_text(inv_html, encoding="utf-8")
print("inventario.html aggiornato (inventario del sito)")
