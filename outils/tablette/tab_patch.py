"""Adapte index.html à l'écran de la tablette A200 : sans emoji, compact, transports sans défilement, plantes en liste."""
import re, sys, pathlib

s = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
def rep(old, new, count=1):
    global s
    assert old in s, "introuvable : " + old[:80]
    s = s.replace(old, new, count)

# ---------- 1. Météo dans l'en-tête ----------
wx = '<div class="wx" id="wx" aria-live="polite"><div class="wxm"><span class="wxi">🌥️</span><span class="wxt">Météo…</span></div></div>'
rep("        " + wx + "\n", "")
rep('''    <div class="status">''', '''    <div class="wx" id="wx" aria-live="polite"><div class="wxm"><span class="wxt">Météo…</span></div></div>
    <div class="status">''')

# ---------- 2. Transports : cartes à plat, ajustées à l'écran ----------
rep('''    g.innerHTML = GROUPS.map(G=>{
      const ss=myStops.filter(s=>G.m.includes(stopMode(s))); if(!ss.length) return "";
      return '<div class="col"><div class="eyebrow"><span class="jp">'+G.jp+'</span><span class="fr">'+G.fr+'</span></div>'+ss.map(stopHTML).join("")+'</div>';
    }).join("") + (myVelib.length ? '<div class="col"><div class="eyebrow"><span class="jp">自転車</span><span class="fr">Vélib\\' en direct</span></div>'+myVelib.map((v,i)=>velibHTML(state.velib[i],v)).join("")+'</div>' : "");
  }
  renderHero(); renderStamp(); renderWx();
}''', '''    const order=[];
    GROUPS.forEach(G=>myStops.forEach(s=>{ if(G.m.includes(stopMode(s))) order.push(s); }));
    g.innerHTML = order.map(stopHTML).join("") + myVelib.map((v,i)=>velibHTML(state.velib[i],v)).join("");
  }
  renderHero(); renderStamp(); renderWx(); fitTransit();
}
/* Tout tient sur un écran : colonnes et hauteur des cartes selon le nombre d'arrêts, départs en trop masqués */
function fitTransit(){
  const g=$("#tgrid"), page=$("#p-transit"), cards=[].slice.call(g.children);
  g.style.gridTemplateColumns=""; cards.forEach(c=>{ c.style.height=""; });
  if(!cards.length||g.querySelector(".onb")||page.offsetHeight===0) return;
  const W=g.clientWidth, GAP=10, n=cards.length;
  const maxCols=Math.max(1,Math.floor((W+GAP)/(230+GAP)));
  const rows=Math.ceil(n/Math.min(n,maxCols)), cols=Math.ceil(n/rows);
  g.style.gridTemplateColumns="repeat("+cols+",minmax(0,1fr))";
  const top=g.getBoundingClientRect().top-page.getBoundingClientRect().top+page.scrollTop;
  const avail=page.clientHeight-top-26;
  const h=Math.max(96,Math.floor((avail-GAP*(rows-1))/rows));
  cards.forEach(c=>{
    c.style.height=h+"px";
    const bottom=c.getBoundingClientRect().bottom-4;
    [].forEach.call(c.querySelectorAll(".rows li"),(li,i)=>{ li.style.display=(i>0&&li.getBoundingClientRect().bottom>bottom)?"none":""; });
  });
}
window.addEventListener("resize",()=>{ clearTimeout(fitTransit.t); fitTransit.t=setTimeout(fitTransit,200); });''')
rep("let rows = vs.filter(v=>minsTo(v.t)>=0).slice(0,4)", "let rows = vs.filter(v=>minsTo(v.t)>=0&&!(walk&&minsTo(v.t)<walk&&!/cancel|annul|noreport/.test(v.status))).slice(0,8)")
rep("state.transit[s.id]=vs.slice(0,5);", "state.transit[s.id]=vs.slice(0,9);")

