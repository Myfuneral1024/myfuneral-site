/* 나만의장례 관리자 도구 공통 — 파일 저장 · 공유 (2026-12-06)
   - 보통 브라우저 : 바로 내려받기
   - 카카오톡 · 네이버 등 앱 안 브라우저(내려받기가 막힐 때가 많음) : 이미지를 띄워 길게 눌러 저장하시도록
   - 휴대폰 공유(카톡으로 보내기) : navigator.share */
(function(){
'use strict';
let TOAST=()=>{};
const toBlob=(cv,type,q)=>new Promise((res,rej)=>{ try{ cv.toBlob(b=>b?res(b):rej(new Error('blob')),type,q); }catch(e){ rej(e); } });
const IN_APP=/KAKAOTALK|NAVER\(inapp|Instagram|FBAN|FBAV|Line\//i.test(navigator.userAgent||'');
const CAN_SHARE=(function(){ try{ return !!(navigator.share&&navigator.canShare&&navigator.canShare({files:[new File([''],'a.png',{type:'image/png'})]})); }catch(e){ return false; } })();
function dl(name,blob){ const u=URL.createObjectURL(blob), a=document.createElement('a'); a.href=u; a.download=name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(u),8000); }

/* 내려받기가 안 되는 브라우저 : 이미지를 띄워 길게 눌러 저장 */
function fallback(canvases){
  let ov=document.getElementById('mf-fb'); if(ov) ov.remove();
  ov=document.createElement('div'); ov.id='mf-fb'; ov.setAttribute('role','dialog'); ov.setAttribute('aria-modal','true'); ov.setAttribute('aria-labelledby','mf-fb-h');
  ov.style.cssText='position:fixed;inset:0;z-index:60;background:rgba(20,20,20,.72);overflow:auto;padding:16px;-webkit-overflow-scrolling:touch';
  const box=document.createElement('div'); box.style.cssText='max-width:720px;margin:0 auto;background:#fff;color:#1e1e1d;border-radius:4px;padding:18px 16px;display:flex;flex-direction:column;gap:12px';
  const h=document.createElement('h2'); h.id='mf-fb-h'; h.textContent='이미지를 길게 눌러 저장해 주십시오'; h.style.cssText='margin:0;font-size:19px;line-height:1.4';
  const p=document.createElement('p'); p.style.cssText='margin:0;font-size:15px;line-height:1.6;color:#3b3b39';
  p.textContent='지금 브라우저에서는 파일을 바로 저장하지 못할 수 있습니다. 아래 이미지를 길게 눌러 「사진에 저장」을 누르시거나, 오른쪽 위 메뉴에서 「다른 브라우저로 열기」(크롬 · 사파리)를 눌러 다시 해 주십시오.';
  const close=document.createElement('button'); close.type='button'; close.textContent='닫기';
  close.style.cssText='align-self:flex-end;min-height:48px;padding:0 22px;border:1px solid #1e1e1d;border-radius:4px;background:#fff;font:inherit;font-weight:700;cursor:pointer';
  box.append(h,p);
  canvases.forEach((cv,i)=>{ const im=document.createElement('img'); im.alt=(canvases.length>1?(i+1)+'쪽 ':'')+'저장할 이미지'; im.src=cv.toDataURL('image/png'); im.style.cssText='display:block;width:100%;height:auto;border:1px solid #dddddb'; box.appendChild(im); });
  box.appendChild(close); ov.appendChild(box); document.body.appendChild(ov);
  const done=()=>{ ov.remove(); document.removeEventListener('keydown',esc); };
  const esc=e=>{ if(e.key==='Escape') done(); };
  close.addEventListener('click',done); ov.addEventListener('click',e=>{ if(e.target===ov) done(); }); document.addEventListener('keydown',esc); close.focus(); }

/* files : [{name, blob}] · canvases : 저장이 안 될 때 띄울 그림 */
function save(files,canvases,ok){
  if(IN_APP&&canvases&&canvases.length){ fallback(canvases); return; }
  try{ files.forEach((f,i)=>setTimeout(()=>dl(f.name,f.blob),i*400)); TOAST(ok); }
  catch(e){ if(canvases&&canvases.length) fallback(canvases); else TOAST('파일을 저장하지 못했습니다'); } }
/* 휴대폰 공유 (카톡 등) : 안 되면 저장으로 */
function share(files,title,canvases,ok){
  const fs=files.map(f=>new File([f.blob],f.name,{type:f.blob.type||'image/png'}));
  return navigator.share({files:fs,title}).catch(e=>{ if(!e||e.name!=='AbortError') save(files,canvases,ok); }); }

window.MF={save,share,toBlob,fallback,CAN_SHARE,IN_APP,init:t=>{ TOAST=t; }};
})();
