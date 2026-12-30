# Exécuté par tab_patch.py (variables s et rep déjà définies).
# Étapes d'itinéraire avec les stations de montée et de descente ; détail du bloc « Partez dans ».

rep('steps.push({k:"pt",t,dur:d,', 'steps.push({k:"pt",t,ta:ndt(s.arrival_date_time),dur:d,')
rep('if(d>=60) steps.push({k:"transfer",t,dur:d}); }', 'if(d>=60) steps.push({k:"transfer",t,dur:d,to:(s.to||{}).name}); }')

rep("""if(s.k==="pt"){ main=stepIcon(s)+" "+badge2(s)+" vers "+esc(s.dir); sub=esc(s.from)+" → "+esc(s.to)+(s.stops?" · "+s.stops+" arrêt"+(s.stops>1?"s":""):""); }""",
    """if(s.k==="pt"){ main='Monter à <b>'+esc(s.from)+'</b><span class="ln">'+badge2(s)+' direction '+esc(s.dir)+'</span>'; sub='Descendre à <b>'+esc(s.to)+'</b>'+(s.ta?' à '+fmtT.format(s.ta):'')+(s.stops?' · '+s.stops+' arrêt'+(s.stops>1?'s':''):''); }""")
rep("""else if(s.k==="walk"){ main="🚶 Marcher "+mins(s.dur); sub=s.to?"jusqu'à "+esc(s.to):""; }""",
    """else if(s.k==="walk"){ main="Marcher "+mins(s.dur)+(s.to?" jusqu'à <b>"+esc(s.to)+"</b>":""); sub=""; }""")
rep("""else if(s.k==="bike"){ main="🚲 Vélib' "+mins(s.dur); sub=s.to?"jusqu'à "+esc(s.to):""; }""",
    """else if(s.k==="bike"){ main="Vélib' "+mins(s.dur)+(s.to?" jusqu'à <b>"+esc(s.to)+"</b>":""); sub=""; }""")
rep("""else if(s.k==="transfer"){ main="🔁 Correspondance à pied, "+mins(s.dur); }""",
    """else if(s.k==="transfer"){ main="Correspondance à pied, "+mins(s.dur)+(s.to?" jusqu'à <b>"+esc(s.to)+"</b>":""); }""")
rep("""const lab={metro:"🚇 Métro",rer:"🚆 RER",bike:"🚲 Vélib'"}[kind];""",
    """const lab={metro:"🚇 Métro",rer:"🚆 RER",bike:"🚲 Vélib'",hub:"Vers Châtelet-Les Halles"}[kind];""")

rep("function renderHero(){\n  if(hubHero()) return;", """let hubShown=[];
function openHub(i){
  const j=hubShown[i]; if(!j) return;
  const g=store.get("geo",null);
  lastRoute={name:"Châtelet-Les Halles",R:{hub:j},from:g?{coord:{lat:g.lat,lon:g.lon}}:null,to:null};
  const lm=Math.round((j.dep-Date.now())/60000);
  live.hidden=true; routeEl.hidden=false;
  routeEl.innerHTML=routeHead("Châtelet-Les Halles",(i===0?"Itinéraire le plus rapide":"Autre itinéraire")+" · depuis la tablette, temps réel")+
    '<div class="routes one"><div class="rc win"><div class="rd">'+dtxt(j.dur)+'</div>'+
    '<div class="rt">Départ <b>'+fmtT.format(j.dep)+'</b>'+(lm>0?' (dans '+lm+' min)':'')+' · arrivée <b>'+fmtT.format(j.arr)+'</b> · '+(j.transfers?j.transfers+' correspondance'+(j.transfers>1?'s':''):'sans correspondance')+'</div>'+
    stepsHTML(j)+'<button class="take-btn" type="button" data-take="hub">Emporter sur mon téléphone</button></div></div>';
  armRouteIdle();
}
$("#best").addEventListener("click",()=>{ if(hubShown.length) openHub(0); });
$("#next3").addEventListener("click",e=>{ const c=e.target.closest("[data-hj]"); if(c) openHub(+c.dataset.hj); });
function renderHero(){
  hubShown=[];
  if(hubHero()) return;""")

