"""Construit tablette.html : Genkan compatible Firefox 52 (Android 4.0, Acer Iconia A200)."""
import re, subprocess, sys, pathlib

SRC = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
OUT = pathlib.Path(sys.argv[2])
HERE = pathlib.Path(__file__).resolve().parent
NM = HERE / "node_modules"
html = SRC

# ---------- CSS ----------
def fix_css(css):
    # env() : pas d'encoche sur la tablette
    css = re.sub(r"calc\(([\d.]+px) \+ env\([^)]*\)\)", r"\1", css)
    css = re.sub(r"padding-(top|bottom):env\([^)]*\);?", "", css)
    css = re.sub(r"scroll-padding-top:env\([^)]*\)", "", css)
    # propriétés logiques -> physiques (Firefox 52 ne connaît pas padding-block / padding-inline)
    def logical(m):
        prop, axis, vals = m.group(1), m.group(2), m.group(3).split()
        a, b = vals[0], vals[1] if len(vals) > 1 else vals[0]
        s1, s2 = ("top", "bottom") if axis == "block" else ("left", "right")
        return f"{prop}-{s1}:{a};{prop}-{s2}:{b}"
    css = re.sub(r"(padding|margin)-(block|inline):([^;}]+)", logical, css)
    # clamp() / min() : valeurs fixes adaptées à un écran 1280×800
    css = css.replace("padding-left:clamp(16px,3vw,40px);padding-right:clamp(16px,3vw,40px)", "padding-left:32px;padding-right:32px")
    css = css.replace("font-size:clamp(40px,6vw,64px)", "font-size:60px")
    css = css.replace("width:min(620px,calc(100% - 32px))", "width:90%;max-width:620px")
    css = css.replace("width:min(230px,100%);aspect-ratio:1", "width:200px;height:200px;max-width:100%")
    css = css.replace("inset:-1px", "top:-1px;left:-1px")
    # gap : Firefox 52 ne connaît que grid-gap (grilles), rien pour flexbox
    css = re.sub(r"(?<![-\w])gap:([^;}]+)", r"grid-gap:\1;gap:\1", css)
    return css

css_blocks = re.findall(r"<style>(.*?)</style>", html, re.S)
assert len(css_blocks) == 2
main_css = css_blocks[1]
html = html.replace(main_css, fix_css(main_css), 1)
html = html.replace(css_blocks[0], fix_css(css_blocks[0]), 1)

# Écarts pour les conteneurs flexbox (gap ignoré par Firefox 52)
FLEX_ROW = {".top":16, ".status":10, ".main":14, ".best .main":14, ".sbar":8, ".legs":6, ".chips":6, ".placts":8,
            ".pm":6, ".duo":6, ".pick":8, ".mih":8, ".tabs":8, ".tab":10, ".wx":26, ".wxm":10, ".eyebrow":10,
            ".sunb":12, ".saucer":12, ".vtc":20, ".rhead":12, ".rc .rk":8, ".mi label.walk":8, ".fh":10, ".fm":14}
FLEX_COL = {".best":10, ".chip":6, ".tile":8, ".rc":10, ".pl":10, ".bk":2, ".wxd":2, ".vtc .vt":6, ".set":16}
fb = ["@supports not (gap:1px){"]
for s, g in FLEX_ROW.items():
    fb.append(f"{s}>*+*{{margin-left:{g}px}}")
for s, g in FLEX_COL.items():
    fb.append(f"{s}>*+*{{margin-top:{g}px}}")
fb.append(".legs>*,.chips>*,.placts>*,.pick>*{margin-bottom:4px}")
fb.append("}")
# Boîtes de dialogue (polyfill) + bandeau d'alerte
dlg_css = (NM / "dialog-polyfill/dist/dialog-polyfill.css").read_text()
extra_css = dlg_css + """
.set input{box-sizing:border-box}
dialog{color:var(--ink);background:var(--card);border:0;padding:0}
dialog[open]{position:fixed;top:20px!important;left:0;right:0;margin:0 auto;max-height:calc(100% - 40px);overflow:auto;-webkit-transform:none;transform:none}
dialog+.backdrop{background:rgba(20,18,15,.45)}
._dialog_overlay{position:fixed}
.oldwarn{position:fixed;left:0;right:0;top:0;z-index:50;background:var(--beni);color:#fff;padding:10px 20px;font-size:14px;text-align:center}
.diag{list-style:none;margin:0;padding:0;display:grid;grid-gap:6px;font-size:13.5px}
.diag li{display:flex;justify-content:space-between;border-bottom:1px dashed var(--line);padding:6px 0}
.diag .ok{color:var(--matcha);font-weight:600}.diag .ko{color:var(--beni);font-weight:600}
""" + "\n".join(fb)
html = html.replace("</style>\n\n<div class=\"app\">", extra_css + "\n</style>\n\n<div class=\"app\">", 1)