# ---------- 2b. Bloc noir : itinéraire le plus rapide vers Châtelet-Les Halles ----------
rep("await Promise.all([loadTransit(), loadVelib(), ", "await Promise.all([loadTransit(), loadVelib(), loadHub(), ")
rep("function renderHero(){", r"""/* Itinéraires réels (calculateur IDFM, temps réel) depuis la tablette jusqu'à Châtelet-Les Halles */
let hub=null;
async function hubPlace(){
  const c=store.get("hubPlace",null); if(c&&c.id) return c;
  const j=await primGet(NAV+"/places?q="+encodeURIComponent("Châtelet-Les Halles")+"&type[]=stop_area&count=1");
  const p=(j.places||[])[0]; if(!p) throw new Error("introuvable");
  const v={id:p.id,name:"Châtelet-Les Halles"}; store.set("hubPlace",v); return v;
}
async function loadHub(){
  const g=store.get("geo",null); if(!g||!cfg.prim){ hub=null; return; }
  try{
    const to=await hubPlace();
    const js=await navJourneys({id:g.lon+";"+g.lat},to,"&data_freshness=realtime");
    hub={at:Date.now(), js:js.filter(j=>j.steps.some(x=>x.k==="pt"))};
  }catch(e){ if(!(hub&&Date.now()-hub.at<20*60000)) hub=null; }
}
function hubHero(){
  if(!hub||!hub.js) return false;
  const now=Date.now();
  const js=hub.js.filter(j=>j.dep&&j.dep.getTime()>=now-30000).sort((a,b)=>(a.arr-b.arr)||(b.dep-a.dep));
  if(!js.length) return false;
  const pt=j=>j.steps.find(x=>x.k==="pt"), lm=j=>Math.max(0,Math.round((j.dep-now)/60000));
  const b=js[0], f=pt(b), nb=b.transfers;
  $("#best").innerHTML='<div class="k">Vers Châtelet-Les Halles · partez dans</div>'+
    '<div class="main"><span class="min">'+lm(b)+'<small>min</small></span><span class="what">'+badge2(f)+' '+esc(f.dir?"vers "+f.dir:"")+'</span></div>'+
    '<div class="where">'+esc(f.from||"")+(f.t?' · passage '+fmtT.format(f.t):'')+' · arrivée <b>'+fmtT.format(b.arr)+'</b> ('+Math.round(b.dur/60)+' min'+(nb?', '+nb+' corresp.':', direct')+')</div>';
  $("#next3").innerHTML=js.slice(1,4).map(j=>{ const x=pt(j);
    return '<div class="chip"><span class="t">'+lm(j)+'<small>min</small></span><span class="l">Arrivée <b>'+fmtT.format(j.arr)+'</b><br>'+badge2(x)+' '+esc(x.from||"")+'</span></div>'; }).join("");
  return true;
}
function renderHero(){
  if(hubHero()) return;""")
