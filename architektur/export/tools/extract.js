// Liest Geometrie, Texte, Bilder und Pfeile aus der gerenderten Tafel aus (pro Zustand)
// und rastert Icon-Gruppen als PNG. Aufruf: node extract.js <html> <outdir> [d3-pfad]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
const [spec,out,d3p]=process.argv.slice(2);const PAGES=JSON.parse(fs.readFileSync(spec,'utf8'));fs.mkdirSync(path.join(out,'raster'),{recursive:true});
const b=await chromium.launch();
for(const pg of PAGES){const st=pg.id,html=pg.html,state=pg.state;
  const p=await b.newPage({viewport:{width:1700,height:1000},deviceScaleFactor:4});
  if(d3p)await p.route('**/d3.min.js',r=>r.fulfill({path:d3p,contentType:'text/javascript'}));
  await p.goto('file://'+path.resolve(html)+'#'+state);await p.waitForTimeout(800);
  const model=await p.evaluate(()=>{
    const svg=document.getElementById('v');const inv=svg.getScreenCTM().inverse();
    const M=el=>inv.multiply(el.getScreenCTM());
    const pt=(m,x,y)=>{const q=svg.createSVGPoint();q.x=x;q.y=y;const r=q.matrixTransform(m);return [r.x,r.y]};
    const box=el=>{const bb=el.getBBox(),m=M(el);const a=pt(m,bb.x,bb.y),c=pt(m,bb.x+bb.width,bb.y+bb.height);return {x:a[0],y:a[1],w:c[0]-a[0],h:c[1]-a[1],s:m.a}};
    const items=[];let ri=0;
    const walk=el=>{
      for(const c of el.children){
        const tag=c.tagName;
        if(tag==='defs'||tag==='title')continue;
        if(c.getAttribute('data-raster')){const bx=box(c);const id='r'+(ri++);c.setAttribute('data-rid',id);items.push({t:'raster',id,k:c.getAttribute('data-raster'),...bx});continue}
        if(tag==='g'){walk(c);continue}
        const cs=getComputedStyle(c);
        if(tag==='rect'){const bx=box(c);items.push({t:'rect',...bx,rx:(+c.getAttribute('rx')||0)*bx.s,fill:c.getAttribute('fill')||'none',stroke:c.getAttribute('stroke')||'none',sw:(+c.getAttribute('stroke-width')||1)*bx.s,dash:c.getAttribute('stroke-dasharray')||''})}
        else if(tag==='text'){const bx=box(c);items.push({t:'text',...bx,txt:c.textContent,fs:(+c.getAttribute('font-size')||12)*bx.s,fw:+(c.getAttribute('font-weight')||400),fill:c.getAttribute('fill')||'#000',anchor:c.getAttribute('text-anchor')||'start'})}
        else if(tag==='image'){const bx=box(c);items.push({t:'image',...bx,k:c.getAttribute('data-k')})}
        else if(tag==='line'){const m=M(c);items.push({t:'line',p1:pt(m,+c.getAttribute('x1')||0,+c.getAttribute('y1')||0),p2:pt(m,+c.getAttribute('x2')||0,+c.getAttribute('y2')||0),stroke:c.getAttribute('stroke'),sw:+(c.getAttribute('stroke-width')||1),dash:c.getAttribute('stroke-dasharray')||''})}
        else if(tag==='path'&&c.getAttribute('data-pts')){const m=M(c);items.push({t:'arrow',pts:JSON.parse(c.getAttribute('data-pts')).map(q=>pt(m,q[0],q[1])),stroke:c.getAttribute('stroke'),sw:+c.getAttribute('stroke-width'),dash:c.getAttribute('stroke-dasharray')||'',end:!!c.getAttribute('marker-end'),start:!!c.getAttribute('marker-start')})}
      }};
    walk(svg);
    const imgs={};for(const k in IMG_EXPORT)imgs[k]=IMG_EXPORT[k];
    const vb=svg.viewBox.baseVal;return {vb:[vb.x,vb.y,vb.width,vb.height],w:vb.width,h:vb.height,items};
  });
  // Deckende Ausschnitte aller Bilder und Icons (für Visio, das Transparenz nicht überall gleich darstellt)
  fs.mkdirSync(path.join(out,'opaque'),{recursive:true});
  let oi=0;
  for(const it of model.items.filter(i=>i.t==='image'||i.t==='raster')){
    const f=path.join(out,'opaque',`${st}-o${oi++}.png`);
    await p.screenshot({path:f,clip:{x:0,y:0,width:1,height:1}}).catch(()=>{});
    const r=await p.evaluate(b=>{const svg=document.getElementById('v');const m=svg.getScreenCTM();return {x:m.e+b.x*m.a,y:m.f+b.y*m.d,w:b.w*m.a,h:b.h*m.d}},it);
    await p.screenshot({path:f,clip:{x:r.x,y:r.y,width:Math.max(r.w,1),height:Math.max(r.h,1)}});it.opaque=path.relative(out,f);
  }
  // Raster-Gruppen einzeln mit transparentem Hintergrund
  await p.addStyleTag({content:'body,#stage,.wrap{background:transparent!important} svg *{visibility:hidden} .solo,.solo *{visibility:visible!important}'});
  for(const it of model.items.filter(i=>i.t==='raster')){
    const f=path.join(out,'raster',`${st}-${it.id}.png`);
    const el=await p.$(`[data-rid="${it.id}"]`);
    await p.evaluate(id=>{document.querySelectorAll('.solo').forEach(e=>e.classList.remove('solo'));document.querySelector(`[data-rid="${id}"]`).classList.add('solo')},it.id);
    await el.screenshot({path:f,omitBackground:true});it.file=path.relative(out,f);
  }
  fs.writeFileSync(path.join(out,`model-${st}.json`),JSON.stringify(model));
  console.log(st,model.items.length,'items',model.items.filter(i=>i.t==='raster').length,'raster');
  await p.close();
}
await b.close();})();
