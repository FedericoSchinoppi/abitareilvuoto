/* SUONI DEL GAME: aggancia i suoni agli eventi del gioco. Quali suoni e a che volume si decide nella console suoni/prova.html, non qui.
   File inserito in game.html da sorgenti/build-game.py: si modifica qui e si rilancia lo script.
   Suoni d'interfaccia in suoni/ricette.js, registrazioni in suoni/registrazioni/, mescolatura in suoni/banco.js, scelte salvate in suoni/mixer.js.
   Tutto parte al primo gesto: prima il browser non lo permette. */
(()=>{
  if(!window.AudioContext||!window.SUONI_CREA||!window.BANCO)return;
  const $=s=>document.querySelector(s);
  let MIX=BANCO.leggi(),B=null;
  BANCO.ascolta(m=>{MIX=m;if(B)B.livelli(MIX)});   /* console aperta in un'altra scheda: si sente subito */
  let ctx=null,uscita,muto=false;const reg=[];
  const va=(p,v,t=.6)=>p.setTargetAtTime(v,ctx.currentTime,t);
  /* il clic generico aspetta un attimo: se lo stesso gesto ha un suono suo (inventario, anteprima, box...) suona solo quello */
  let tTasto=0;const SOTTO=new Set(['tasto','anno','schedaSu','schedaGiu','trascina']);
  const suona=(id,r=0)=>{if(!ctx||muto||ctx.state!=='running')return;if(!SOTTO.has(id)&&tTasto){clearTimeout(tTasto);tTasto=0}reg.push(id);if(reg.length>60)reg.shift();B.suona(MIX,id,r)};
  const tasto=id=>{clearTimeout(tTasto);tTasto=setTimeout(()=>{tTasto=0;suona(id)},30)};
  window.SUONO=suona;
  /* ---------- il tasto A della tastiera spegne e riaccende l'audio; a ogni partita si riparte con l'audio acceso ---------- */
  const cambia=()=>{muto=!muto;avvia();if(!ctx)return;
    if(muto){va(uscita.gain,0,.08);setTimeout(()=>muto&&ctx.suspend(),500)}else{ctx.resume().then(()=>{va(uscita.gain,1,.15);suona('tasto')})}};
  addEventListener('keydown',e=>{if((e.key==='a'||e.key==='A')&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.repeat&&!/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName||''))cambia()},true);

  /* ---------- avvio ---------- */
  function avvia(){if(ctx){if(!muto&&ctx.state==='suspended'&&!document.hidden)ctx.resume();return}if(muto)return;
    ctx=new AudioContext();B=BANCO.motore(ctx);uscita=B.uscita;B.livelli(MIX)}
  GESTO.via=avvia;   /* ascoltatori in cima alla pagina: build-game.py */
  document.addEventListener('visibilitychange',()=>{if(ctx)document.hidden?ctx.suspend():muto||ctx.resume()});

  /* ---------- scena: segue l'anno, il punto della mappa e la missione ---------- */
  /* quanto si sente un luogo da qui: 1 al centro dello schermo, meno ai bordi; e da che parte */
  const orecchio=id=>{try{const q=fboxXY(id)();if(!q)return [.4,0];const W=wrap.clientWidth,H=wrap.clientHeight,x=(q[0]-W/2)/(W/2),y=(q[1]-H/2)/(H/2);return [Math.max(.2,1-.45*Math.hypot(x,y)),Math.max(-.6,Math.min(.6,x*.6))]}catch(_){return [.4,0]}};
  const PM=Object.entries(BANCO.MISSIONI).filter(([,m])=>m.cl);
  let anno=Math.floor(tNow),luogo='',ultima=null;
  setInterval(()=>{if(!ctx||ctx.state!=='running')return;
    const mis=$('.g-mis.on'),sc=mis&&mis.querySelector('.sc.on'),fermo=(!!(window.FERMO&&FERMO())||(!!window.PAUSA_MIA&&!playing&&!scrubbing))&&!mis,vic=Math.max(0,Math.min(1,(cam.zoom-1)/2)),t=(tNow-2000)/26;
    const pm=mis&&PM.find(([,m])=>mis.classList.contains(m.cl));
    /* fine del gioco (schede alzate, schermate finali, menu, inventario aperto dal menu): niente sottofondo, sfuma in qualche secondo */
    if(document.body.classList.contains('g-fine-carte')||$('.g-fine.on')){B.metti({tappeto:[-1,0],voci:[]},{anno:t,t:2});return}
    if(pm){const L=pm[1].luoghi,k=sc&&Object.keys(L).find(x=>L[x].sc.some(c=>sc.classList.contains(c)));if(k)luogo=k;else if(!L[luogo])luogo=Object.keys(L)[0];
      ultima=BANCO.scena(MIX,{mis:pm[0],luogo});B.metti(ultima,{anno:t,taglio:ultima.chiuso?900:9000})}
    else{luogo='';ultima=BANCO.scena(MIX,{anno:tNow,vic,orecchio});B.metti(ultima,{anno:t,vol:fermo?.5:1,taglio:fermo?650:5000+9000*vic})}
    const a=Math.floor(tNow+1e-6);if(a!==anno){if(a===anno+1&&playing&&!scrubbing&&!fermo&&!mis)suona('anno');anno=a}
  },250);

  /* ---------- interfaccia ---------- */
  if(window.NOTIZIE)NOTIZIE.dopo.push(it=>suona(it.n.pri===1?'notizia1':it.n.pri===3&&!SCELTA.fatte[it.n.k]?'scelta':'notizia2'));
  if(window.RACC){const v=RACC.vola;RACC.vola=function(...a){suona('documento');return v.apply(this,a)}}
  if(window.MISS){const v=MISS.storia;MISS.storia=function(...a){suona('personaggio',.35);return v.apply(this,a)}}
  /* quando un elemento prende una classe (di solito on) */
  const guarda=(el,id,cl='on',r=.15)=>{if(!el)return;const ha=()=>(Array.isArray(cl)?cl:[cl]).some(c=>el.classList.contains(c));let era=ha();new MutationObserver(()=>{const o=ha();if(o&&!era)suona(id,r);era=o}).observe(el,{attributes:true,attributeFilter:['class']})};
  document.querySelectorAll('.g-mis .fmw').forEach(e=>guarda(e,'completata'));
  guarda($('.g-chiama'),'chiama','on',.05);guarda($('.inv'),'inventario','on',0);guarda($('.inv-zoom'),'anteprima','on',0);
  guarda(document.body,'finale','g-fine-carte',.1);guarda($('.g-fine'),'badge','p4',.35);
  /* missione di Nicola: ascensore, secchio, ramo rotto */
  guarda($('.g-mis.m3 .sc.c'),'ascensore',['sale','sale2'],0);guarda($('.g-mis.m3 .foglie'),'ramo','allerta',0);
  document.querySelectorAll('.g-mis.m3 .foglie .tr').forEach(e=>guarda(e,'secchio','preso',0));
  /* tasto col lucchetto: compare l'avviso velato della scena */
  new MutationObserver(L=>{for(const m of L)for(const n of m.addedNodes)if(n.classList&&n.classList.contains('vs-box')&&!n.classList.contains('tut'))suona('bloccato')}).observe(document.body,{childList:true,subtree:true});
  /* strofinare la foto: un granello ogni tanto mentre il cerchio si muove premuto */
  {let x0=0,y0=0,t0=0;document.addEventListener('pointermove',e=>{if(!(e.buttons&1))return;const sc=e.target.closest&&e.target.closest('.rivela.tocca:not(.vista)');if(!sc)return;
    const n=performance.now(),d=Math.hypot(e.clientX-x0,e.clientY-y0);if(d<14||n-t0<55)return;x0=e.clientX;y0=e.clientY;t0=n;suona('trascina')},true)}
  document.addEventListener('click',e=>{if(!e.isTrusted&&performance.now()-GESTO.tasto>90)return;const t=e.target.closest&&e.target.closest('button,[role="button"],a[href],.gpin,.gcard,.dlg,.inv-slot');if(!t)return;
    if(t.classList.contains('gc-go'))return suona('missione');
    if(t.matches('.g-mis .mi')){if(!t.classList.contains('chiusa')&&!t.classList.contains('fatto'))suona('entra');return}   /* col lucchetto suona l'avviso */
    if(t.matches('.inv-slot'))return suona(t.matches('.chiuso,.dacogliere')?'fonteChiusa':'fonte');
    tasto('tasto')},true);
  /* schede dei personaggi: su al passaggio del mouse, giù quando si lascia (il ridisegno delle schede non conta) */
  {const tr=document.getElementById('tray');let su=null,giu=0;
    const id=e=>{const g=e.target.closest&&e.target.closest('.gcard');return g&&!g.matches('.off,.call')?g.dataset.c:null};
    tr.addEventListener('pointerover',e=>{if(e.pointerType==='touch')return;const i=id(e);if(!i)return;clearTimeout(giu);if(i!==su){su=i;suona('schedaSu')}});
    tr.addEventListener('pointerout',e=>{if(e.pointerType==='touch'||!su)return;clearTimeout(giu);giu=setTimeout(()=>{if(su&&!tr.querySelector(`.gcard[data-c="${su}"]:hover`)){su=null;suona('schedaGiu')}},90)})}
  window.AUDIO={reg,mix:()=>MIX,stato:()=>({ctx:ctx&&ctx.state,muto,luogo,tappeto:B&&B.tappeto(),amb:B?Object.fromEntries(Object.entries(B.amb).map(([k,a])=>[k,+a.g.gain.value.toFixed(3)])):{},ui:B&&+B.ui.gain.value.toFixed(2),fondo:B&&+B.fondo.gain.value.toFixed(2),filtro:B&&Math.round(B.filtro.frequency.value)}),nodi:()=>({ctx,uscita})};
})();