# ---------- 3. Plantes : liste à cocher ----------
start = s.index("function plCard(p,st){")
end = s.index("const plBusy=")
s = s[:start] + r'''/* Urgence : en retard d'abord, puis le moins de jours restants ; « à suivre » après les urgentes ; repos en dernier */
function plUrg(p,st){
  if(st.lv==="rest") return 1e6;
  if(st.live) return st.lv==="due"?-50:st.lv==="soon"?0.5:50;
  if(st.u.lastWater){ const sp=sunPlan(p,st.c,st.u.lastWater); return sp.left; }
  return 1.5;
}
let plOpenRow=new Set();
/* Photos : celle prise avec la tablette (gardée sur l'appareil), sinon une photo d'exemple de Wikipédia */
const WIKI={pin:"Pinus_thunbergii",amaryllis:"Hippeastrum",monstera:"Monstera_deliciosa",anthurium:"Anthurium_andraeanum",
  pilea:"Pilea_peperomioides",calathea:"Goeppertia_makoyana",fougere:"Nephrolepis_exaltata",spath:"Spathiphyllum"};
const PHK=id=>"genkan.plPhoto."+id;
function plPhotoGet(id){ try{ return localStorage.getItem(PHK(id))||""; }catch(e){ return ""; } }
/* Photos de vos plantes, rangées dans le dossier photos/ du dépôt */
const PL_REPO={monstera:1,amaryllis:1,spath:1,anthurium:1,fougere:1,pilea:1,calathea:1};
const plRepoSrc=id=>PL_REPO[id]?"photos/"+id+".jpg":"";
const plThumb=id=>plPhotoGet(id)||plRepoSrc(id);
let plWiki=store.get("plWiki",{}), plWikiBusy={};
async function plWikiLoad(id){
  if(plWikiBusy[id]||!WIKI[id]) return; plWikiBusy[id]=1;
  try{
    const j=await getJSON("https://en.wikipedia.org/api/rest_v1/page/summary/"+WIKI[id],{},true), t=j.thumbnail||j.originalimage;
    if(!t||!t.source) throw new Error("sans image");
    plWiki[id]={src:String(t.source).replace(/\/\d+px-/,"/400px-"), src0:String(t.source), page:"https://en.wikipedia.org/wiki/"+WIKI[id], at:Date.now()};
  }catch(e){ plWiki[id]={src:"",at:Date.now()}; }
  plWikiBusy[id]=0; store.set("plWiki",plWiki); renderPlants();
}
function plPhotoHTML(p){
  const own=plPhotoGet(p.id), repo=plRepoSrc(p.id), w=plWiki[p.id];
  let img, cap;
  if(own){ img='<img src="'+own+'" alt="Photo de '+esc(p.name)+'">'; cap='Votre photo (choisie sur la tablette)'; }
  else if(repo){ img='<img src="'+repo+'" alt="Photo de votre '+esc(p.name)+'">'; cap='Votre plante'; }
  else if(w&&w.src){
    img='<img src="'+esc(w.src)+'" data-fb="'+esc(w.src0||"")+'" onerror="if(this.dataset.fb){this.src=this.dataset.fb;this.dataset.fb=\'\';}" alt="Exemple de '+esc(p.name)+'">';
    cap='Exemple de l\'espèce (<a href="'+esc(w.page)+'" target="_blank" rel="noopener">Wikipédia</a>). Prenez la vôtre pour reconnaître votre plante.';
  } else {
    if(!w||Date.now()-w.at>86400000) setTimeout(()=>plWikiLoad(p.id),0);
    img='<div class="plnoimg">'+(w?'Pas de photo':'Chargement de la photo…')+'</div>'; cap='Prenez une photo pour reconnaître votre plante.';
  }
  return '<figure class="plfig">'+img+'<figcaption>'+cap+'</figcaption><div class="plfa">'+
    (repo&&!own?'':'<label class="btn"><input type="file" accept="image/*" data-pl="photo" data-id="'+p.id+'">'+(own?'Changer la photo':'Choisir une photo')+'</label>')+
    (own?'<button class="btn" type="button" data-pl="rotate" data-id="'+p.id+'">Pivoter</button><button class="btn" type="button" data-pl="unphoto" data-id="'+p.id+'">Retirer</button>':'')+'</div></figure>';
}
/* Réduit la photo (480 px, JPEG) avant de la garder sur la tablette ; deg : rotation en degrés */
function plPhotoStore(id,src,deg){
  const im=new Image();
  im.onload=()=>{
    const M=480, r=Math.min(1,M/Math.max(im.width,im.height)), w=Math.round(im.width*r), h=Math.round(im.height*r), q=deg%180!==0;
    const cv=document.createElement("canvas"); cv.width=q?h:w; cv.height=q?w:h;
    const cx=cv.getContext("2d"); cx.translate(cv.width/2,cv.height/2); cx.rotate(deg*Math.PI/180); cx.drawImage(im,-w/2,-h/2,w,h);
    try{ localStorage.setItem(PHK(id),cv.toDataURL("image/jpeg",0.72)); if(!deg) toast("Photo enregistrée sur la tablette"); }
    catch(e){ toast("Mémoire de la tablette pleine : photo non enregistrée"); }
    renderPlants();
  };
  im.onerror=()=>toast("Photo illisible, réessayez");
  im.src=src;
}
function plPhotoFile(id,f){ const rd=new FileReader(); rd.onload=()=>plPhotoStore(id,rd.result,0); rd.onerror=()=>toast("Photo illisible, réessayez"); rd.readAsDataURL(f); }
function plInfo(p,st){
  const c=st.c,u=st.u; let t;
  if(c.rest) t="En repos : pas d'arrosage, les rappels reprendront avec la phase suivante.";
  else if(st.live) t="Humidité "+Math.round(st.s.v)+" % (seuil "+c.min+" %), mesurée "+sinceTxt(st.s.at)+".";
  else if(u.lastWater) t="Arrosée "+relDay(u.lastWater)+" · rythme "+c.rlab+" : tous les "+c.every+" j"+(st.adv?" · avancé de "+st.adv+" j par le soleil":"")+".";
  else t="Cochez le dernier arrosage pour lancer les rappels.";
  if(c.mist>0) t+=" Brumiser tous les "+c.mist+" j"+(u.lastMist?" (dernière fois "+relDay(u.lastMist)+")":"")+".";
  return '<tr class="pldet"><td colspan="6"><div class="plwrap">'+plPhotoHTML(p)+'<div class="pltxt"><p class="sub">'+esc(t)+'</p>'+seasonHTML(p)+
    '<p class="plinfo"><span><b>Arrosage :</b> '+esc(p.how)+' Eau à température ambiante, filtrée ou reposée 24 h.</span><span><b>Emplacement :</b> '+esc(p.spot)+'</span></p>'+(p.care?'<p class="plcare"><b>Soin en cours :</b> '+esc(p.care)+'</p>':'')+'</div></div></td></tr>';
}
function plRow(p,st){
  const u=st.u, w=u.lastWater?dAgo(u.lastWater):null, m=u.lastMist&&dAgo(u.lastMist)===0, open=plOpenRow.has(p.id);
  const box=(k,on,lab)=>'<td class="ck"><label><input type="checkbox" data-pl="'+k+'" data-id="'+p.id+'"'+(on?' checked':'')+'><span>'+lab+'</span></label></td>';
  return '<tr class="plr '+st.lv+(open?' open':'')+'"><th scope="row"><button type="button" class="pln" data-pl="info" data-id="'+p.id+'" aria-expanded="'+open+'">'+
      '<span class="car"></span>'+(plThumb(p.id)?'<img class="plth" src="'+plThumb(p.id)+'" alt="">':'')+esc(p.name)+'</button></th>'+
    '<td><span class="pls '+st.lv+'">'+esc(st.lab)+'</span>'+(st.mist?' <span class="tag">à brumiser</span>':'')+'</td>'+
    box("w0",w===0,"Arrosée")+box("w1",w===1,"Hier")+box("w2",w===2,"Avant-hier")+
    (st.c.mist>0?box("mist",m,"Brumisée"):'<td class="ck"></td>')+'</tr>'+(open?plInfo(p,st):'');
}
const LV={due:0,soon:1,unknown:2,ok:3,rest:4};
function plSaucers(){ const now=Date.now(), s=store.get("saucers",[]).filter(x=>now-x.at<3*3600000); store.set("saucers",s); return s; }
function plBadge(){ const n=PLANTS.filter(p=>plStatus(p).lv==="due").length, b=$("#plBadge"); b.textContent=n; b.hidden=!n; }
function renderPlants(){
  const el=$("#p-plants"); if(!el) return;
  const list=PLANTS.map(p=>{ const st=plStatus(p); return {p,st,k:plUrg(p,st)}; }).sort((a,b)=>a.k-b.k);
  const nDue=list.filter(x=>x.st.lv==="due").length, nMist=list.filter(x=>x.st.mist).length;
  const bits=[nDue?'<b>'+nDue+' à arroser</b>':'Personne n\'a soif']; if(nMist) bits.push(nMist+' à brumiser');
  const now=Date.now(), sc=plSaucers(), ready=sc.filter(x=>x.at<=now), wait=sc.filter(x=>x.at>now), names=a=>esc([...new Set(a.map(x=>x.n))].join(", "));
  let saucer='';
  if(ready.length) saucer='<div class="saucer"><span>Videz la soucoupe : <b>'+names(ready)+'</b></span><button class="btn" type="button" data-pl="saucer">C\'est fait</button></div>';
  else if(wait.length) saucer='<div class="saucer"><span>Soucoupe à vider dans '+Math.ceil((Math.min(...wait.map(x=>x.at))-now)/60000)+' min : '+names(wait)+'</span></div>';
  el.innerHTML='<div class="plhead"><h2>Plantes</h2><p>'+bits.join(' · ')+' <span class="hint">· touchez un nom pour sa fiche et sa photo</span></p><button class="btn" type="button" data-pl="settings">Réglages des rappels</button></div>'+saucer+
    '<table class="pltab"><colgroup><col class="c-n"><col class="c-s"><col class="c-k"><col class="c-k"><col class="c-k"><col class="c-k"></colgroup><tbody>'+list.map(x=>plRow(x.p,x.st)).join("")+'</tbody></table>';
  plBadge();
}
''' + s[end:]

