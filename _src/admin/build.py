#!/usr/bin/env python3
"""나만의장례 관리자 메뉴 (/admin/) 만들기 — 2026-12-06

일반 손님이 열 수 없게, 화면 내용은 모두 비밀번호로 잠가(암호화해) 올린다.
이 저장소는 공개라서 원본(서식 화면)도 잠근 채(`_src/admin/src.enc`)로만 둔다.
비밀번호는 저장소에 두지 않는다 (claude.ai 프로젝트 기록 「관리자메뉴」 문서에 있음).

  비밀번호는 환경 변수로 넘긴다:  MF_ADMIN_PW='xxxx-xxxx-xxxx'

  python3 _src/admin/build.py                      # src.enc → admin/ (평소 빌드)
  python3 _src/admin/build.py --unpack /tmp/mfa    # 원본을 풀어 고칠 수 있게 꺼냄
  python3 _src/admin/build.py --src /tmp/mfa       # 고친 원본으로 빌드 + src.enc 다시 잠금
  python3 _src/admin/build.py --src /tmp/mfa --new-password   # 비밀번호를 바꿀 때 (원본을 먼저 옛 비밀번호로 꺼내 둔다)
  python3 _src/admin/build.py --out /tmp/x         # 시험 빌드 (저장소 admin/ 은 그대로)

잠그는 법: PBKDF2-SHA256(비밀번호, salt, 600000회) → AES-256-GCM. 브라우저는 WebCrypto 로 같은 셈을 해서 푼다.
비밀번호는 띄어쓰기 · 하이픈을 빼고 소문자로 맞춰 셈한다 (`norm`). 쪽마다 iv 는 내용에서 정해져(HMAC) 내용이 같으면 파일도 같다.
"""
import os, sys, json, zlib, hmac, hashlib, base64, unicodedata, argparse
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PARTS = os.path.join(HERE, 'parts')
ENC = os.path.join(HERE, 'src.enc')
ITER = 600000
PAGES = {'index.html': 'index.html', 'consult.html': 'consult/index.html', 'settle.html': 'settle/index.html', 'receipt.html': 'receipt/index.html'}
TITLE = {'index.html': '관리자 메뉴', 'consult.html': '상담서 · 장례 계획서', 'settle.html': '장례 정산서', 'receipt.html': '장례 영수증'}

b64 = lambda b: base64.b64encode(b).decode()
def norm(pw):
    pw = unicodedata.normalize('NFC', pw).lower()
    return ''.join(ch for ch in pw if not ch.isspace() and ch not in '-–—')
def derive(pw, salt):
    return hashlib.pbkdf2_hmac('sha256', norm(pw).encode(), salt, ITER, 32)
def seal(key, data):
    iv = hmac.new(key, data, hashlib.sha256).digest()[:12]
    return iv, AESGCM(key).encrypt(iv, data, None)
def part(name):
    return open(os.path.join(PARTS, name), encoding='utf-8').read()

def resolve(html):
    rep = {
        '<!--@@SYMBOLS@@-->': '<svg width="0" height="0" style="position:absolute;overflow:hidden" aria-hidden="true" focusable="false">' + part('symbols.html').strip() + '</svg>',
        '/*@@TELHY@@*/': part('telhy.js').rstrip(),
        '/*@@PAGECANVAS@@*/': part('pagecanvas.js').rstrip(),
        '/*@@SAVEJS@@*/': part('save.js').rstrip(),
        '@@MARK@@': part('mark.txt').strip(),
        '@@WORD@@': part('word.txt').strip(),
    }
    for k, v in rep.items():
        html = html.replace(k, v)
    assert '@@' not in html, '채우지 못한 자리가 있습니다'
    return html

