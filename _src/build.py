#!/usr/bin/env python3
"""나만의장례 홈페이지 빌드
원본 _src/src.html 하나에서 메뉴별 페이지를 만든다.

  python3 _src/build.py            → 저장소 맨 위(공개되는 곳)에 페이지를 다시 만든다
  python3 _src/build.py --out DIR  → DIR에 따로 만든다 (확인용, 고정 파일도 함께 복사)

만들어지는 것: index.html, ROUTES 화면마다 폴더/index.html (안내 화면 gajokjang · sangjo · support · jibang 포함),
assets/site.<해시>.css · .js(최근 8판 보관, versions.json), assets/site.css · site.js(예전 페이지용), sitemap.xml, 404.html
그대로 두는 것: CNAME, favicon.svg, apple-touch-icon.png, og.png, robots.txt, naver….html, assets/fonts/
"""
import os, re, shutil, sys, html, datetime, hashlib, json, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src.html')
ROOT = os.path.dirname(HERE)
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else ROOT
BASE = 'https://www.myfuneral.co.kr'
VER = datetime.datetime.now().strftime('%Y%m%d%H%M')
TODAY = datetime.date.today().isoformat()
ROUTES = ['urgent', 'nobinso', 'price', 'print', 'date', 'clan', 'chon', 'manners', 'urn', 'gajokjang', 'sangjo', 'support', 'jibang', 'catalog']  # 안내 화면 4개 · 지방 쓰는 법은 메뉴에 없음 (urn · catalog 는 2026-12-08부터 「유골함 ▾」 안)
STATIC = ['CNAME', 'favicon.svg', 'apple-touch-icon.png', 'og.png', 'robots.txt',
          'naverb64ba87306a5179497b82d3c875bb21e.html']