# Gestion des clics et cases
start = s.index('$("#p-plants").addEventListener("click",ev=>{')
end = s.index('/* Réglages des plantes */')
s = s[:start] + r'''$("#p-plants").addEventListener("click",ev=>{
  const b=ev.target.closest("button[data-pl]"); if(!b) return;
  const a=b.dataset.pl;
  if(a==="settings") return openPlSet();
  if(a==="saucer"){ store.set("saucers",plSaucers().filter(x=>x.at>Date.now())); renderPlants(); return; }
  if(a==="info"){ const id=b.dataset.id; if(plOpenRow.has(id)) plOpenRow.delete(id); else plOpenRow.add(id); renderPlants(); }
  if(a==="unphoto"){ try{ localStorage.removeItem(PHK(b.dataset.id)); }catch(e){} toast("Photo retirée"); renderPlants(); }
  if(a==="rotate"){ const u=plPhotoGet(b.dataset.id); if(u) plPhotoStore(b.dataset.id,u,90); }
});
$("#p-plants").addEventListener("change",ev=>{
  const fi=ev.target.closest('input[type="file"][data-pl="photo"]');
  if(fi){ const f=fi.files&&fi.files[0]; if(f) plPhotoFile(fi.dataset.id,f); return; }
  const sel=ev.target.closest('select[data-pl="phase"]');
  if(sel){
    const u=pu(sel.dataset.id); if(sel.value) u.phase=sel.value; else delete u.phase; plSave();
    const ph=plPhase(PLANTS.find(p=>p.id===sel.dataset.id)); toast("Amaryllis : phase « "+ph.name+" »"+(ph.auto?" (automatique)":"")); sel.blur(); renderPlants(); return;
  }
  const cb=ev.target.closest('input[type="checkbox"][data-pl]'); if(!cb) return;
  const p=PLANTS.find(x=>x.id===cb.dataset.id), u=pu(p.id), k=cb.dataset.pl;
  if(k==="mist"){
    if(cb.checked){ u.prevMist=u.lastMist||null; u.lastMist=Date.now(); toast(p.name+" brumisée"); }
    else { if(u.prevMist) u.lastMist=u.prevMist; else delete u.lastMist; delete u.prevMist; }
  } else {
    const d=+k.slice(1);
    if(cb.checked){
      if(!(u.lastWater&&dAgo(u.lastWater)<d)) u.prevWater=u.lastWater||null;
      u.lastWater=d===0?Date.now():sod(Date.now())-d*DAY+12*3600000;
      if(d===0){ const s=plSaucers(); s.push({n:p.name,at:Date.now()+15*60000}); store.set("saucers",s); toast(p.name+" arrosée · soucoupe à vider dans 15 min"); }
      else toast(p.name+" : arrosée "+relDay(u.lastWater));
    } else { if(u.prevWater) u.lastWater=u.prevWater; else delete u.lastWater; delete u.prevWater; }
  }
  plSave(); renderPlants();
});
''' + s[end:]
# Les conseils se referment quand on revient sur l'onglet Plantes
rep("if(p===2) loadPlants(); }", "if(p===2){ if(was!==2) plOpenRow.clear(); loadPlants(); } }")
rep("function goPage(p){ page=p;", "function goPage(p){ const was=page; page=p;")

