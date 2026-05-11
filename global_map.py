"""Genera el HTML del mapa global combinado."""

HTML = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AJE Global — Presencia Mundial</title>
<style>
*{box-sizing:border-box;margin:0;padding:0} html,body{width:100%;height:100%;background:#e8eef4;font-family:'Segoe UI',Arial,sans-serif;overflow:hidden}
.aje-wrap{width:100%;height:100%;display:flex;align-items:center;justify-content:center}.stage{width:min(1180px,100vw);height:min(720px,100vh);position:relative}
.view{display:none;width:100%;height:100%}.view.active-view{display:block}
.wtip,.ptip{position:fixed;z-index:99;display:none;padding:12px 14px;border-radius:16px;background:rgba(255,255,255,.96);border:1px solid #d7dee9;box-shadow:0 18px 44px rgba(20,32,55,.18);pointer-events:none;color:#172033}
.wtip .kr,.ptip .kr{display:grid;gap:6px}.wtip .kr{grid-template-columns:1fr 1fr 1fr}.ptip .kr{grid-template-columns:1fr 1fr}.kk{border:1px solid #e5eaf1;border-radius:10px;padding:7px;background:#f8fafc;text-align:center}
.peru-wrap{width:100%;height:100%;background:#f6f8fb;border-radius:28px;border:1px solid #d7dee9;box-shadow:0 18px 50px rgba(20,32,55,.12);overflow:hidden;position:relative}
#peruStage{width:100%;height:100%;display:flex;align-items:center;justify-content:center}.dept{fill:#e9f1ff;stroke:#fff;stroke-width:1.15;cursor:pointer}.dept.on{fill:#dff3e4;stroke:#2e7d32;stroke-width:1.5}
.outline{fill:none;stroke:#172033;stroke-width:1.2;opacity:.4;pointer-events:none}.btn{position:absolute;left:24px;bottom:22px;z-index:20;border:1px solid #d7dee9;background:#fff;border-radius:999px;padding:10px 16px;font-weight:800;cursor:pointer}
</style>
</head><body><div class="aje-wrap"><div class="stage">
<div id="worldView" class="view active-view"><svg viewBox="0 0 980 600" xmlns="http://www.w3.org/2000/svg">
  <rect width="980" height="600" rx="28" fill="#f1f5f9"/><rect x="16" y="16" width="948" height="568" rx="20" fill="#dde8f0"/>
  <text x="36" y="46" font-size="26" font-weight="800" fill="#111">Presencia Global AJE</text>
  <text x="36" y="72" font-size="12" font-weight="600" fill="#64748b">Hover para ficha · click Perú para mapa departamental</text>
  <g id="dots"></g>
</svg></div>
<section id="peruView" class="view"><div class="peru-wrap"><div id="peruStage"><strong>Cargando…</strong></div><div class="ptip" id="ptip"></div></div></section>
<div class="wtip" id="wtip"></div><button id="backBtn" class="btn" style="display:none" onclick="showWorld()">← Volver al mundo</button>
</div></div>
<script>
const CC={PE:{nombre:'Perú',descripcion:'Nodo principal de distribución.',cedis:25,m2:125000,posiciones:50000,color:'#2e7d32',tiene_mapa:true},MX:{nombre:'México',descripcion:'Red nacional.',cedis:14,m2:70000,posiciones:28000,color:'#1769ff',tiene_mapa:false},CO:{nombre:'Colombia',descripcion:'Cobertura en 12 ciudades.',cedis:12,m2:60000,posiciones:24000,color:'#f59e0b',tiene_mapa:false}};
const POS={PE:{cx:240,cy:328},MX:{cx:145,cy:222},CO:{cx:228,cy:278}}; const GEOJSON='https://code.highcharts.com/mapdata/countries/pe/pe-all.geo.json'; let peruLoaded=false;
function buildDots(){const g=document.getElementById('dots'),NS='http://www.w3.org/2000/svg';Object.entries(CC).forEach(([cod,d])=>{const p=POS[cod];if(!p)return;const grp=document.createElementNS(NS,'g');grp.style.cursor='pointer';grp.innerHTML=`<circle cx="${p.cx}" cy="${p.cy}" r="8" fill="${d.color}" stroke="#fff" stroke-width="3"></circle>`;grp.onmouseenter=e=>showWTip(e,cod,d);grp.onmousemove=moveWTip;grp.onmouseleave=()=>wtip.style.display='none';grp.onclick=()=>d.tiene_mapa&&showPeru();g.appendChild(grp);});}
const wtip=document.getElementById('wtip');function showWTip(e,cod,d){wtip.innerHTML=`<strong>${d.nombre} (${cod})</strong><p>${d.descripcion}</p><div class='kr'><div class='kk'><small>CEDIs</small><b>${d.cedis}</b></div><div class='kk'><small>M²</small><b>${d.m2.toLocaleString('es-PE')}</b></div><div class='kk'><small>Posiciones</small><b>${d.posiciones.toLocaleString('es-PE')}</b></div></div>${d.tiene_mapa?'<div style="margin-top:8px;color:#2e7d32;font-weight:700">▶ Click para ver Perú</div>':''}`;wtip.style.display='block';moveWTip(e)}
function moveWTip(e){wtip.style.left=e.clientX+16+'px';wtip.style.top=e.clientY+16+'px'}
async function initPeru(){const r=await fetch(GEOJSON);const gj=await r.json();renderPeru(gj);peruLoaded=true;}
function renderPeru(gj){const feats=gj.features||[];const NS='http://www.w3.org/2000/svg';const svg=document.createElementNS(NS,'svg');svg.setAttribute('viewBox','0 0 900 700');let minX=1e9,minY=1e9,maxX=-1e9,maxY=-1e9;const rings=f=>f.geometry.type==='Polygon'?f.geometry.coordinates:f.geometry.coordinates.flat();feats.forEach(f=>rings(f).forEach(r=>r.forEach(([x,y])=>{minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y)})));const sc=Math.min(780/(maxX-minX),620/(maxY-minY));const pr=([x,y])=>[60+(x-minX)*sc,650-(y-minY)*sc];feats.forEach(f=>{const d=rings(f).map(r=>r.map((pt,i)=>{const [x,y]=pr(pt);return `${i?'L':'M'}${x.toFixed(1)},${y.toFixed(1)}`}).join(' ')+'Z').join(' ');const p=document.createElementNS(NS,'path');p.setAttribute('d',d);p.setAttribute('class','dept on');svg.appendChild(p)});document.getElementById('peruStage').innerHTML='';document.getElementById('peruStage').appendChild(svg)}
function showPeru(){worldView.classList.remove('active-view');peruView.classList.add('active-view');backBtn.style.display='block';if(!peruLoaded)initPeru()}
function showWorld(){peruView.classList.remove('active-view');worldView.classList.add('active-view');backBtn.style.display='none'}
buildDots();
</script></body></html>
"""


def create_global_map(output_file: str = "global_map.html") -> None:
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(HTML)
    print(f"Mapa generado: {output_file}")


if __name__ == "__main__":
    create_global_map()