META = {
    'home': ('나만의장례 | 소규모 가족장 · 무빈소장 전문 후불제 상조',
             '저렴한 장례가 아닙니다. 합리적 간소화입니다. 소규모 가족장 · 무빈소장 전문 나만의장례, 24시간 장례 접수 1661-4214. 장례를 마친 뒤 정산합니다.'),
    'urgent': ('장례가 발생하셨다면 · 임종 후 할 일 | 나만의장례',
               '병원 · 요양병원 · 자택 · 사고 등 임종 장소에 따라 먼저 할 일, 챙겨 둘 것, 장례 후 사망신고까지 정리했습니다. 1661-4214로 전화하시면 나만의장례가 이송부터 장지까지 모두 맡아 드립니다.'),
    'nobinso': ('무빈소 장례 139만 원 · 전국 어디서나 | 나만의장례',
                '빈소 없이 가족끼리 조용히 모시는 무빈소 장례를 전국 어디서나 진행합니다. 무빈소장 상품 139만 원(화장 기준)에 들어 있는 것, 진행 순서, 따로 내는 비용, 자주 묻는 질문을 정리했습니다. 24시간 상담 1661-4214.'),
    'price': ('장례 비용 · 무빈소장 · 가족장 상품 | 나만의장례 후불제 상조',
              '무빈소장 139만 원 · 가족장 199만 원. 장례지도사 · 입관지도사 · 관 · 입관용품은 상품에 들어 있고, 수의 · 꽃장식 · 장의 차량 같은 항목은 금액을 모두 보여 드립니다. 쓰지 않으실 항목은 빼고 필요한 것은 더하면 장례 비용이 바로 나옵니다. 미리 내는 돈 없이 장례를 마친 뒤 정산합니다.'),
    'print': ('지방·서식 출력 · 위패 · 축문 · 명정 예시 | 나만의장례',
              '고인 정보를 한 번 입력하면 지방(위패), 축문, 상중 안내문, 부의 봉투를 실물 크기로 바로 인쇄하거나 PDF로 받습니다. 명정 쓰는 예와 부고 · 감사 문자도 볼 수 있습니다. 회원가입 없이 무료.'),
    'date': ('삼우제 · 49재 · 기일 날짜 계산 · 음력 달력 | 나만의장례',
             '돌아가신 날만 넣으면 발인, 삼우제, 49재, 100일, 첫 기일(음력)을 양력 날짜로 바로 계산합니다. 사망신고 · 상속 포기 · 상속세 같은 장례 후 서류 기한과 음력 달력, 손 없는 날까지 한눈에 봅니다.'),
    'clan': ('본관 찾기 · 성씨 본관 한자 검색 | 나만의장례',
             '김해 김씨, 밀양 박씨처럼 본관을 한글로 찾으면 한자 본관과 성을 알려 드립니다. 139개 성씨, 423개 본관. 지방 · 명정 · 축문에 바로 넣을 수 있습니다.'),
    'chon': ('촌수 계산 · 가족 호칭 정리 | 나만의장례',
             '아버지의 사촌 동생, 어머니와 고모 사이처럼 헷갈리는 촌수와 호칭을 바로 계산합니다. 친가 · 외가 · 처가 · 시가 호칭을 지도로 볼 수 있습니다.'),
    'urn': ('유골함 고르는 법 · 일반함과 진공함 차이 | 나만의장례',
            '봉안당 · 봉안묘 · 수목장, 모실 곳에 따라 맞는 유골함이 다릅니다. 일반함과 진공함의 속 구조와 차이, 유골함 비용(별도 · 실제 카탈로그를 보고 상담으로 결정), 봉안당 칸 크기 확인까지 정리했습니다. 24시간 상담 1661-4214.'),
    'gajokjang': ('가족장 비용 · 진행 순서 · 199만 원 상품 | 나만의장례 후불제 상조',
                  '가까운 가족과 친지만 모시는 가족장을 전국 어디서나 진행합니다. 199만 원 상품의 기본 구성, 3일 진행 순서, 따로 내는 비용, 무빈소장과의 차이를 정리했습니다. 24시간 상담 1661-4214.'),
    'sangjo': ('상조에 가입했는데 무빈소 · 가족장으로 하려면 | 나만의장례',
               '부모님이 가입해 두신 상조가 있을 때 확인할 것을 정리했습니다. 가입 여부 조회, 그대로 쓸 때 물어볼 것, 해약환급금 기준, 상조회사가 문을 닫았을 때. 24시간 상담 1661-4214.'),
    'support': ('수급자 · 국가유공자 장례, 장제급여 신청 | 나만의장례',
                '생계 · 의료 · 주거급여 수급자가 돌아가시면 장제급여를 받을 수 있습니다. 신청하는 곳과 서류, 국가유공자 안장 지원, 나만의장례 20만 원 할인을 정리했습니다. 24시간 상담 1661-4214.'),
    'jibang': ('지방 쓰는 법 · 아버지 어머니 지방 예시 · 무료 출력 | 나만의장례',
               '현고학생부군신위처럼 모시는 분마다 다른 지방 쓰는 법을 표로 정리했습니다. 종이 크기, 두 분을 함께 모실 때, 본관 쓰는 법까지 보고 지방·서식 출력에서 무료로 바로 인쇄할 수 있습니다.'),
    'catalog': ('유골함 카탈로그 · 진공함 · 합골함 · 수목함 가격 | 나만의장례',
                '나만의장례가 준비해 드리는 태림원 유골함 66가지와 금액입니다. 수목함 20만 원부터 진공함 · 별자리 탄생석 진공함 · 명품 자개함 · 합골함까지. 모실 곳과 봉안당 칸 크기에 맞춰 상담으로 골라 드립니다. 24시간 1661-4214.'),
    'manners': ('조문 예절 · 부의 봉투 쓰는 법 | 나만의장례',
                '조문 순서, 절하는 법과 공수, 위로의 말, 삼가야 할 것, 부의 봉투 쓰는 법과 부의금 관례까지 처음 가는 조문에 필요한 예절을 정리했습니다.'),
}