GATE = '''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow"><meta name="referrer" content="no-referrer"><title>관리자 · 나만의장례</title><link rel="icon" href="/favicon.svg">
<style>
:root{--bg:#f5f5f3;--surface:#fff;--ink:#1e1e1d;--ink2:#3b3b39;--muted:#5e5e5b;--line:#dddddb;--edge:#9b9b97;--pine:#252525;--warn:#963a1c;color-scheme:light}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;min-height:100vh;background:var(--bg);color:var(--ink);font-family:"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",system-ui,sans-serif;font-size:16px;line-height:1.6;word-break:keep-all;display:flex;align-items:center;justify-content:center;padding:24px 18px}
.g{width:100%;max-width:400px;background:var(--surface);border:1px solid var(--line);border-top:4px solid var(--pine);border-radius:4px;padding:28px 22px 22px}
.g svg{display:block;color:var(--pine);margin-bottom:14px}
h1{font-size:23px;line-height:1.35;margin:0}
p{margin:8px 0 0;color:var(--ink2)}
form{margin-top:20px;display:flex;flex-direction:column;gap:10px}
label{font-size:14px;font-weight:700;color:var(--ink2)}
input[type=password]{width:100%;min-height:50px;padding:0 12px;border:1px solid var(--edge);border-radius:4px;font:inherit;font-size:17px;letter-spacing:.04em;background:#fff;color:var(--ink)}
.ck{display:flex;align-items:center;gap:10px;min-height:44px;font-weight:500;cursor:pointer}
.ck input{width:22px;height:22px;margin:0;accent-color:var(--pine)}
button{min-height:50px;border:1px solid var(--pine);border-radius:4px;background:var(--pine);color:#fff;font:inherit;font-weight:700;font-size:17px;cursor:pointer}
button:disabled{opacity:.6;cursor:progress}
:focus-visible{outline:2px solid var(--pine);outline-offset:2px}
#err{min-height:1.6em;margin:2px 0 0;color:var(--warn);font-size:15px;font-weight:700}
.home{display:inline-flex;align-items:center;min-height:44px;margin-top:6px;color:var(--ink2);font-size:15px}
</style></head><body>
<main class="g" id="g" hidden>
<svg width="40" height="41" viewBox="0 0 163 166" aria-hidden="true" focusable="false">__MARK__</svg>
<h1>관리자 전용 화면</h1>
<p>__TITLE__ · 나만의장례 장례지도사가 쓰는 화면입니다. 비밀번호를 넣어 주십시오.</p>
<form id="f" autocomplete="on"><input type="text" name="username" value="나만의장례 관리자" autocomplete="username" hidden>
<label for="pw">비밀번호</label><input id="pw" name="password" type="password" autocomplete="current-password" autocapitalize="none" autocorrect="off" spellcheck="false" required>
<label class="ck"><input type="checkbox" id="keep" checked>이 기기에서 기억하기</label>
<button id="go">열기</button><p id="err" role="alert"></p></form>
<a class="home" href="/">← 홈페이지로</a>
</main>
<script>
(function(){'use strict';
var D=__DATA__, K='mf-admin-k';
var g=document.getElementById('g'), f=document.getElementById('f'), pw=document.getElementById('pw'), keep=document.getElementById('keep'), go=document.getElementById('go'), err=document.getElementById('err');
function b64(s){ var b=atob(s), u=new Uint8Array(b.length); for(var i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }
function s64(u){ var s=''; for(var i=0;i<u.length;i++) s+=String.fromCharCode(u[i]); return btoa(s); }
function stores(){ var a=[]; try{ a.push(localStorage); }catch(e){} try{ a.push(sessionStorage); }catch(e){} return a; }
function getKey(){ var a=stores(); for(var i=0;i<a.length;i++){ try{ var v=JSON.parse(a[i].getItem(K)||'null'); if(v&&v.s===D.s) return b64(v.k); }catch(e){} } return null; }
function putKey(raw,k){ var v=JSON.stringify({s:D.s,k:s64(raw)}); try{ (k?localStorage:sessionStorage).setItem(K,v); }catch(e){} }
function drop(){ stores().forEach(function(st){ try{ st.removeItem(K); }catch(e){} }); }
function norm(p){ return p.normalize('NFC').toLowerCase().replace(/[\\s\\-\\u2013\\u2014]/g,''); }
function open(raw){ return crypto.subtle.importKey('raw',raw,'AES-GCM',false,['decrypt']).then(function(key){ return crypto.subtle.decrypt({name:'AES-GCM',iv:b64(D.v)},key,b64(D.c)); }).then(function(pt){ return new TextDecoder().decode(pt); }); }
function derive(p){ return crypto.subtle.importKey('raw',new TextEncoder().encode(norm(p)),'PBKDF2',false,['deriveBits']).then(function(k){ return crypto.subtle.deriveBits({name:'PBKDF2',salt:b64(D.s),iterations:D.i,hash:'SHA-256'},k,256); }).then(function(b){ return new Uint8Array(b); }); }
function show(html){ var go=function(){ setTimeout(function(){ document.open(); document.write(html); document.close(); },0); }; if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go(); }   /* 읽는 중에 쓰면 화면 안에 끼어들어 모양이 깨짐 → 다 읽은 뒤 바꿈 */
function ask(){ g.hidden=false; if(!(window.crypto&&crypto.subtle)){ err.textContent='이 주소에서는 열 수 없습니다. https://www.myfuneral.co.kr 로 열어 주십시오.'; go.disabled=true; return; } pw.focus(); }
var raw=null; try{ raw=getKey(); }catch(e){}
if(raw&&window.crypto&&crypto.subtle){ open(raw).then(show,function(){ drop(); ask(); }); } else ask();
f.addEventListener('submit',function(e){ e.preventDefault(); if(!pw.value) return; go.disabled=true; go.textContent='여는 중…'; err.textContent='';
  derive(pw.value).then(function(r){ return open(r).then(function(html){ putKey(r,keep.checked); show(html); }); }).catch(function(){ go.disabled=false; go.textContent='열기'; err.textContent='비밀번호가 맞지 않습니다. 다시 넣어 주십시오.'; pw.select(); });
});
})();
</script>
</body></html>
'''