# ---------- HTML ----------
# Diagnostic de connexion dans les réglages
diag_html = """    <fieldset>
      <legend>Connexion de la tablette</legend>
      <p class="help">Vérifie que chaque service répond. Si tout échoue, contrôlez d'abord la date et l'heure de la tablette (Paramètres › Date et heure).</p>
      <p class="posst" id="clockState"></p>
      <p class="help" id="relayState" style="word-break:break-all"></p>
      <ul class="diag" id="diagList"></ul>
      <div class="pick"><button class="btn" type="button" id="diagGo">Tester la connexion</button></div>
    </fieldset>

    <fieldset>
      <legend>Affichage</legend>"""
html = html.replace("""    <fieldset>
      <legend>Affichage</legend>""", diag_html, 1)

# QR codes : bibliothèque embarquée (plus de dépendance au CDN)
qr = (NM / "qrcode-generator/qrcode.js").read_text()
html = html.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js"></script>',
                    "<script>\n" + qr + "\n</script>", 1)

# ---------- JS ----------
m = re.search(r"<script>\n\(\(\) => \{.*?\}\)\(\);\n</script>", html, re.S)
assert m, "script principal introuvable"
js = m.group(0)[len("<script>\n"):-len("</script>")]

# fetch avec délai sans AbortController (arrivé dans Firefox 57)
old_get = js[js.index("async function getJSON("):js.index("const primGet")]
new_get = '''async function getJSON(url, headers={}, direct=false){
  let to;
  const timeout = new Promise((_,rej)=>{ to=setTimeout(()=>rej(new Error("abort")), 20000); });
  try{
    const r = await Promise.race([fetch(direct?url:viaProxy(url), {headers:Object.assign({Accept:"application/json"},headers)}), timeout]);
    if(!r.ok) throw new Error("HTTP "+r.status);
    return await Promise.race([r.json(), timeout]);
  } finally { clearTimeout(to); }
}
'''
js = js.replace(old_get, new_get, 1)

old_vp = js[js.index("function viaProxy(url)"):js.index("async function getJSON(")]
js = js.replace(old_vp, r'''function viaProxy(url){
  let p=String(cfg.proxy||"").replace(/\s+/g,""); if(!p) return url;
  if(/\{url\}/i.test(p)) return p.replace(/\{url\}/i, encodeURIComponent(url));
  if(/[?=&]$/.test(p)) return p+encodeURIComponent(url);
  return p.replace(/\/+$/,"")+"/?url="+encodeURIComponent(url);
}
''', 1)