def one(s, old, new, label):
    n = s.count(old)
    if n != 1:
        sys.exit(f'[{label}] 찾는 글이 {n}번 나옵니다')
    return s.replace(old, new)


src = open(SRC, encoding='utf-8').read()

# ── 1. 조각 나누기 ──
m = re.search(r'<style>\n(.*?)</style>', src, re.S)
CSS = m.group(1)
m = re.search(r'<script>\n(\(function\(\)\{.*?\}\)\(\);)\n</script>', src, re.S)
JS = m.group(1)
head_common = re.search(r'(<meta name="theme-color".*?<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>)', src, re.S).group(1)
head_common = head_common.replace('href="favicon.svg"', 'href="/favicon.svg"').replace('href="apple-touch-icon.png"', 'href="/apple-touch-icon.png"')
reset = re.search(r'(<style>:root\{color-scheme.*?</style>)', src).group(1)
naver = re.search(r'(<meta name="naver-site-verification"[^>]*>)', src).group(1)
body = src[src.index('<body>') + len('<body>\n'):src.index('<script src="https://cdnjs')]
pre_main = body[:body.index('<main>')]
post_main = body[body.index('</main>') + len('</main>\n'):]
main = body[body.index('<main>') + len('<main>\n'):body.index('</main>')]
SECTIONS = {}
for sm in re.finditer(r'<section class="page" data-page="(\w+)".*?\n</section>\n', main, re.S):
    SECTIONS[sm.group(1)] = sm.group(0)
assert list(SECTIONS) == ['home'] + ROUTES, list(SECTIONS)
JSPDF = re.search(r'(<script src="https://cdnjs[^>]*></script>)', src).group(1)


# ── 2. 주소 바꾸기 (#price → /price/) ──
def fix_links(s):
    s = s.replace('href="#print" data-goto-tab="env"', 'href="/print/?tab=env"')
    s = s.replace('href="#print" data-goto-tab="tx"', 'href="/print/?tab=tx"')
    s = s.replace('href="#print" data-goto-tab="ck"', 'href="/print/?tab=ck"')
    s = s.replace('href="#date" data-goto="after"', 'href="/date/#after"')
    s = s.replace('href="#price" data-goto="prepaid"', 'href="/price/#prepaid"')
    s = s.replace('href="#price" data-goto="upgrade"', 'href="/price/#upgrade"')
    s = re.sub(r'href="#print" data-goto-rel="(\w+)"', r'href="/print/?rel=\1"', s)  # 지방 안내 → 그 관계로 출력실
    for t in ('nob', 'fam', 'gen'):  # 비용 계산에 그 상품이 골라진 채로
        s = s.replace(f'href="#price" data-goto-type="{t}"', f'href="/price/?type={t}"')
    s = s.replace('href="#home"', 'href="/"')
    for r in ROUTES:
        s = s.replace(f'href="#{r}"', f'href="/{r}/"')
    return s


# 전화번호 · 시간처럼 중간에서 줄이 바뀌면 읽기 불편한 것은 한 덩어리로 (글자 부분에만, 태그 · 스크립트 안은 건드리지 않음)
NOBR = re.compile(r'(\d{3}-\d{2}-\d{5}|\d{2,4}-\d{3,4}(?:-\d{4})?|\d{1,2}:\d{2} – \d{1,2}:\d{2}|\d+%[을를은는이가의]|@나만의장례[가-힣]?|[가-힣0-9]+ ~ [가-힣0-9]+)')  # 전화번호 · 시간 · 「200%를」 · 「@나만의장례를」 · 「초재 ~ 칠재」
# 「빼 주세요 · 골라 주세요 · 보여 드릴게요 · 꾸려 두었어요」가 두 줄로 갈리지 않게 (2026-11-01 사용자 지적)
AUX = re.compile(r'(?<=[가-힣]) (?=(?:주세요|주시면|주시고|주셔도|주십시오|주십니다|드려요|드릴게요|드립니다|드리겠습니다|드리고|드리는|드리며|두었어요|두었습니다|두세요|두십시오|두시면|두셔도)(?![가-힣]))')