rep("  const b=js[0], f=pt(b), nb=b.transfers;", "  hubShown=js.slice(0,4);\n  const b=js[0], f=pt(b), nb=b.transfers;")
rep("""+')</div>';\n  $("#next3")""", """+') · <u>Voir le détail</u></div>';\n  $("#next3")""")
rep("""$("#next3").innerHTML=js.slice(1,4).map(j=>{ const x=pt(j);""", """$("#next3").innerHTML=js.slice(1,4).map((j,k)=>{ const x=pt(j), i=k+1;""")
rep("""return '<div class="chip"><span class="t">'+lm(j)""", """return '<div class="chip" data-hj="'+i+'"><span class="t">'+lm(j)""")

rep(".best .where b{font-weight:600}", """.best .where b{font-weight:600}
#best,#next3 .chip{cursor:pointer}
.routes.one{grid-template-columns:minmax(0,680px)}
.steps b{color:var(--ink);font-weight:600}
.steps .ln{display:block;margin:4px 0 2px}
.steps .sub{font-size:13px;margin-top:2px}
.steps li{grid-template-columns:48px minmax(0,1fr)}""")

# Vélib' proposé seulement s'il reste un vélo électrique dans une des stations suivies
rep("""const st=(state.velib||[]).filter(v=>v&&v.coord&&v.ok!==false&&(v.mech+v.eb)>0).sort((a,b)=>(b.mech+b.eb)-(a.mech+a.eb))[0];
  if(!st) return {none:"Aucun vélo disponible dans vos stations Vélib' pour le moment."};""",
    """const st=(state.velib||[]).filter(v=>v&&v.coord&&v.ok!==false&&v.eb>0).sort((a,b)=>b.eb-a.eb)[0];
  if(!st) return null;""")
rep("""+card("bike","Vélib'","🚲",R.bike)+""", """+(R.bike&&R.bike.arr?card("bike","Vélib' électrique","🚲",R.bike):"")+""")

# Alerte rouge sur l'écran Transports : plantes à arroser aujourd'hui
rep('''        <div class="hero">''', '''        <button type="button" class="plalert" id="plAlert" hidden></button>
        <div class="hero">''')
rep("  renderHero(); renderStamp(); renderWx(); fitTransit();", "  renderHero(); renderStamp(); renderWx(); renderPlAlert(); fitTransit();")
rep("function fitTransit(){", """function renderPlAlert(){
  const el=$("#plAlert"); if(!el) return;
  const due=PLANTS.filter(p=>plStatus(p).lv==="due").map(p=>p.name);
  const was=el.hidden;
  el.hidden=!due.length;
  el.innerHTML=due.length?'<b>À arroser aujourd\\'hui :</b> '+esc(due.join(", "))+'<span class="go2">Ouvrir Plantes ›</span>':"";
  if(was!==el.hidden&&page===0) fitTransit();
}
$("#plAlert").addEventListener("click",()=>goPage(2));
function fitTransit(){""")
rep("  plSave(); renderPlants();\n});", "  plSave(); renderPlants(); renderPlAlert();\n});")
rep("function goPage(p){ const was=page; page=p;", "function goPage(p){ const was=page; page=p; if(p===0) setTimeout(()=>{ renderPlAlert(); fitTransit(); },0);")
rep(".best .where b{font-weight:600}", """.best .where b{font-weight:600}
.plalert{display:block;width:100%;box-sizing:border-box;text-align:left;margin:0 0 10px;padding:9px 16px;border:2px solid var(--beni);border-radius:var(--r);background:#FBEDE8;color:var(--beni);font-size:15px}
.plalert b{font-weight:700}
.plalert .go2{float:right;font-size:13px;font-weight:600}
.plalert[hidden]{display:none}""")

# Plantes à arroser : ligne sur fond noir
rep(".plalert[hidden]{display:none}", """.plalert[hidden]{display:none}
.plr.due th,.plr.due td{background:var(--ink);color:var(--paper);border-top-color:var(--ink)}
.pltab .plr.due .pln{color:var(--paper)}
.plr.due .pln .car{border-left-color:var(--paper)}
.plr.due.open .pln .car{border-left-color:transparent;border-top-color:var(--paper)}
.plr.due .pls.due{background:var(--beni);color:#fff}
.plr.due .tag{background:rgba(255,255,255,.15);color:var(--paper)}
.plr.due .ck label{background:var(--paper);color:var(--ink);border-color:var(--paper)}""")