# Diagnostic + alerte horloge, juste avant le démarrage
diag_js = r'''
/* ---------- Tablette ancienne : horloge et test de connexion ---------- */
function clockOk(){ return new Date().getFullYear()>=2026; }
function clockWarn(){
  const bad=!clockOk(); let el=document.getElementById("oldwarn");
  if(bad&&!el){ el=document.createElement("div"); el.id="oldwarn"; el.className="oldwarn";
    el.textContent="Attention : l'horloge de la tablette est fausse ("+new Date().getFullYear()+") : les connexions sécurisées échoueront. Réglez la date dans Paramètres › Date et heure.";
    document.body.appendChild(el); }
  if(!bad&&el) el.remove();
  const cs=$("#clockState"); if(cs) cs.innerHTML=bad?'<span class="warn">Date de la tablette incorrecte : '+esc(new Date().toLocaleString("fr-FR"))+'</span>':"✓ Date de la tablette correcte";
}
clockWarn(); setInterval(clockWarn, 60000);
async function runDiag(){
  const ul=$("#diagList"), k=keyNow();
  const tests=[
    ["Météo (Open-Meteo)", ()=>getJSON("https://api.open-meteo.com/v1/forecast?latitude=48.86&longitude=2.35&current=temperature_2m",{},true)],
    ["Vélib' (Paris Open Data)", ()=>getJSON(PARIS_OD+"?limit=1",{},true)],
    ["Transports (PRIM)", ()=>k?primGet(NAV+"/places?q=Chatelet&count=1",k):Promise.reject(new Error("nokey"))]
  ];
  if(String(cfg.proxy||"").trim()) tests.unshift(["Relais Cloudflare", ()=>fetch(viaProxy(PRIM+NAV+"/places?q=test")).then(r=>{ if(r.status>=500) return r.text().then(t=>{ throw new Error("HTTP "+r.status+" "+t.slice(0,60)); }); })]);
  if(haReady()) tests.push(["Home Assistant", ()=>fetch(haBase()+"/api/",{headers:{Authorization:"Bearer "+cfg.hatok}}).then(r=>{ if(!r.ok) throw new Error("HTTP "+r.status); })]);
  const relay=$("#relayState"); if(relay) relay.textContent=String(cfg.proxy||"").trim()?"Relais enregistré : "+cfg.proxy:"Aucun relais enregistré (champ « Relais CORS » vide).";
  ul.innerHTML=tests.map(t=>'<li><span>'+esc(t[0])+'</span><span>…</span></li>').join("");
  clockWarn();
  await Promise.all(tests.map(async (t,i)=>{
    let res;
    try{ await t[1](); res='<span class="ok">✓ OK</span>'; }
    catch(e){ res='<span class="ko">✗ '+esc(errText(e))+'</span>'; }
    ul.children[i].lastElementChild.outerHTML=res;
  }));
}
$("#diagGo").addEventListener("click",runDiag);
$("#openSet").addEventListener("click",()=>{ clockWarn(); $("#diagList").innerHTML=""; });
'''
js = js.replace("/* ---------- Démarrage ---------- */", diag_js + "\n/* ---------- Démarrage ---------- */", 1)

# Polyfill <dialog> enregistré avant le script principal
dp = (NM / "dialog-polyfill/dist/dialog-polyfill.js").read_text()
pre = '\n/* Firefox 52 pour Android n\'a pas l\'API Intl : version minimale en français */\n(function(){\n  if(typeof Intl!=="undefined"&&Intl.DateTimeFormat) return;\n  var J=["dimanche","lundi","mardi","mercredi","jeudi","vendredi","samedi"], M=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"];\n  function p2(n){ return (n<10?"0":"")+n; }\n  function DTF(loc,o){ o=o||{}; this.format=function(d){ d=d instanceof Date?d:new Date(d);\n    if(o.hour) return p2(d.getHours())+":"+p2(d.getMinutes());\n    if(o.weekday) return J[d.getDay()]+" "+d.getDate()+" "+M[d.getMonth()];\n    return d.getDate()+"/"+p2(d.getMonth()+1)+"/"+d.getFullYear(); }; }\n  window.Intl={DateTimeFormat:DTF};\n})();\n/* Toute erreur s\'affiche en bas de l\'écran, pour pouvoir la signaler */\nwindow.addEventListener("error",function(e){\n  var b=document.getElementById("jserr");\n  if(!b){ b=document.createElement("div"); b.id="jserr"; b.style.cssText="position:fixed;left:0;right:0;bottom:0;z-index:99;background:#B4513A;color:#fff;padding:8px 14px;font:13px sans-serif";\n    (document.body||document.documentElement).appendChild(b); }\n  b.textContent="Erreur Genkan : "+(e.message||"inconnue")+(e.lineno?" (ligne "+e.lineno+")":"");\n});\n' + dp + '\nif(!window.HTMLDialogElement){ Array.prototype.forEach.call(document.querySelectorAll("dialog"), function(d){ dialogPolyfill.registerDialog(d);\n  /* Fermer une fenêtre déjà fermée ne doit jamais planter (le polyfill lève une erreur) */\n  var c=d.close; d.close=function(v){ if(!d.hasAttribute("open")) return; return c.call(d,v); }; }); }\n'

pathlib.Path(HERE / "in.js").write_text(js, encoding="utf-8")
subprocess.run(["npx", "babel", "in.js", "-o", "out.js"], cwd=HERE, check=True)
out_js = pathlib.Path(HERE / "out.js").read_text(encoding="utf-8")
html = html.replace(m.group(0), "<script>\n" + pre + "</script>\n<script>\n" + out_js + "\n</script>", 1)

html = html.replace("<title>Genkan · Entrée</title>", "<title>Genkan · Entrée (tablette)</title>", 1)
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