def nobr(h):
    out = []; skip = False
    for part in re.split(r'(<[^>]+>)', h):
        if part.startswith('<'):
            m = re.match(r'<\s*(/?)([a-zA-Z]+)', part)
            if m and m.group(2).lower() in ('script', 'style', 'textarea', 'svg') and not part.rstrip().endswith('/>'):
                skip = not m.group(1)
            out.append(part)
        elif re.search(r'<(a|button)\b[^>]*class="[^"]*\bbtn\b', out[-1] if out else ''):
            out.append(part)  # 버튼 안은 그대로 (버튼은 flex라 덩어리로 나누면 간격이 벌어짐)
        else:
            out.append(part if skip else AUX.sub('\u00a0', NOBR.sub(r'<span class="nw">\1</span>', part).replace(' · ', '\u00a0· ').replace('만 원', '만\u00a0원')))  # 「145만 원」이 두 줄로 갈리지 않게 · 가운뎃점이 줄 맨 앞에 오지 않게 · 「빼 / 주세요」처럼 끊기지 않게
    return ''.join(out)


pre_main = fix_links(pre_main)
post_main = fix_links(post_main)
SECTIONS = {k: nobr(fix_links(v)) for k, v in SECTIONS.items()}
pre_main = nobr(pre_main)
post_main = nobr(post_main)

# ── 3. 스크립트 고치기 ──
js = JS
start = js.index('/* ── 화면 이동 ── */')
end = js.index("window.addEventListener('hashchange',route);") + len("window.addEventListener('hashchange',route);")
js = js[:start] + r"""/* ── 화면 이동 (메뉴마다 주소가 따로 있음) ── */
const PAGES=['home','urgent','nobinso','price','print','date','clan','chon','manners','urn','gajokjang','sangjo','support','jibang','catalog'];
const PAGE=(function(){ const b=document.body.getAttribute('data-route'); return PAGES.indexOf(b)>=0?b:'home'; })();
function route(){
  const p=PAGE;
  const href=p==='home'?'/':'/'+p+'/';
  $$('.nav a').forEach(a=>{ if(a.getAttribute('href')===href) a.setAttribute('aria-current','page'); else a.removeAttribute('aria-current'); });
  const nv=$('.nav'), cur=$('.nav a[aria-current="page"]');
  if(nv) nv.scrollLeft=cur?Math.max(0,cur.offsetLeft-(nv.clientWidth-cur.offsetWidth)/2):0;
  if(p==='print') renderPrint();
  if(p==='chon') renderChonAll(true);
  if(p==='price') renderPrice();
  if(p==='clan') renderClanPage();
  if(p==='date') renderDate();
}""" + js[end:]

js = one(js, "b.addEventListener('click',()=>{ PS.c1=c; PS.man=false; toast(clanLabel(c)+' '+c.bh+c.sh+' · 지방·서식 출력의 고인 본관에 넣었습니다'); location.hash='print'; }); return b; }",
         "b.addEventListener('click',()=>{ location.href='/print/?clan='+CLANS.indexOf(c); }); return b; }", 'clan-card')
js = one(js, "b.href='#print';", "b.href='/print/?rel='+encodeURIComponent(rel);", 'jibang-link')