# Fenêtres (réglages, QR codes) affichées en pleine page : sur Firefox 52 elles ne restaient pas au-dessus
# de l'écran et le bouton Enregistrer devenait inaccessible. Pendant qu'une fenêtre est ouverte, on masque
# l'application et la page défile normalement.
rep('''<form class="set" id="setForm" method="dialog">
    <h2>Réglages</h2>''', '''<form class="set" id="setForm" method="dialog">
    <div class="sethead"><h2>Réglages</h2><button type="button" class="btn" data-proxy="cancel">Annuler</button><button type="button" class="btn pri" data-proxy="save">Enregistrer</button></div>''')
rep("/* ---------- Démarrage ---------- */", """/* ---------- Fenêtres en pleine page ---------- */
(function(){
  const ds=[].slice.call(document.querySelectorAll("dialog"));
  let y=0;
  const sync=()=>{
    /* Seule la fenêtre ouverte s'affiche : sur Firefox 52, les fenêtres fermées restaient visibles dans la page */
    ds.forEach(d=>{ d.style.display=d.hasAttribute("open")?"":"none"; });
    const open=ds.some(d=>d.hasAttribute("open")), r=document.documentElement, was=r.classList.contains("dlgmode");
    if(open&&!was){ y=window.pageYOffset||0; r.classList.add("dlgmode"); window.scrollTo(0,0); }
    if(!open&&was){ r.classList.remove("dlgmode"); window.scrollTo(0,0); setTimeout(()=>{ if(page===0) fitTransit(); },50); }
  };
  try{ const mo=new MutationObserver(sync); ds.forEach(d=>mo.observe(d,{attributes:true,attributeFilter:["open"]})); }catch(e){ setInterval(sync,500); }
  sync();
})();
$("#setForm").addEventListener("click",e=>{
  const b=e.target.closest("[data-proxy]"); if(!b) return;
  if(b.dataset.proxy==="save") $("#saveSet").click();
  else { const c=$('#setForm .actions button[value="cancel"]'); if(c) c.click(); else { try{ dlg.close(); }catch(_){ dlg.removeAttribute("open"); } } }
});

/* ---------- Démarrage ---------- */""")
rep(".best .where b{font-weight:600}", """.best .where b{font-weight:600}
html.dlgmode,html.dlgmode body{overflow:auto!important;height:auto!important}
html.dlgmode .app,html.dlgmode .toast,html.dlgmode dialog+.backdrop,html.dlgmode ._dialog_overlay{display:none!important}
html.dlgmode dialog[open]{position:static!important;display:block!important;top:auto!important;left:auto;right:auto;transform:none!important;width:auto!important;max-width:820px!important;max-height:none!important;height:auto!important;margin:0 auto!important;border-radius:0!important;overflow:visible!important}
html.dlgmode body{background:var(--card)}
.sethead{display:flex;align-items:center}
.sethead h2{flex:1}
.sethead .btn{margin-left:10px}
dialog:not([open]){display:none!important}
.set input,.set select,.set textarea{box-sizing:border-box;max-width:100%}""")

# Météo : à partir de 21 h, température et ressenti du moment, puis min/max, temps et pluie de demain
rep('"&daily=temperature_2m_max,temperature_2m_min&past_days=14', '"&daily=temperature_2m_max,temperature_2m_min,weather_code&past_days=14')
rep("const tmax={}, tmin={}; (D.time||[]).forEach((d,i)=>{ tmax[d]=D.temperature_2m_max[i]; tmin[d]=D.temperature_2m_min[i]; });",
    "const tmax={}, tmin={}, dcode={}; (D.time||[]).forEach((d,i)=>{ tmax[d]=D.temperature_2m_max[i]; tmin[d]=D.temperature_2m_min[i]; dcode[d]=D.weather_code?D.weather_code[i]:null; });")