# ---------- 4. Styles compacts ----------
css = '''
/* ---- Tablette 1280×800 : compact ---- */
.app{padding-left:24px;padding-right:24px}
.top{align-items:center;padding-top:6px;padding-bottom:6px}
dialog{position:fixed!important;top:12px!important;bottom:auto!important;margin:0 auto!important;height:auto!important;max-height:calc(100vh - 24px)!important;overflow-y:auto!important;-webkit-overflow-scrolling:touch}
dialog .set{overflow:visible}
dialog .set .actions,dialog .actions{position:-webkit-sticky;position:sticky;bottom:-22px;background:var(--card);padding-top:10px;padding-bottom:12px;margin-bottom:-12px;border-top:1px solid var(--line);z-index:3}
.top{flex-wrap:nowrap}.top .wx{flex:1 1 auto;min-width:0;overflow:hidden;max-height:76px}.top .wx .wxd{min-width:0}.top .wx .wxd span,.top .wx .wxd b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.clock{font-size:40px;line-height:1}
.date{margin-top:2px;font-size:13px}
.top .wx{-webkit-box-flex:1;flex:1;min-width:0;margin:0 0 0 28px;padding:0;background:none;border:0;flex-wrap:nowrap;gap:20px}
.top .wxt{font-size:28px}
.top .wxd{font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;border-left:1px solid var(--line);padding-left:18px}
.top .wxt small{margin-left:10px}
.wxi:empty{display:none}
.iconbtn{width:38px;height:38px}
.ring svg.prog{width:40px;height:40px}
.page{padding-top:10px;padding-bottom:8px}
.search{margin-bottom:10px}
.sbar{padding:3px 3px 3px 16px}
.sbar input{font-size:15px;padding:6px 4px}
.sgo{padding:8px 18px}
.hero{margin-bottom:10px;gap:10px}
.best{min-height:0;padding:10px 16px;gap:2px}
.best .min{font-size:38px}
.best .what{font-size:15px}
.best .where b{font-weight:600}
.chip .l .lb2{margin-right:2px}
.chip .l{white-space:nowrap;line-height:1.6}
.next3{gap:10px}
.chip{padding:8px 12px;gap:2px}
.chip .t{font-size:24px}
#tgrid{display:grid;gap:10px;grid-gap:10px;align-items:stretch}
.stop{padding:8px 12px 4px;overflow:hidden;box-sizing:border-box}
.stop h3{font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.stop .dir{font-size:11.5px;margin-bottom:2px}
.rows li{padding:4px 0;grid-template-columns:50px minmax(0,1fr) auto;gap:8px;grid-gap:8px}
.m{font-size:20px}
.dest{font-size:13px}
.tag{font-size:11px}
.bikes{padding:2px 0 6px}
.bk .n{font-size:22px}
.tabs{padding-top:4px;padding-bottom:6px}
.tab{padding:6px 18px}
.leave{padding:12px 18px;margin-bottom:12px}
/* Plantes */
.plhead{display:flex;align-items:center;gap:16px;margin-bottom:10px}
.plhead h2{margin:0;font-family:var(--f-disp);font-size:24px;font-weight:600}
.plhead p{margin:0;color:var(--mute);flex:1}
.plhead .hint{font-size:12.5px}
.plinfo span+span{margin-top:2px}
.pltab{width:100%;table-layout:fixed;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:var(--r)}
.pltab th,.pltab td{padding:0 10px;border-top:1px solid var(--line);text-align:left;vertical-align:middle;height:46px}
.pltab tr:first-child th,.pltab tr:first-child td{border-top:0}
.pln{font-family:var(--f-disp);font-size:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:600;padding:8px 0;text-align:left;display:block;width:100%}
.pln .car{display:inline-block;vertical-align:middle;width:0;height:0;border-style:solid;border-width:6px 0 6px 8px;border-color:transparent transparent transparent var(--mute);margin:0 12px 2px 2px}
.plr.open .pln .car{border-width:8px 6px 0 6px;border-color:var(--mute) transparent transparent transparent;margin-right:10px}
/* Hauteur des pages calculée par positionnement absolu (fiable sur Firefox 52) */
.app{display:flex;flex-direction:column;height:100%}
.top,.tabs{flex:0 0 auto}
.pages{flex:1 1 auto;position:relative;min-height:0}
.track{position:absolute;top:0;bottom:0;left:0;height:auto}
.page{box-sizing:border-box}
.plr.due .pln{color:var(--beni)}
.pltab .c-n{width:27%}.pltab .c-s{width:21%}.pltab .c-k{width:13%}
.ck{white-space:nowrap;padding:0 4px!important;text-align:center!important}
.ck label{display:block;box-sizing:border-box;width:100%;overflow:hidden;text-overflow:ellipsis;padding:7px 6px;border-radius:99px;border:1px solid var(--line);background:var(--paper);font-size:14px;cursor:pointer}
.ck input{width:20px;height:20px;margin:0 5px 0 0;vertical-align:middle}
.ck span{vertical-align:middle}
.pldet td{height:auto;padding:4px 12px 12px 38px;border-top:0;background:var(--paper)}
.pldet .sub{margin:6px 0 8px;font-size:13.5px}
.pldet .season{margin-bottom:8px}
.plwrap{display:flex;align-items:flex-start}
.pltxt{flex:1 1 auto;min-width:0}
.plfig{flex:0 0 200px;width:200px;margin:8px 18px 0 0}
.plfig img,.plnoimg{display:block;width:200px;height:200px;object-fit:cover;border-radius:12px;background:var(--soft)}
.plnoimg{display:flex;align-items:center;justify-content:center;text-align:center;color:var(--mute);font-size:13px;padding:10px;box-sizing:border-box}
.plfig figcaption{font-size:12px;color:var(--mute);margin:6px 0;line-height:1.35}
.plfig figcaption a{color:var(--ink)}
.plfa .btn{display:inline-block;position:relative;overflow:hidden;font-size:13px;padding:7px 12px;margin:0 6px 6px 0;cursor:pointer}
.plfa input{position:absolute;left:0;top:0;width:1px;height:1px;opacity:0}
.plth{width:30px;height:30px;border-radius:50%;object-fit:cover;vertical-align:middle;margin:0 10px 2px 0}
.hanote{font-size:12.5px}
@supports not (gap:1px){ .top .wx>*+*{margin-left:20px} .plhead>*+*{margin-left:16px} }
'''
rep("</style>\n\n<div class=\"app\">", css + "</style>\n\n<div class=\"app\">")

exec(open(pathlib.Path(__file__).resolve().parent / 'patch_routes.py', encoding='utf-8').read())

# ---------- 5. Plus d'emoji (Android 4.0 les affiche en carrés noirs) ----------
for a, b in [("dans ⚙︎ Réglages", "dans les Réglages"), ("⚙︎", "les Réglages"), ("✕", "×"), ("↻", "Actualiser"),
             ('"dont "+st.eb+" ⚡"', '"dont "+st.eb+" électriques"'), ("🚶 Marcher", "Marcher"), ("🚲 Vélib' ", "Vélib' ")]:
    s = s.replace(a, b)
KEEP = set("✓✗›→←−≥⋮▸▾")
s = "".join(ch for ch in s if not ((0x1F000 <= ord(ch) <= 0x1FAFF) or (0x2600 <= ord(ch) <= 0x27BF and ch not in KEEP)
                                     or ord(ch) in (0xFE0F, 0xFE0E, 0x2B50, 0x231A, 0x23F3)))
s = s.replace("'⏳ Attente", "'Attente")
pathlib.Path(sys.argv[2]).write_text(s, encoding="utf-8")
print("ok")