old_start = """/* ── 시작 ── */
bindPrint(); bindPrice(); bindChon(); bindDate();
$('#clan-q').addEventListener('input',()=>{ clanSur=''; renderClanPage(); });
route();"""
new_start = r"""/* ── 시작 : 이 주소의 화면만 준비 (입력한 내용은 어디에도 저장하지 않음) ── */
try{ localStorage.removeItem('mf-hist'); ['mf-ps','mf-pr','mf-ch'].forEach(k=>sessionStorage.removeItem(k)); }catch(e){}
if(PAGE==='print'){
  const q=new URLSearchParams(location.search); let msg='';
  const t=q.get('tab'); if(t&&['jb','mj','ck','sj','env','tx'].indexOf(t)>=0) PS.tab=t;
  const r=q.get('rel'); if(r&&Object.prototype.hasOwnProperty.call(REL,r)){ PS.rel=r; PS.tab='jb'; if(!REL[r].gen) PS.pair=false; msg='고르신 관계로 지방을 준비했습니다'; }
  const ci=q.get('clan'); if(ci!==null&&/^\d+$/.test(ci)&&CLANS[+ci]){ const c=CLANS[+ci]; PS.c1=c; PS.man=false; msg=clanLabel(c)+' '+c.bh+c.sh+' · 고인 본관에 넣었습니다'; }
  if(location.search) try{ history.replaceState(null,'',location.pathname); }catch(e){}
  bindPrint();
  if(msg) setTimeout(()=>toast(msg),400);
}
if(PAGE==='price') bindPrice();
if(PAGE==='chon') bindChon();
if(PAGE==='date') try{ bindDate(); }catch(e){}
if(PAGE==='clan') $('#clan-q').addEventListener('input',()=>{ clanSur=''; renderClanPage(); });
route();"""
js = one(js, old_start, new_start, 'start')
assert "location.hash" not in js, 'location.hash 남음'
assert "'#print'" not in js


# ── 4. 페이지 만들기 ──
SAVE_NOTE = '<span class="ft-save"><br>적으신 내용은 어디에도 저장되지 않습니다.</span>'
SAVE_PAGES = ('price', 'print', 'date', 'clan', 'chon')


def page(p):
    title, desc = META[p]
    url = BASE + ('/' if p == 'home' else f'/{p}/')
    e = html.escape
    head = [
        '<!doctype html>', '<html lang="ko">', '<head>', '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f'<title>{e(title)}</title>',
        f'<meta name="description" content="{e(desc)}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="나만의장례">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{BASE}/og.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<link rel="canonical" href="{url}">',
    ]
    if p == 'home':
        head.append(naver)
        head.append('<script>(function(){var h=location.hash.slice(1);if(/^(' + '|'.join(ROUTES) + r')$/.test(h))location.replace("/"+h+"/");})();</script>')
        head.append('<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"WebSite","name":"나만의장례","url":"' + BASE + '/"},{"@type":"Organization","name":"나만의장례","url":"' + BASE + '/","logo":"' + BASE + '/apple-touch-icon.png","telephone":"+82-1661-4214","sameAs":["https://pf.kakao.com/_BxnMxhX"]}]}</script>')
    if p == 'print':
        head_common_p = head_common + '\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@500;700;800&family=Yuji+Syuku&display=swap">\n<style>@font-face{font-family:"ChosunGs";src:url("/assets/fonts/chosungs.woff") format("woff");font-display:swap}</style>'
    elif p == 'jibang':  # 지방 글자(妣 · 辟)가 있는 고급 명조를 이 화면 한자만 받아 씀
        hz = ''.join(sorted(set(re.findall(r'[\u3400-\u9fff]', SECTIONS['jibang']))))
        head_common_p = head_common + f'\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@800&display=swap&text={urllib.parse.quote(hz)}">'
    else:
        head_common_p = head_common
    head_common_p += '\n<script type="speculationrules">{"prefetch":[{"where":{"href_matches":"/*"},"eagerness":"moderate"}]}</script>'
    head += [head_common_p, f'<link rel="stylesheet" href="/assets/{CSS_FILE}">', '</head>', f'<body data-route="{p}">']
    nav_pre = pre_main
    if p != 'home' and f'<a href="/{p}/">' in nav_pre:  # 메뉴에 있는 화면만 표시
        nav_pre = one(nav_pre, f'<a href="/{p}/">', f'<a href="/{p}/" aria-current="page">', 'nav-' + p)
    sec = SECTIONS[p].replace(' hidden>', '>', 1) if p != 'home' else SECTIONS[p]
    first_tag = sec.split('\n', 1)[0]
    assert ' hidden' not in first_tag, first_tag
    scripts = (JSPDF + '\n' if p == 'print' else '') + f'<script src="/assets/{JS_FILE}"></script>'
    pm = post_main if p in SAVE_PAGES else one(post_main, SAVE_NOTE, '', 'ft-save-' + p)  # 「적으신 내용은 …」은 입력하는 화면에만 (2026-12-10)
    return '\n'.join(head) + '\n' + nav_pre + '<main>\n' + sec + '</main>\n' + pm + scripts + '\n</body>\n</html>\n'


