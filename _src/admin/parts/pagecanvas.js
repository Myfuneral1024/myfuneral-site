const PATH={'lg-mark':[new Path2D($('#lg-mark path').getAttribute('d')),163,166],'lg-word':[new Path2D($('#lg-word path').getAttribute('d')),527,100]};
const clear=c=>!c||c==='transparent'||/rgba\([^)]*,\s*0\)$/.test(c);
function pageCanvas(page,outW){
  const pr=page.getBoundingClientRect(), s0=pr.width/page.offsetWidth, W=page.offsetWidth, H=page.offsetHeight, k=outW/W;
  const cv=document.createElement('canvas'); cv.width=Math.round(W*k); cv.height=Math.round(H*k); cv.setAttribute('lang','ko'); const x=cv.getContext('2d'); try{ x.lang='ko'; }catch(e){} x.scale(k,k);
  x.fillStyle='#ffffff'; x.fillRect(0,0,W,H);
  const R=r=>({x:(r.left-pr.left)/s0,y:(r.top-pr.top)/s0,w:r.width/s0,h:r.height/s0});
  const bg=[], bd=[], fg=[], rng=document.createRange();
  (function walk(el,fp){ const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden') return;
    const b=R(el.getBoundingClientRect());
    let f=fp; const ow=el.offsetWidth; if(ow>=40){ const r=b.w/ow; if(Math.abs(r-fp)>0.03) f=r; }   /* 안쪽이 줄여져(transform) 있으면 글자 · 선도 같은 만큼 (2026-12-06 정산서 한 장 맞춤) */
    if(el.tagName.toLowerCase()==='svg'){ const u=el.querySelector('use'), id=u&&(u.getAttribute('href')||'').replace('#',''), p=PATH[id];
      if(p) fg.push(()=>{ x.save(); x.translate(b.x,b.y); x.scale(b.w/p[1],b.h/p[2]); x.fillStyle=cs.color; x.fill(p[0],'evenodd'); x.restore(); }); return; }
    if(!clear(cs.backgroundColor)){ const rr=parseFloat(cs.borderTopLeftRadius)||0; bg.push(()=>{ x.fillStyle=cs.backgroundColor; if(rr&&x.roundRect){ x.beginPath(); x.roundRect(b.x,b.y,b.w,b.h,Math.min(rr,b.w/2,b.h/2)); x.fill(); } else x.fillRect(b.x,b.y,b.w,b.h); }); }   /* 둥근 모서리(상담서 동그라미 번호)도 (2026-12-06) */
    const cell=/^(td|th|table)$/i.test(el.tagName), z=el.tagName==='TABLE'?2:1;
    ['Top','Right','Bottom','Left'].forEach(sd=>{ const w=parseFloat(cs['border'+sd+'Width'])*f, st=cs['border'+sd+'Style'], col=cs['border'+sd+'Color'];
      if(!w||st==='none'||st==='hidden'||clear(col)) return; const h=cell?w/2:0;
      const r=sd==='Top'?[b.x-h,b.y-h,b.w+2*h,w]:sd==='Bottom'?[b.x-h,b.y+b.h-w+h,b.w+2*h,w]:sd==='Left'?[b.x-h,b.y-h,w,b.h+2*h]:[b.x+b.w-w+h,b.y-h,w,b.h+2*h];
      bd.push({z,f:()=>{ x.fillStyle=col; x.fillRect(r[0],r[1],r[2],r[3]); }}); });
    el.childNodes.forEach(n=>{ if(n.nodeType===1) walk(n,f); else if(n.nodeType===3&&n.nodeValue.trim()) text(n,cs,f); });
  })(page,1);
  function text(n,cs,f){ const fs=parseFloat(cs.fontSize)*f, t=n.nodeValue, ls=(parseFloat(cs.letterSpacing)||0)*f, font=cs.fontStyle+' '+cs.fontWeight+' '+fs+'px '+cs.fontFamily, col=cs.color;
    const strike=/line-through/.test(cs.textDecorationLine||cs.textDecoration||'');
    const segs=[]; if(ls){ for(let i=0;i<t.length;i++) segs.push([i,1]); } else { const re=/\S+/g; let m; while((m=re.exec(t))) segs.push([m.index,m[0].length]); }
    segs.forEach(([i,l])=>{ const s=t.substr(i,l); if(!s.trim()) return; rng.setStart(n,i); rng.setEnd(n,i+l); const rs=rng.getClientRects(); if(!rs.length) return; const b=R(rs[0]);
      fg.push(()=>{ x.font=font; x.fillStyle=col; x.textBaseline='alphabetic'; const m=x.measureText(s), A=m.fontBoundingBoxAscent||fs*0.88, D=m.fontBoundingBoxDescent||fs*0.24;
        x.fillText(s,b.x+(b.w-m.width)/2*(l===1||Math.abs(b.w-m.width)>1?1:0),b.y+(b.h-(A+D))/2+A); }); });   /* 글자 폭이 화면과 다르면 (가운뎃점 등) 화면 칸 가운데에 */
    if(strike){ rng.selectNodeContents(n); [...rng.getClientRects()].forEach(r0=>{ const b=R(r0); fg.push(()=>{ x.fillStyle=col; x.fillRect(b.x,b.y+b.h*0.56,b.w,Math.max(0.75,fs/16)); }); }); } }
  bg.forEach(f=>f()); bd.sort((a,b)=>a.z-b.z).forEach(o=>o.f()); fg.forEach(f=>f());
  return cv; }