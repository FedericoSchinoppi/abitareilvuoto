/* SUONI DEL GAME creati via codice (Web Audio, nessun file). Ogni voce ha tre versioni: si ascoltano e si scelgono in suoni/prova.html.
   crea(ctx,uscita) → {suona(id,versione,quando,quanto), tappeto(versione) → {anno(0..1), ferma()}} */
window.SUONI_CREA=(ctx,uscita)=>{
  const R=ctx.sampleRate,rum=ctx.createBuffer(1,R*2,R);{const d=rum.getChannelData(0);let s=7;for(let i=0;i<d.length;i++){s=(s*16807)%2147483647;d[i]=s/1073741823.5-1}}
  /* riverbero corto: una stanza vuota */
  const eco=ctx.createConvolver(),L=R*2.2|0,ir=ctx.createBuffer(2,L,R);for(let c=0;c<2;c++){const d=ir.getChannelData(c);let s=11+c*97;for(let i=0;i<L;i++){s=(s*16807)%2147483647;d[i]=(s/1073741823.5-1)*Math.pow(1-i/L,3.2)}}eco.buffer=ir;
  const ecoG=ctx.createGain();ecoG.gain.value=.35;eco.connect(ecoG).connect(uscita);
  const invia=(n,r)=>{n.connect(uscita);if(r){const g=ctx.createGain();g.gain.value=r;n.connect(g).connect(eco)}};
  /* nota: f Hz (o [da,a]), t inizio, d durata, v volume, a attacco */
  const nota=(f,t,d,{tipo='sine',v=.2,a=.004,lp=0,r=0,pan=0,det=0}={})=>{const o=ctx.createOscillator(),g=ctx.createGain();o.type=tipo;o.detune.value=det;
    if(Array.isArray(f)){o.frequency.setValueAtTime(f[0],t);o.frequency.exponentialRampToValueAtTime(f[1],t+d*.9)}else o.frequency.value=f;
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v*vg,t+a);g.gain.exponentialRampToValueAtTime(.0001,t+d);let u=o;
    if(lp){const b=ctx.createBiquadFilter();b.type='lowpass';b.frequency.value=lp;u.connect(b);u=b}u.connect(g);let e=g;if(pan){const p=ctx.createStereoPanner();p.pan.value=pan;g.connect(p);e=p}
    invia(e,r);o.start(t);o.stop(t+d+.05)};
  /* fruscio: rumore filtrato da f0 a f1 */
  const fruscio=(f0,f1,t,d,{v=.2,q=1,a=.01,tipo='bandpass',r=0}={})=>{const o=ctx.createBufferSource(),b=ctx.createBiquadFilter(),g=ctx.createGain();o.buffer=rum;o.loop=true;b.type=tipo;b.Q.value=q;
    b.frequency.setValueAtTime(f0,t);b.frequency.exponentialRampToValueAtTime(f1,t+d);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v*vg,t+Math.min(a,d*.6));g.gain.exponentialRampToValueAtTime(.0001,t+d);
    o.connect(b).connect(g);invia(g,r);o.start(t,(f0*.00137)%1.5);o.stop(t+d+.05)};
  /* volumi pareggiati (misurati): ogni versione della stessa voce suona forte uguale */
  const VOL={notizia1:[1.58,1.78,0.79],notizia2:[2.51,1.26,2.82],scelta:[1.41,3.98,0.63],schedaSu:[2.24,2.24,2.0],schedaGiu:[2.24,2.24,2.24],tasto:[1.41,2.82,0.63],documento:[1.58,3.16,1.12],personaggio:[1.58,3.55,0.89,0.73,4.12,1.32],missione:[0.71,1.0,0.89],completata:[0.89,4.47,1.0],anno:[1.41,3.16,0.56],
    entra:[0.76,2.37,0.92],fonte:[2.09,3.24,0.95],fonteChiusa:[1.15,1.76,0.41],chiama:[2.34,3.55,0.93],bloccato:[2.11,3.85,0.94],secchio:[0.68,4.68,1.93],ramo:[6.10,3.43,0.88],inventario:[3.05,3.51,0.98],anteprima:[2.11,3.31,1.19],barra:[1.24,3.67,1.08],finale:[0.62,3.76,0.75],badge:[0.89,5.25,2.29],ascensore:[0.73,3.13,0.89],trascina:[2.16,1.70,1.43]};let vg=1;
  const tac=(t,v=.2,f=2400)=>{fruscio(f,f*.6,t,.035,{v,q:1.2,a:.001});nota([f*.12,f*.06],t,.05,{v:v*.8})};
  const HZ=m=>440*Math.pow(2,(m-69)/12);
  /* tieni: suono che resta acceso d secondi (motore, rumore); f = Hz dell'oscillatore, senza f è rumore; bp/bp1 filtro che scorre */
  const tieni=(t,d,{f=0,f1=0,tipo='sine',v=.1,a=.3,rel=.4,lp=0,bp=0,bp1=0,q=1,r=0,det=0}={})=>{let s;if(f){s=ctx.createOscillator();s.type=tipo;s.detune.value=det;s.frequency.setValueAtTime(f,t);if(f1)s.frequency.linearRampToValueAtTime(f1,t+d)}else{s=ctx.createBufferSource();s.buffer=rum;s.loop=true}
    const g=ctx.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v*vg,t+a);g.gain.setValueAtTime(v*vg,t+d-rel);g.gain.linearRampToValueAtTime(0,t+d);let u=s;
    if(lp||bp){const b=ctx.createBiquadFilter();b.type=lp?'lowpass':'bandpass';b.Q.value=q;b.frequency.setValueAtTime(lp||bp,t);if(bp1)b.frequency.linearRampToValueAtTime(bp1,t+d);u.connect(b);u=b}
    u.connect(g);invia(g,r);f?s.start(t):s.start(t,Math.random());s.stop(t+d+.05)};
  /* campana: parziali non armoniche che si spengono a tempi diversi */
  const campana=(f,t,d,v=.1,r=.7)=>[[1,1],[2.4,.5],[3,.35],[4.2,.22],[5.4,.12]].forEach(([k,w],i)=>nota(f*k,t,d/(1+i*.6),{v:v*w,a:.002,r}));
  const rnd=(a,b)=>a+Math.random()*(b-a);
  const K={
    /* notizia importante: ferma il tempo */
    notizia1:[t=>{for(let i=0;i<4;i++)tac(t+i*.055,.16,2600);nota(HZ(76),t+.26,.5,{tipo:'triangle',v:.16,r:.5});nota(HZ(71),t+.38,.8,{tipo:'triangle',v:.16,r:.6})},
      t=>{[76,83].forEach((m,i)=>{nota(HZ(m),t+i*.13,.75,{tipo:'triangle',v:.16,r:.5});nota(HZ(m+12),t+i*.13,.25,{tipo:'square',v:.018})})},
      t=>{nota([130,52],t,.32,{v:.42});fruscio(900,300,t,.12,{v:.3,q:.7,a:.002});fruscio(3000,5200,t+.16,.22,{v:.07,q:.8,a:.08});nota(HZ(64),t+.2,.9,{tipo:'triangle',v:.09,r:.7})}],
    /* notizia secondaria: appena un cenno */
    notizia2:[t=>{tac(t,.1,2800);tac(t+.07,.07,2800)},t=>nota(HZ(83),t,.28,{tipo:'triangle',v:.1,r:.35}),t=>fruscio(2200,4600,t,.2,{v:.09,q:.9,a:.07})],
    scelta:[t=>{nota(HZ(64),t,1.1,{tipo:'triangle',v:.13,r:.6});nota(HZ(69),t+.14,1.1,{tipo:'triangle',v:.13,r:.6});nota(HZ(74),t+.28,1.5,{tipo:'triangle',v:.13,r:.8})},
      t=>{[0,.11,.22].forEach((d,i)=>nota(HZ([67,67,73][i]),t+d,i===2?.7:.12,{tipo:'square',v:.045,lp:2600,r:.4}))},
      t=>{nota(HZ(45),t,1.6,{v:.24,a:.05,r:.5});[69,76,81].forEach((m,i)=>nota(HZ(m),t+.1,1.6,{v:.06,a:.15,r:.8,pan:i*.5-.5}))}],
    schedaSu:[t=>fruscio(500,2600,t,.26,{v:.16,q:.8,a:.1}),t=>[57,64,69].forEach((m,i)=>nota(HZ(m),t+i*.045,.13,{tipo:'square',v:.035,lp:2400,r:.2})),t=>{fruscio(1400,3800,t,.17,{v:.13,q:.7,a:.05});tac(t+.17,.12,1500)}],
    schedaGiu:[t=>fruscio(2400,450,t,.24,{v:.12,q:.8,a:.05}),t=>[69,64,57].forEach((m,i)=>nota(HZ(m),t+i*.045,.12,{tipo:'square',v:.028,lp:2000,r:.2})),t=>{fruscio(3000,900,t,.15,{v:.1,q:.7,a:.03});tac(t+.14,.09,900)}],
    tasto:[t=>tac(t,.15,2000),t=>nota([520,700],t,.07,{tipo:'square',v:.04,lp:3000}),t=>{nota([240,120],t,.07,{v:.25});fruscio(3200,2000,t,.025,{v:.1,a:.001})}],
    documento:[t=>{fruscio(1500,4200,t,.2,{v:.14,q:.7,a:.06});[72,79].forEach((m,i)=>nota(HZ(m),t+.16+i*.09,.5,{tipo:'triangle',v:.12,r:.5}))},
      t=>[72,76,79,84].forEach((m,i)=>nota(HZ(m),t+i*.06,i===3?.4:.12,{tipo:'square',v:.04,lp:3600,r:.4})),
      t=>{tac(t,.16,1800);fruscio(2600,1200,t+.05,.2,{v:.11,q:.6,a:.04});nota(HZ(67),t+.1,.7,{v:.14,r:.5})}],
    personaggio:[t=>[60,67,72,76].forEach((m,i)=>nota(HZ(m),t+i*.11,1.3,{tipo:'triangle',v:.12,r:.7,pan:i*.3-.45})),t=>[60,64,67,72,79].forEach((m,i)=>nota(HZ(m),t+i*.07,i===4?.6:.1,{tipo:'square',v:.04,lp:3200,r:.4})),
      t=>{fruscio(400,3200,t,.5,{v:.13,q:.8,a:.35});[65,72,77].forEach(m=>nota(HZ(m),t+.4,1.6,{v:.1,a:.03,r:.8}))},
      /* più vivaci (20 dicembre) */
      t=>{[60,64,67,72,76,79].forEach((m,i)=>nota(HZ(m),t+i*.065,.35,{tipo:'triangle',v:.12,r:.4,pan:i*.18-.45}));[72,76,79,84].forEach((m,i)=>nota(HZ(m),t+.46,1.3,{tipo:'triangle',v:.08,r:.8,pan:i*.3-.45}));nota(HZ(48),t+.46,1,{v:.25,a:.01});tac(t+.46,.1,3000)},
      t=>[[0,72],[.09,76],[.18,79],[.32,84],[.39,79],[.47,84],[.58,88]].forEach(([d,m],i)=>nota(HZ(m),t+d,i===6?.55:.07,{tipo:'square',v:.045,lp:3600,r:.4})),
      t=>{[84,88,91,96,91,96,100].forEach((m,i)=>nota(HZ(m),t+i*.06,.5,{v:.07,a:.002,r:.7,pan:(i%2?.4:-.4)}));[60,67,72].forEach(m=>nota(HZ(m),t+.38,1.5,{tipo:'triangle',v:.08,a:.05,r:.8}))}],
    missione:[t=>{nota([98,41],t,1.6,{v:.5,r:.5});fruscio(200,1800,t,1.1,{v:.09,q:.7,a:.8});[57,64,71].forEach((m,i)=>nota(HZ(m),t+.5+i*.16,2,{tipo:'triangle',v:.1,r:.9}))},
      t=>{[45,52,57,64,69,76].forEach((m,i)=>nota(HZ(m),t+i*.1,i===5?1.6:.2,{tipo:'square',v:.045,lp:1800+i*400,r:.6}));nota(HZ(33),t+.5,1.8,{v:.3,a:.03})},
      t=>{[220,347,521,783].forEach((f,i)=>nota(f,t,1.4-i*.25,{v:.13/(i+1),r:.9}));fruscio(700,200,t,.3,{v:.3,q:.6,a:.002});nota([80,45],t,.6,{v:.45});nota(HZ(50),t+.4,2.4,{v:.2,a:.5,r:.7})}],
    completata:[t=>{[60,64,67,74].forEach((m,i)=>nota(HZ(m),t+i*.15,2.2,{tipo:'triangle',v:.12,r:.9,pan:i*.3-.45}));nota(HZ(36),t+.45,2.2,{v:.25,a:.05})},
      t=>[67,72,76,79,84].forEach((m,i)=>nota(HZ(m),t+[0,.09,.18,.27,.45][i],i===4?1:.14,{tipo:'square',v:.045,lp:3600,r:.5})),
      t=>{nota([130,52],t,.3,{v:.4});fruscio(900,300,t,.12,{v:.26,q:.7,a:.002});[55,62,66,69].forEach(m=>nota(HZ(m),t+.25,2.4,{v:.08,a:.12,r:.9}))}],
    anno:[t=>tac(t,.07,1700),t=>nota(HZ(88),t,.06,{tipo:'square',v:.018,lp:4000}),t=>nota([180,110],t,.06,{v:.14})],
    /* ---- voci aggiunte il 20 dicembre ---- */
    /* box della missione che chiama */
    chiama:[t=>{for(let i=0;i<2;i++)for(let j=0;j<6;j++)nota(HZ(j%2?84:79),t+i*.42+j*.05,.07,{tipo:'triangle',v:.1,r:.3})},
      t=>[72,79,72,79,84].forEach((m,i)=>nota(HZ(m),t+i*.075,i===4?.35:.07,{tipo:'square',v:.04,lp:3000,r:.4})),
      t=>{fruscio(1800,1700,t,.3,{v:.06,q:4,a:.02});nota(HZ(76),t+.12,.6,{v:.13,r:.5});nota(HZ(83),t+.3,.9,{v:.13,r:.6})}],
    /* si entra in un'interazione della missione */
    entra:[t=>nota([420,900],t,.12,{v:.16}),t=>{nota(HZ(79),t,.05,{tipo:'square',v:.035,lp:3000});nota(HZ(86),t+.05,.08,{tipo:'square',v:.035,lp:3000})},t=>{nota([900,700],t,.08,{tipo:'triangle',v:.18});tac(t,.07,3000)}],
    /* interazione col lucchetto */
    bloccato:[t=>{tac(t,.2,3200);tac(t+.09,.16,2600);nota([190,150],t+.02,.18,{tipo:'square',v:.05,lp:900})},
      t=>{nota(HZ(52),t,.09,{tipo:'square',v:.05,lp:1500});nota(HZ(47),t+.11,.16,{tipo:'square',v:.05,lp:1500})},
      t=>{nota([150,90],t,.16,{v:.35});fruscio(700,300,t,.07,{v:.15,q:.8,a:.002})}],
    /* strofinare la foto: un granello ogni pochi centesimi di secondo mentre si trascina */
    trascina:[t=>{const f=rnd(3000,3800);fruscio(f,f*.8,t,.07,{v:.07,q:1.5,a:.02})},t=>{const f=rnd(750,950);fruscio(f,f*.8,t,.08,{v:.12,q:1,a:.02})},t=>{const f=rnd(1300,1700);fruscio(f,f*.75,t,.09,{v:.09,q:.6,a:.03,tipo:'lowpass'})}],
    /* foglia o ramo nel secchio */
    secchio:[t=>{nota([160,70],t,.25,{v:.4});fruscio(1200,400,t,.15,{v:.18,q:.7,a:.003})},
      t=>[76,69,62].forEach((m,i)=>nota(HZ(m),t+i*.05,.08,{tipo:'square',v:.04,lp:2500})),
      t=>{nota([420,260],t,.12,{tipo:'triangle',v:.2});nota([620,380],t+.07,.1,{tipo:'triangle',v:.12});fruscio(2500,1500,t,.06,{v:.1,a:.002})}],
    /* il ramo rotto non si butta */
    ramo:[t=>[0,.16].forEach(d=>nota(HZ(45),t+d,.13,{tipo:'sawtooth',v:.05,lp:700})),
      t=>{nota(HZ(50),t,.1,{tipo:'square',v:.05,lp:1400});nota(HZ(44),t+.12,.22,{tipo:'square',v:.05,lp:1400})},
      t=>{fruscio(3000,800,t,.09,{v:.25,q:.9,a:.001});tac(t+.03,.2,1200);nota([120,60],t,.2,{v:.3})}],
    /* ascensore che sale: dura quanto la salita (4 secondi) e finisce col campanello del piano */
    ascensore:[t=>{nota([110,60],t,.22,{v:.3});tieni(t+.1,4,{f:55,tipo:'sawtooth',v:.05,lp:260,a:.6,rel:.6});tieni(t+.1,4,{f:55.7,tipo:'sawtooth',v:.04,lp:260,a:.6,rel:.6});tieni(t,4.1,{v:.05,lp:500,a:.5,rel:.5});nota(HZ(88),t+3.95,1.2,{v:.12,r:.5});nota(HZ(84),t+4.2,1.4,{v:.12,r:.6})},
      t=>{for(let i=0;i<10;i++)nota(HZ(48+i*2),t+i*.4,.12,{tipo:'square',v:.03,lp:2000});nota(HZ(84),t+4,.5,{tipo:'square',v:.04,lp:3600,r:.5})},
      t=>{tieni(t,4.1,{bp:300,bp1:900,q:2,v:.12,a:.4,rel:.5});[.6,1.7,2.5,3.3].forEach(d=>tac(t+d,.05,900));tieni(t,4.1,{f:80,f1:95,v:.06,a:.5,rel:.5});campana(HZ(81),t+4,1.4,.09)}],
    /* inventario */
    inventario:[t=>{fruscio(700,2600,t,.22,{v:.15,q:.7,a:.08});tac(t+.2,.12,1400)},
      t=>[64,71,76].forEach((m,i)=>nota(HZ(m),t+i*.05,i===2?.2:.08,{tipo:'square',v:.04,lp:3000,r:.3})),
      t=>{fruscio(300,900,t,.3,{v:.2,q:.8,a:.15,tipo:'lowpass'});nota([140,80],t+.28,.15,{v:.3})}],
    fonte:[t=>fruscio(2400,4200,t,.12,{v:.12,q:.8,a:.03}),t=>nota(HZ(84),t,.07,{tipo:'square',v:.035,lp:3500}),t=>{tac(t,.14,2200);nota(HZ(79),t+.02,.25,{tipo:'triangle',v:.08,r:.3})}],
    anteprima:[t=>{fruscio(600,3600,t,.28,{v:.14,q:1,a:.2});nota([300,600],t,.3,{v:.06})},
      t=>[72,76,79,84].forEach((m,i)=>nota(HZ(m),t+i*.04,i===3?.25:.05,{tipo:'square',v:.035,lp:3600,r:.3})),
      t=>{nota(HZ(84),t+.05,.6,{v:.1,r:.6});nota(HZ(91),t+.12,.5,{v:.05,r:.6});fruscio(3000,6000,t,.2,{v:.05,a:.1})}],
    fonteChiusa:[t=>{tac(t,.14,3000);tac(t+.08,.11,2400)},t=>{nota(HZ(55),t,.08,{tipo:'square',v:.04,lp:1500});nota(HZ(52),t+.09,.12,{tipo:'square',v:.04,lp:1500})},t=>nota([130,90],t,.12,{v:.3})],
    /* fine del gioco: le cinque schede si alzano (sconfitta di tutti) */
    finale:[t=>{[50,57,62,65].forEach((m,i)=>nota(HZ(m),t+i*.28,4.2,{tipo:'triangle',v:.1,a:.4,r:.9,pan:i*.3-.45}));nota(HZ(38),t,4.5,{v:.22,a:.6})},
      t=>[72,69,65,62,57].forEach((m,i)=>nota(HZ(m),t+i*.2,i===4?1.6:.16,{tipo:'square',v:.045,lp:2600,r:.6})),
      t=>{campana(HZ(57),t,3.5,.12,.9);campana(HZ(50),t+1.4,4.5,.12,.9);nota(HZ(38),t+1.4,4,{v:.18,a:.3})}],
    /* barra dei progressi arrivata in fondo */
    barra:[t=>{nota(HZ(79),t,.5,{tipo:'triangle',v:.12,r:.5});nota(HZ(86),t+.1,.8,{tipo:'triangle',v:.12,r:.6})},
      t=>[79,84,91].forEach((m,i)=>nota(HZ(m),t+i*.06,i===2?.35:.06,{tipo:'square',v:.04,lp:3600,r:.4})),
      t=>{nota(HZ(91),t,1.2,{v:.12,r:.6});nota(HZ(91)*2.76,t,.4,{v:.03,r:.6})}],
    /* compare la medaglia */
    badge:[t=>{[67,72,76].forEach((m,i)=>nota(HZ(m),t+i*.11,.16,{tipo:'triangle',v:.12,r:.5}));[72,76,79,84].forEach((m,i)=>nota(HZ(m),t+.36,1.8,{tipo:'triangle',v:.09,a:.01,r:.9,pan:i*.3-.45}));nota(HZ(48),t+.36,1.6,{v:.22,a:.01})},
      t=>[72,76,79,84,88,91].forEach((m,i)=>nota(HZ(m),t+i*.06,i===5?.55:.06,{tipo:'square',v:.045,lp:3600,r:.5})),
      t=>{fruscio(4000,9000,t,.6,{v:.06,a:.3});[88,93,96,100].forEach((m,i)=>nota(HZ(m),t+.1+i*.08,.9,{v:.06,a:.002,r:.8,pan:i*.3-.45}));nota(HZ(64),t+.1,1.6,{tipo:'triangle',v:.07,a:.05,r:.8})}]};

  /* TAPPETO: accordi lunghi che si muovono piano. y = 0 (anno 2000) … 1 (2026): da quinte vuote a un accordo pieno, poi freddo e sottile */
  const ACC=[[[38,45,50],[36,43,50],[41,48,53],[43,50,55]],[[38,45,53,57],[41,48,57,60],[36,43,52,59],[43,50,57,60]],[[38,45,52,61,64],[35,42,50,57,61],[40,47,54,62,66],[37,44,52,59,63]]];
  /* versioni: tipo e filtro dell'accordo, v volume voci, g volume di tutto, eco; pn/pg/pv/po/pd/pt = note sparse sopra (quante, ogni quanti secondi, volume, ottava, durata, timbro);
     wow = nastro che ondeggia (centesimi), crack = fruscio del disco, puls = battito ogni tot secondi, pat = ordine delle note sparse */
  const VT=[{tipo:'triangle',lp:[520,1100,1900],v:.05,eco:.6,g:.42,pn:2,pg:4.1,pv:.014},{tipo:'sawtooth',lp:[210,420,700],v:.042,eco:.4,g:.55,pn:2,pg:4.1,pv:.014},{tipo:'sine',lp:[1200,2400,4200],v:.06,eco:.9,g:.3,pn:5,pg:1.9,pv:.035},
    /* basi proposte il 20 dicembre */
    {tipo:'triangle',lp:[380,750,1300],v:.05,eco:.5,g:.46,wow:14,crack:.018,pn:3,pg:2.6,pv:.03,po:12,pd:1.8,pt:'triangle'},
    {tipo:'sine',lp:[600,1200,2000],v:.05,eco:.45,g:.35,puls:1.3,pn:6,pg:1.3,pv:.016,pd:.4,pt:'square',plp:1600,pr:.5},
    {tipo:'sine',lp:[900,1500,2400],v:.04,eco:1,g:.44,pn:8,pg:.95,pv:.032,po:36,pd:2.2,pat:[0,2,1,3,2,0,3,1]}];
  const tappeto=ver=>{const V=VT[ver];
    const bus=ctx.createGain(),lp=ctx.createBiquadFilter(),ev=ctx.createGain();bus.gain.value=0;bus.gain.linearRampToValueAtTime(V.g,ctx.currentTime+4);lp.type='lowpass';lp.Q.value=.6;lp.connect(bus);bus.connect(uscita);ev.gain.value=V.eco;bus.connect(ev).connect(eco);
    const lfo=ctx.createOscillator(),lg=ctx.createGain();lfo.frequency.value=.06;lg.gain.value=90;lfo.connect(lg).connect(lp.frequency);lfo.start();
    /* nastro: l'intonazione ondeggia piano; disco: fruscio continuo */
    let wg=null,wo=null,cr=null;if(V.wow){wo=ctx.createOscillator();wo.frequency.value=.45;wg=ctx.createGain();wg.gain.value=V.wow;wo.connect(wg);wo.start()}
    if(V.crack){cr=ctx.createBufferSource();cr.buffer=rum;cr.loop=true;const h=ctx.createBiquadFilter(),cg=ctx.createGain();h.type='highpass';h.frequency.value=2500;cg.gain.value=V.crack;cr.connect(h).connect(cg).connect(bus);cr.start()}
    let y=0,giro=0,pross=ctx.currentTime+.1,vivo=true;const mix=(a,x)=>x<.5?a[0]+(a[1]-a[0])*x*2:a[1]+(a[2]-a[1])*(x-.5)*2;lp.frequency.value=V.lp[0];
    const voce=(m,t,d,v,det,pan)=>{const o=ctx.createOscillator(),g=ctx.createGain(),p=ctx.createStereoPanner();o.type=V.tipo;o.frequency.value=HZ(m);o.detune.value=det;p.pan.value=pan;if(wg)wg.connect(o.detune);
      g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+d*.4);g.gain.setValueAtTime(v,t+d*.6);g.gain.linearRampToValueAtTime(0,t+d);o.connect(g).connect(p).connect(lp);o.start(t);o.stop(t+d+.1)};
    const programma=fino=>{while(vivo&&pross<fino){const A=ACC[y<.25?0:y<.72?1:2][giro%4],D=13;
        A.forEach((m,i)=>{const v=V.v*(i===0?1.5:1)*(y>.72&&i>2?.6:1);voce(m,pross,D,v,-5,-.35+i*.15);voce(m,pross,D,v*.8,6,.35-i*.15)});
        /* cantieri (2006-2018): un battito lontano */
        if(y>.2&&y<.75)for(let i=0;i<4;i++)nota([62,38],pross+i*2.4,.5,{v:.1,a:.01});
        /* battito: due colpi morbidi, come un cuore */
        if(V.puls)for(let k=0;k*V.puls<D*.62;k++){const tt=pross+k*V.puls;nota([95,48],tt,.32,{v:.11,a:.004});if(k%2===0)nota([95,48],tt+.26,.25,{v:.06,a:.004})}
        /* disco: qualche crepitio */
        if(V.crack)for(let k=0;k<5;k++)fruscio(5200,4000,pross+Math.random()*D*.62,.012,{v:.05,a:.001});
        for(let i=0;i<V.pn;i++){const ix=V.pat?giro+V.pat[i%V.pat.length]:giro+i;
          nota(HZ(A[ix%A.length]+(V.po||24)+(y>.72?12:0)),pross+1.2+i*V.pg,V.pd||3.2,{tipo:V.pt||'sine',v:V.pv,a:.02,r:V.pr||.9,lp:V.plp||0,pan:(i%2?1:-1)*.5})}
        pross+=D*.62;giro++}};
    programma(ctx.currentTime+9);const tm=ctx instanceof OfflineAudioContext?0:setInterval(()=>programma(ctx.currentTime+9),1500);
    return {anno(v){y=Math.max(0,Math.min(1,v));lp.frequency.setTargetAtTime(mix(V.lp,y),ctx.currentTime,2)},fino:programma,ferma(){vivo=false;clearInterval(tm);bus.gain.cancelScheduledValues(ctx.currentTime);bus.gain.setTargetAtTime(0,ctx.currentTime,.5);setTimeout(()=>{try{lfo.stop();wo&&wo.stop();cr&&cr.stop();bus.disconnect();ev.disconnect()}catch(_){}},4000)}}};
  return {suona:(id,ver=0,t,k=1)=>{vg=((VOL[id]&&VOL[id][ver])||1)*k;K[id][ver](t||ctx.currentTime+.02);vg=1},tappeto,voci:Object.keys(K)};
};