# 스크립트 · 스타일은 내용으로 이름을 붙인다 (site.<해시>.js).
# GitHub Pages는 ?v= 를 무시하므로, 휴대폰에 남아 있던 예전 페이지가 새 스크립트를 받아 멈추는 일이 생겼다.
# 이름이 내용마다 다르면 예전 페이지는 예전 파일을, 새 페이지는 새 파일을 부른다. 최근 8판은 지우지 않고 남겨 둔다.
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
JS_TXT = js + '\n'
CSS_FILE = 'site.' + hashlib.md5(CSS.encode('utf-8')).hexdigest()[:10] + '.css'
JS_FILE = 'site.' + hashlib.md5(JS_TXT.encode('utf-8')).hexdigest()[:10] + '.js'
for name, txt in [(CSS_FILE, CSS), (JS_FILE, JS_TXT), ('site.css', CSS), ('site.js', JS_TXT)]:
    open(os.path.join(OUT, 'assets', name), 'w', encoding='utf-8').write(txt)
VF = os.path.join(ROOT, 'assets', 'versions.json')
try:
    vers = json.load(open(VF, encoding='utf-8'))
except Exception:
    vers = []
vers = [v for v in vers if v != [CSS_FILE, JS_FILE]] + [[CSS_FILE, JS_FILE]]
vers = vers[-8:]
keep = {f for v in vers for f in v}
if os.path.abspath(OUT) == os.path.abspath(ROOT):
    json.dump(vers, open(VF, 'w', encoding='utf-8'), indent=0)
    for f in os.listdir(os.path.join(ROOT, 'assets')):
        if re.fullmatch(r'site\.[0-9a-f]{10}\.(js|css)', f) and f not in keep:
            os.remove(os.path.join(ROOT, 'assets', f))
for p in ['home'] + ROUTES:
    path = os.path.join(OUT, 'index.html') if p == 'home' else os.path.join(OUT, p, 'index.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(page(p))
if os.path.abspath(OUT) != os.path.abspath(ROOT):
    for f in STATIC + ['assets/fonts/chosungs.woff']:
        a = os.path.join(ROOT, f)
        if os.path.exists(a):
            os.makedirs(os.path.dirname(os.path.join(OUT, f)), exist_ok=True)
            shutil.copy(a, os.path.join(OUT, f))

# 사이트맵
urls = [BASE + '/'] + [f'{BASE}/{r}/' for r in ROUTES]
open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url>\n    <loc>{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>\n' for u in urls)
    + '</urlset>\n')

# 404 : 예전 Framer 주소와 옛 #주소를 새 페이지로
open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write("""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>나만의장례</title>
<script>
(function(){
  var p=location.pathname.replace(/\\/+$/,'').toLowerCase();
  var m={'/services':'/price/','/faq':'/','/brand':'/','/cemetery':'/','/contact':'/'};
  location.replace(m[p]||'/');
})();
</script>
<noscript><meta http-equiv="refresh" content="0; url=/"></noscript>
</head>
<body style="font-family:sans-serif;padding:40px 20px">
<p>페이지 주소가 바뀌었습니다. <a href="/">나만의장례 홈으로 이동</a> · 24시간 장례 접수 1661-4214</p>
</body>
</html>
""")

print('built', VER, '->', os.path.abspath(OUT))
