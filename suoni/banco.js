/* BANCO DEI SUONI: la parte in comune fra la console (suoni/prova.html) e il gioco (game.html).
   - REG, UI, TAP, MISSIONI: che cosa si può scegliere
   - leggi / scrivi / ascolta: le scelte fatte nella console. Passano subito da una pagina all'altra dello stesso browser;
     quelle salvate nel progetto stanno in suoni/mixer.js e valgono per tutti. Vince la più recente.
   - scena + motore: quali suoni di fondo si sentono, quanto, e come si mescolano. Li usano tutte e due le pagine, quindi si sente uguale.
   Volumi da 0 a 100: 50 è il livello di partenza, 100 è quattro volte più forte, 0 è spento. */
(()=>{
  const QUI=document.currentScript.src.replace(/[^/]*$/,'');
  /* registrazioni vere, tutte CC0 (suoni/registrazioni/<nome>.js); dentro:1 = suono di un interno, al chiuso non si ovatta */
  const REG={
    'tram-milano':{n:'Tram e persone',g:'Strada',f:719345},'traffico-milano':{n:'Traffico',g:'Strada',f:387548},'citta-lontana':{n:'Città da lontano',g:'Strada',f:645851},
    'gente-in-piazza':{n:'Gente in piazza',g:'Persone',f:861594},'piazza-domenica':{n:'Piazza la domenica',g:'Persone',f:832691},
    'parco-giochi':{n:'Parco giochi',g:'Verde',f:791288},'parco-lipsia':{n:'Parco con strada vicina',g:'Verde',f:686798},
    'cantiere-gru':{n:'Cantiere con gru',g:'Cantiere',f:524579},'cantiere-martello':{n:'Martello pneumatico',g:'Cantiere',f:479535},
    'treno-centrale':{n:'Treno in stazione',g:'Treni e metro',f:569106},'metro-gioia':{n:'Metro, Gioia',g:'Treni e metro',f:499654},'metro-stazione':{n:'Stazione della metro',g:'Treni e metro',f:681377},
    'ascensore':{n:'Ascensore',g:'Interni',f:882006,dentro:1},'cucina-notte':{n:'Cucina di notte',g:'Interni',f:398843,dentro:1}};
  /* voci dell'interfaccia: [id, nome, quando si sente, versioni, gruppo nella console] */
  const UI=[['tasto','Clic su un tasto','Ovunque',['Tac','Pixel','Morbido'],'Mappa e notizie'],['anno','Anno che passa','A ogni gennaio',['Tic','Pixel','Battito'],'Mappa e notizie'],
    ['notizia1','Notizia importante','Ferma il tempo',['Telescrivente','Campanello','Timbro'],'Mappa e notizie'],['notizia2','Notizia secondaria','Passa in 5 secondi',['Due tic','Goccia','Carta'],'Mappa e notizie'],['scelta','Scelta','Due tasti da premere',['Sospesa','Pixel','Profonda'],'Mappa e notizie'],
    ['schedaSu','Scheda che si alza','Mouse sul personaggio',['Fruscio','Pixel','Carta e tac'],'Personaggi'],['schedaGiu','Scheda che torna giù','Mouse che lascia',['Fruscio','Pixel','Carta e tac'],'Personaggi'],
    ['personaggio','Nuovo personaggio','Scheda con il NEW',['Aperto','Pixel','Arrivo','Festa','Saltello','Campanelli'],'Personaggi'],
    ['chiama','Box della missione','Compare la finestra «Entra nella missione»',['Squillo','Pixel','Radio'],'Missioni'],['missione','Inizio missione','Quando si preme Entra',['Tuffo','Salita','Porta di ferro'],'Missioni'],
    ['entra','Interazione','Clic su un tasto della missione',['Bolla','Pixel','Legno'],'Missioni'],['bloccato','Interazione bloccata','Clic su un tasto col lucchetto',['Lucchetto','Pixel','Sordo'],'Missioni'],
    ['trascina','Strofinare la foto','Mentre si trascina il cerchio',['Matita','Gomma','Spugna'],'Missioni'],['documento','Documento raccolto','Vola nella cartella',['Carta e note','Pixel','Archivio'],'Missioni'],
    ['secchio','Nel secchio','Foglia o ramo buttati',['Tonfo','Pixel','Plastica'],'Missioni'],['ramo','Ramo vietato','Avviso sul ramo rotto',['Divieto','Pixel','Crac'],'Missioni'],
    ['ascensore','Ascensore','Salita (4 secondi)',['Motore','Pixel','Cavi'],'Missioni'],['completata','Missione completata','Finestra finale',['Accordo','Pixel','Timbro'],'Missioni'],
    ['inventario','Inventario aperto','Si apre la cartella',['Cartella','Pixel','Cassetto'],'Inventario'],['fonte','Clic su una fonte','Fonte già raccolta',['Foglio','Pixel','Tac'],'Inventario'],
    ['anteprima','Anteprima','Si ingrandisce la fonte',['Zoom','Pixel','Lente'],'Inventario'],['fonteChiusa','Fonte bloccata','Slot col lucchetto o da raccogliere',['Lucchetto','Pixel','Sordo'],'Inventario'],
    ['finale','Fine del gioco','Le cinque schede si alzano, il sottofondo sfuma',['Sospeso','Pixel','Campana'],'Fine del gioco'],['barra','Barra dei progressi','Arriva in fondo',['Arrivo','Pixel','Ding'],'Fine del gioco'],
    ['badge','Medaglia','Compare la medaglia',['Fanfara','Pixel','Brillio'],'Fine del gioco']];
  const TAP=['Aria','Cemento','Vetro','Nastro','Battito','Carillon'];
  /* missioni in ordine di tempo. cl = classe della finestra nel gioco (manca se la missione non c'è ancora); sc = scene di ogni luogo; chiuso = la città si ovatta */
  const MISSIONI={
    oper:{n:'Paolo',t:'Stecca degli artigiani',cl:'m1',luoghi:{strada:{n:'Strada',sc:['intro','es1']},stecca:{n:'Dentro la Stecca',sc:['es2','lab','tav','foto1','mvid','rim']}}},
    fam:{n:'Luca',t:'Piazza Gae Aulenti'},
    comm:{n:'Nicola',t:'Bosco Verticale',cl:'m3',luoghi:{strada:{n:'Strada',sc:['intro','a','vol','a2','fotoa']},atrio:{n:'Atrio',chiuso:1,sc:['b','tel']},ascensore:{n:'Ascensore',sc:['c','fcs']},casa:{n:'Appartamento',chiuso:1,sc:['d']},terrazzo:{n:'Terrazzo',sc:['e','foto2','foglie','mvid','rim']}}},
    sing:{n:'Silvia',t:'Corso Como'},asso:{n:'Giovanna',t:'Condominio'}};
  const BASE={quando:0,generale:50,interfaccia:50,
    ui:{notizia1:[1,50],notizia2:[1,50],scelta:[2,50],schedaSu:[0,50],schedaGiu:[0,50],tasto:[2,50],documento:[2,50],personaggio:[2,50],missione:[0,50],completata:[0,50],anno:[1,50],
      chiama:[0,50],entra:[0,50],bloccato:[0,50],trascina:[0,50],secchio:[0,50],ramo:[0,50],ascensore:[0,50],inventario:[0,50],fonte:[0,50],anteprima:[0,50],fonteChiusa:[0,50],finale:[0,50],barra:[0,50],badge:[0,50]},   /* [versione, volume] */
    mappa:{tappeto:[2,50],strada:['tram-milano',50],cantiere:['cantiere-gru',46],verde:['parco-giochi',50],tracce:[]},
    missioni:{oper:{tappeto:[2,43],tracce:[{reg:'tram-milano',vol:31,dove:[]},{reg:'parco-giochi',vol:29,dove:[]}]},
      comm:{tappeto:[2,43],tracce:[{reg:'tram-milano',vol:31,dove:[]},{reg:'parco-giochi',vol:41,dove:['ascensore','terrazzo']}]},
      fam:{tappeto:[2,43],tracce:[]},sing:{tappeto:[2,43],tracce:[]},asso:{tappeto:[2,43],tracce:[]}}};

  /* ---------- scelte ---------- */
  const copia=x=>JSON.parse(JSON.stringify(x));
  const completa=m=>{const b=copia(BASE);if(!m)return b;const r={...b,...copia(m)};r.ui={...b.ui,...m.ui};r.mappa={...b.mappa,...m.mappa};r.missioni={...b.missioni,...m.missioni};return r};
  const testo=()=>{try{return localStorage.mixerSuoni||''}catch(_){return ''}};
  const leggi=()=>{let q=null;try{q=JSON.parse(testo())}catch(_){}const f=window.MIXER||null;return completa(q&&q.quando>(f?f.quando:0)?q:f)};
  const scrivi=m=>{try{localStorage.mixerSuoni=JSON.stringify(m);return true}catch(_){return false}};
  const ascolta=f=>{let era=testo();const g=()=>{const t=testo();if(t!==era){era=t;f(leggi())}};addEventListener('storage',g);setInterval(g,700)};
  const K=v=>Math.pow(v/50,2);   /* cursore → volume */

  /* ---------- che cosa si sente in questo momento ---------- */
  /* dove si sente il cantiere, anno per anno: [da, a, luogo, quanto] */
  const CANT=[[2005.7,2009,'zvaresine',.45],[2009,2012.9,'piazza',1],[2012.9,2014.8,'bosco',.9],[2017.25,2018.8,'parco',.6],[2018.8,2021.5,'gioia22',.4],[2021.5,2024,'unipol',.35]];
  /* st: {mis,luogo} in una missione, {anno,vic,orecchio} sulla mappa; solo = si ascolta una traccia sola.
     → {tappeto:[versione,volume], voci:[{k,reg,v,pan}], chiuso} */
  const scena=(m,st)=>{const V=[],solo=st.solo,metti=(k,reg,vol,q,pan=0)=>{if(reg&&(!solo||solo===k))V.push({k,reg,v:.2*K(vol)*(solo?Math.max(q,.6):q),pan})};
    const M=st.mis?m.missioni[st.mis]:m.mappa,L=st.mis&&(MISSIONI[st.mis].luoghi||{})[st.luogo],chiuso=!!(L&&L.chiuso);
    if(st.mis)M.tracce.forEach((t,i)=>{if(solo||!st.luogo||!t.dove.length||t.dove.includes(st.luogo))metti('t'+i,t.reg,t.vol,chiuso&&!REG[t.reg]?.dentro?.5:1)});
    else{const a=st.anno,w=st.vic||0,o=st.orecchio||(()=>[.85,0]);
      metti('strada',M.strada[0],M.strada[1],.7+.3*w);
      const c=CANT.find(x=>a>=x[0]&&a<x[1]);if(c||solo==='cantiere'){const [q,p]=c?o(c[2]):[1,0];metti('cantiere',M.cantiere[0],M.cantiere[1],(c?c[3]:1)*q*(.65+.35*w),p)}
      const g=a>=2018.8?['parco',.9]:a<2007.1?['stecca',.35]:null;if(g||solo==='verde'){const [q,p]=g?o(g[0]):[1,0];metti('verde',M.verde[0],M.verde[1],(g?g[1]:1)*q*(.6+.4*w),p)}
      M.tracce.forEach((t,i)=>{if(solo||(a>=t.dal&&a<t.al+1))metti('t'+i,t.reg,t.vol,1)})}
    return {tappeto:[M.tappeto[0],solo&&solo!=='tappeto'?0:.75*K(M.tappeto[1])],voci:V,chiuso}};

  /* ---------- motore ---------- */
  const attese={};
  const prendi=k=>new Promise((ok,no)=>{attese[k]=ok;const s=document.createElement('script');s.src=QUI+'registrazioni/'+k+'.js';s.onerror=()=>no(new Error('manca '+k));document.head.append(s)});
  const arriva=(k,b64)=>{attese[k]&&attese[k](b64);delete attese[k]};
  /* ciclo senza stacchi: gli ultimi secondi si sciolgono nei primi */
  const ciclo=(ctx,a)=>{const m=.06*a.sampleRate|0,X=Math.min(3*a.sampleRate,a.length/4)|0,n=a.length-X-2*m,c=ctx.createBuffer(a.numberOfChannels,n,a.sampleRate);
    for(let h=0;h<a.numberOfChannels;h++){const i=a.getChannelData(h),o=c.getChannelData(h);for(let j=0;j<n;j++){const q=j/X;o[j]=q<1?i[m+j]*Math.sqrt(q)+i[m+n+j]*Math.sqrt(1-q):i[m+j]}}return c};
  const motore=ctx=>{
    const va=(p,v,t=.6)=>p.setTargetAtTime(v,ctx.currentTime,t),nodo=(v,a)=>{const g=ctx.createGain();g.gain.value=v;g.connect(a);return g};
    const uscita=ctx.createGain(),livello=ctx.createGain(),lim=ctx.createDynamicsCompressor();lim.threshold.value=-12;uscita.connect(livello).connect(lim).connect(ctx.destination);
    const ui=nodo(.8,uscita),S=SUONI_CREA(ctx,ui);
    /* ambiente e tappeto passano da qui: quando il tempo si ferma, o al chiuso, si ovattano */
    const fondo=nodo(1,uscita),filtro=ctx.createBiquadFilter();filtro.type='lowpass';filtro.frequency.value=16000;filtro.Q.value=.4;filtro.connect(fondo);
    const tg=nodo(0,filtro),T=SUONI_CREA(ctx,tg),amb={};let tap=null,tv=-1,annoT=0;
    const canale=k=>{if(amb[k])return amb[k];const c=amb[k]={v:0,g:nodo(0,REG[k]&&REG[k].dentro?fondo:filtro),p:ctx.createStereoPanner()};c.p.connect(c.g);
      prendi(k).then(b=>{const z=atob(b),u=new Uint8Array(z.length);for(let i=0;i<z.length;i++)u[i]=z.charCodeAt(i);return ctx.decodeAudioData(u.buffer)}).then(a=>{const s=ctx.createBufferSource();s.buffer=ciclo(ctx,a);s.loop=true;s.connect(c.p);s.start(0,Math.random()*s.buffer.duration);c.pronto=true}).catch(e=>console.warn('registrazione',e));return c};
    return {S,uscita,livello,ui,amb,fondo,filtro,va,tappeto:()=>tv,
      /* f = {fondo, filtro, t} modi della scena; anno 0..1 cambia il tappeto */
      metti(s,{anno=annoT,vol=1,taglio=16000,t=1}={}){annoT=anno;
        const [ver,g]=s.tappeto;if(g>0&&ver!==tv){if(tap)tap.ferma();tap=ver>=0?T.tappeto(ver):null;tv=ver}if(tap)tap.anno(anno);va(tg.gain,ver>=0?g:0,t*.6);
        const q={};s.voci.forEach(x=>{const y=q[x.reg]||(q[x.reg]={v:0,p:0});y.v+=x.v;y.p+=x.v*x.pan});
        Object.keys(q).forEach(k=>{if(q[k].v>0)canale(k)});
        for(const k in amb){const y=q[k],v=y?y.v:0;va(amb[k].g.gain,v,t);if(v)va(amb[k].p.pan,y.p/v,.6)}
        va(fondo.gain,vol,.35);va(filtro.frequency,taglio,.3)},
      zitto(){va(tg.gain,0,.15);for(const k in amb)va(amb[k].g.gain,0,.15);if(tap){tap.ferma();tap=null;tv=-1}},
      livelli(m){va(livello.gain,K(m.generale),.05);va(ui.gain,.8*K(m.interfaccia),.05)},
      suona(m,id,r=0){const [ver,v]=m.ui[id];if(v>0)S.suona(id,ver,ctx.currentTime+.015+r,K(v))}}};
  window.BANCO={REG,UI,TAP,MISSIONI,BASE,leggi,scrivi,ascolta,completa,copia,K,scena,motore,arriva};
})();