def gate(key, salt, html, title):
    iv, ct = seal(key, html.encode('utf-8'))
    data = json.dumps({'s': b64(salt), 'i': ITER, 'v': b64(iv), 'c': b64(ct)})
    mark = part('symbols.html').split('<symbol id="lg-mark" viewBox="0 0 163 166">')[1].split('</symbol>')[0]
    return GATE.replace('__DATA__', data).replace('__MARK__', mark).replace('__TITLE__', title)

def pack(key, salt, src):
    blob = zlib.compress(json.dumps(src, ensure_ascii=False, sort_keys=True).encode('utf-8'), 9)
    iv, ct = seal(key, blob)
    return json.dumps({'s': b64(salt), 'i': ITER, 'v': b64(iv), 'c': b64(ct)}, indent=0) + '\n'

def unpack(pw):
    d = json.load(open(ENC))
    salt = base64.b64decode(d['s'])
    key = derive(pw, salt)
    try:
        blob = AESGCM(key).decrypt(base64.b64decode(d['v']), base64.b64decode(d['c']), None)
    except Exception:
        sys.exit('비밀번호가 맞지 않습니다 (src.enc 를 풀 수 없음). 비밀번호를 바꾸려면 --src 와 --new-password 를 함께 쓰십시오.')
    return key, salt, json.loads(zlib.decompress(blob).decode('utf-8'))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', help='고친 원본 폴더 (index.html · consult.html · settle.html · receipt.html)')
    ap.add_argument('--unpack', help='원본을 풀어 이 폴더에 꺼냄')
    ap.add_argument('--out', help='공개 파일을 쓸 곳 (기본: 저장소 맨 위, admin/ 아래)')
    ap.add_argument('--new-password', action='store_true')
    a = ap.parse_args()
    pw = os.environ.get('MF_ADMIN_PW', '')
    if len(norm(pw)) < 10:
        sys.exit('MF_ADMIN_PW 에 비밀번호(10자 이상)를 넣어 주십시오.')
    if a.unpack:
        _, _, src = unpack(pw)
        os.makedirs(a.unpack, exist_ok=True)
        for n, s in src.items():
            open(os.path.join(a.unpack, n), 'w', encoding='utf-8').write(s)
        print('원본을 꺼냈습니다:', a.unpack, sorted(src))
        return
    if a.src:
        src = {n: open(os.path.join(a.src, n), encoding='utf-8').read() for n in PAGES}
        if os.path.exists(ENC) and not a.new_password:
            key, salt, _ = unpack(pw)
        else:
            salt = os.urandom(16); key = derive(pw, salt)
        open(ENC, 'w').write(pack(key, salt, src))
    else:
        key, salt, src = unpack(pw)
    out = os.path.join(a.out or ROOT, 'admin')
    for n, rel in PAGES.items():
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(gate(key, salt, resolve(src[n]), TITLE[n]))
        print('잠금', rel, len(src[n]))
    print('완료:', out)

if __name__ == '__main__':
    main()
