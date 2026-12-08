# Générer tablette.html (Acer Iconia A200, Firefox 52)

```
cd outils/tablette
npm install @babel/core @babel/cli @babel/preset-env dialog-polyfill@0.5.6 qrcode-generator@1.4.4
python3 tab_patch.py ../../index.html tab-src.html   # écran compact, sans emoji, plantes en liste
python3 build.py tab-src.html ../../tablette.html    # compatibilité Firefox 52
```