rep("x<now+36*3600000", "x<now+48*3600000")
rep("wx={at:now, days, tmax, tmin, rain:keep,", "wx={at:now, days, tmax, tmin, dcode, rain:keep,")
rep("  const k=dkey(Date.now()), c=wx.cur, w=WMO(+c.code), night=c.day===0&&(+c.code<=1);", """  if(new Date().getHours()>=21){
    const c0=wx.cur, k2=dkey(Date.now()+86400000), r0=v=>v==null?"–":Math.round(v);
    const dc=wx.dcode&&wx.dcode[k2]!=null?WMO(+wx.dcode[k2])[1]:"";
    const tm=(wx.rain||[]).filter(r=>r[0].slice(0,10)===k2&&+r[0].slice(11,13)>=6);
    const wet2=tm.find(r=>r[1]>=50);
    const rain2=wet2?"Pluie probable vers "+(+wet2[0].slice(11,13))+" h ("+wet2[1]+" %)":tm.length?"Pas de pluie prévue":"Pluie : prévision indisponible";
    el.innerHTML='<div class="wxm"><span class="wxt">'+r0(c0.t)+'°<small>ressenti '+r0(c0.app)+'°</small></span></div>'+
      '<div class="wxd"><b>Demain'+(dc?' : '+esc(dc):'')+'</b><span>Min '+r0(wx.tmin&&wx.tmin[k2])+'° · max '+r0(wx.tmax&&wx.tmax[k2])+'°</span></div>'+
      '<div class="wxd"><b>'+(tm.length?'Demain : '+esc(rain2.charAt(0).toLowerCase()+rain2.slice(1)):'Pluie de demain : prévision indisponible')+'</b></div>';
    return;
  }
  const k=dkey(Date.now()), c=wx.cur, w=WMO(+c.code), night=c.day===0&&(+c.code<=1);""")

# ---------- Frise de suivi du premier transport (Partez dans › détail, cartes Métro et RER) ----------
# Petits carrés = arrêts ; le véhicule (dessin aux couleurs de la ligne) saute de carré en carré toutes les 30 s.
# Aucune animation ; ne tourne que tant que la frise est affichée.
rep('steps.push({k:"pt",t,ta:ndt(s.arrival_date_time),dur:d,',
    'steps.push({k:"pt",t,ta:ndt(s.arrival_date_time),dur:d,vj:((s.links||[]).find(x=>x.type==="vehicle_journey")||{}).id||null,fromSP:((s.from||{}).stop_point||{}).id||null,fromSA:(((s.from||{}).stop_point||{}).stop_area||{}).id||null,')
rep("""stepsHTML(j)+'<button class="take-btn" type="button" data-take="'+key+'">""",
    """(key!=="bike"?'<div class="frz" data-fz="'+key+'" hidden></div>':'')+stepsHTML(j)+'<button class="take-btn" type="button" data-take="'+key+'">""")
rep("vtcHTML(name,from,to)+'</div>';", "vtcHTML(name,from,to)+'</div>';\n  fzStart({metro:R.metro,rer:R.rer});")
rep("""stepsHTML(j)+'<button class="take-btn" type="button" data-take="hub">""", """'<div class="frz" data-fz="hub" hidden></div>'+stepsHTML(j)+'<button class="take-btn" type="button" data-take="hub">""")
rep("""Emporter sur mon téléphone</button></div></div>';
  armRouteIdle();""", """Emporter sur mon téléphone</button></div></div>';
  fzStart({hub:j});
  armRouteIdle();""")
rep("function closeRoute(){\n  closeTake();", "function closeRoute(){\n  fzStop();\n  closeTake();")
rep("let hubShown=[];", r"""let FZ={}, fzT=null;
function fzStop(){ FZ={}; clearInterval(fzT); fzT=null; }
const fzKind=m=>/m[ée]tro|tram|rer|train|transilien|rapid|local/.test(m)?"metro":"bus"; /* RER : même rame que le métro, à la couleur de sa ligne */
const fzSec=x=>{ const s=String(x||""); return s.length>=4?(+s.slice(0,2))*3600+(+s.slice(2,4))*60+(+s.slice(4,6)||0):null; };
async function fzLoad(f){
  const j=await primGet(NAV+"/vehicle_journeys/"+encodeURIComponent(f.p.vj)+"?depth=2");
  const st=(((j.vehicle_journeys||[])[0]||{}).stop_times||[]).map(x=>{ const sp=x.stop_point||{};
    return {id:sp.id||"",sa:(sp.stop_area||{}).id||"",name:sp.name||"",sec:fzSec(x.departure_time||x.arrival_time)}; }).filter(x=>x.sec!=null);
  let i=f.p.fromSP?st.findIndex(x=>x.id===f.p.fromSP):-1;
  if(i<0&&f.p.fromSA) i=st.findIndex(x=>x.sa===f.p.fromSA);
  if(i<0) i=st.findIndex(x=>normD(x.name)===normD(f.p.from));
  if(i<0) throw new Error("introuvable");
  const ref=f.p.t?f.p.t.getTime():Date.now(), mid=sod(ref);
  st.forEach(x=>{ let t=mid+x.sec*1000; if(t-ref>12*3600000) t-=DAY; if(ref-t>12*3600000) t+=DAY; x.t=t; });
  const delay=/RealTime/i.test(f.p.vj)?0:ref-st[i].t;
  f.stops=st.slice(0,i+1).map(x=>({name:x.name,t:x.t+delay})); f.err=null;
}
function fzSVG(kind,c){
  const W='#FFFFFF', K='#2A2925';
  if(kind==="bus") return '<svg viewBox="0 0 40 26" width="36" height="24"><rect x="2" y="2" width="36" height="18" rx="4" fill="'+c+'"/>'+
    '<rect x="5" y="5" width="7" height="6" rx="1" fill="'+W+'"/><rect x="14" y="5" width="7" height="6" rx="1" fill="'+W+'"/><rect x="23" y="5" width="7" height="6" rx="1" fill="'+W+'"/><rect x="32" y="5" width="4" height="10" rx="1" fill="'+W+'"/>'+
    '<circle cx="10" cy="21" r="3.6" fill="'+K+'" stroke="'+W+'" stroke-width="1.5"/><circle cx="30" cy="21" r="3.6" fill="'+K+'" stroke="'+W+'" stroke-width="1.5"/></svg>';
  if(kind==="metro"){ let ties=''; for(let x=2;x<40;x+=6) ties+='<rect x="'+x+'" y="26" width="2.4" height="2" fill="'+K+'"/>';
    return '<svg viewBox="0 0 40 28" width="36" height="25"><rect x="2" y="2" width="36" height="17" rx="2" fill="'+c+'"/>'+
    '<rect x="5" y="5" width="6" height="6" rx="1" fill="'+W+'"/><rect x="13" y="5" width="6" height="6" rx="1" fill="'+W+'"/><rect x="21" y="5" width="6" height="6" rx="1" fill="'+W+'"/><rect x="29" y="5" width="6" height="6" rx="1" fill="'+W+'"/>'+
    '<rect x="2" y="14" width="36" height="1.6" fill="'+W+'" opacity=".5"/>'+
    '<circle cx="8" cy="21.6" r="2.4" fill="'+K+'"/><circle cx="14" cy="21.6" r="2.4" fill="'+K+'"/><circle cx="26" cy="21.6" r="2.4" fill="'+K+'"/><circle cx="32" cy="21.6" r="2.4" fill="'+K+'"/>'+
    '<rect x="0" y="24.2" width="40" height="1.8" fill="'+K+'"/>'+ties+'</svg>'; }
  return '<svg viewBox="0 0 52 26" width="46" height="23"><path d="M2 5h36c7 0 12 6 12 13v2H2z" fill="'+c+'"/>'+
    '<rect x="5" y="8" width="6" height="5" rx="1" fill="'+W+'"/><rect x="14" y="8" width="6" height="5" rx="1" fill="'+W+'"/><rect x="23" y="8" width="6" height="5" rx="1" fill="'+W+'"/><path d="M33 8h5c4 0 7 3 8 6H33z" fill="'+W+'"/>'+
    '<rect x="2" y="15" width="48" height="1.6" fill="'+W+'" opacity=".55"/><circle cx="8" cy="22" r="2.8" fill="'+K+'"/><circle cx="18" cy="22" r="2.8" fill="'+K+'"/><circle cx="34" cy="22" r="2.8" fill="'+K+'"/><circle cx="44" cy="22" r="2.8" fill="'+K+'"/></svg>';
}
function fzRender(key){
  const f=FZ[key], el=routeEl.querySelector('[data-fz="'+key+'"]'); if(!el) return;
  if(!f||f.err){ el.hidden=true; el.innerHTML=""; return; }
  el.hidden=false;
  if(!f.stops){ el.innerHTML='<div class="fzh">'+badge2(f.p)+' Recherche du véhicule…</div>'; return; }
  const now=Date.now(), S=f.stops, me=S.length-1, c=f.p.color||"#3E5774", kind=fzKind(f.p.mode);
  let v=-1; S.forEach((x,i)=>{ if(x.t<=now+15000) v=i; });
  const left=me-v, mins=Math.max(0,Math.round((S[me].t-now)/60000));
  let head;
  if(v>=me) head='<b>À l\'arrêt '+esc(S[me].name)+'</b> (ou tout juste passé)';
  else if(v<0) head='Pas encore parti du terminus · passe à <b>'+esc(S[me].name)+'</b> dans <b>'+me+' arrêt'+(me>1?'s':'')+'</b> (environ '+mins+' min)';
  else head='Arrive à <b>'+esc(S[me].name)+'</b> dans <b>'+left+' arrêt'+(left>1?'s':'')+'</b> (environ '+mins+' min)';
  const N=key==="hub"?12:8, a=Math.max(0,me-N+1), n=me-a+1, pos=i=>n>1?(i/(n-1)*100):100;
  let sq='';
  for(let i=0;i<n;i++){ const g=a+i, done=g<=v, isMe=i===n-1;
    sq+='<i class="sq'+(isMe?' me':'')+'" style="left:'+pos(i).toFixed(2)+'%;border-color:'+c+';background:'+(done?c:'#FFFFFF')+'"></i>'; }
  const vp=v<a?0:pos(v-a);
  el.innerHTML='<div class="fzh">'+badge2(f.p)+' '+head+'</div>'+
    '<div class="fzt'+(kind==="train"?' tr':'')+'"><div class="fzl" style="background:'+c+'"></div>'+sq+
    (a>0?'<span class="fzmore">+'+a+'</span>':'')+'<span class="fzv" style="left:'+vp.toFixed(2)+'%">'+fzSVG(kind,c)+'</span></div>'+
    '<div class="fzn"><span>'+esc(S[a].name)+'</span><span class="me">'+esc(S[me].name)+'</span></div>';
}
function fzStart(map){
  fzStop();
  Object.keys(map).forEach(k=>{ const j=map[k]; if(!j||!j.steps) return; const p=j.steps.find(x=>x.k==="pt"); if(p&&p.vj) FZ[k]={p,stops:null,err:null}; });
  const keys=Object.keys(FZ); if(!keys.length) return;
  const mine=FZ;
  const run=()=>{
    if(FZ!==mine) return;
    if(routeEl.hidden){ fzStop(); return; }
    keys.forEach(k=>{ const f=mine[k]; fzLoad(f).catch(e=>{ if(!f.stops) f.err=e; }).then(()=>{ if(FZ===mine) fzRender(k); }); });
  };
  keys.forEach(fzRender); run(); fzT=setInterval(run,30000);
}
let hubShown=[];""")
rep(".sethead .btn{margin-left:10px}", """.sethead .btn{margin-left:10px}
.frz{margin:2px 0 4px;padding:8px 10px 6px;border:1px solid var(--line);border-radius:10px;background:var(--paper)}
.frz[hidden]{display:none}
.fzh{font-size:13px;line-height:1.45}
.fzh .lb2{margin-right:4px}
.fzt{position:relative;height:42px;margin:4px 14px 0 22px}
.fzl{position:absolute;left:0;right:0;top:31px;height:3px;opacity:.35}
.sq{position:absolute;top:27px;width:11px;height:11px;margin-left:-5.5px;border:2px solid;box-sizing:border-box}
.sq.me{top:23px;width:19px;height:19px;margin-left:-9.5px;border-width:3px}
.fzv{position:absolute;top:0;margin-left:-18px;line-height:0}
.fzt.tr .fzv{margin-left:-23px}
.fzv svg{display:block}
.fzmore{position:absolute;left:-22px;top:25px;font-size:11px;color:var(--mute)}
.fzn{display:flex;justify-content:space-between;font-size:11.5px;color:var(--mute);margin:3px 2px 0 6px}
.fzn span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:48%}
.fzn .me{color:var(--ink);font-weight:600;text-align:right}
.rows li .empty{grid-column:1 / -1;display:block;white-space:normal;line-height:1.4;padding:6px 0}""")
rep('<button class="back" id="tkClose" type="button">Fermer</button>', '<button class="back" id="tkClose" type="button">← Retour</button>')
