#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""data.js から odai/index.html を生成する。

正本は data.js。この一覧ページは生成物なので直接編集しない。
お題を足したら data.js を直して build.py と このスクリプトの両方を実行する。
"""
import os, re, json, html
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
# kit の読み込みに版を付ける（ブラウザに古い kit.js が残るのを防ぐ。2026-10-22）
try:
    KIT_Q = '?v=' + open(os.path.join(ROOT, 'kit', 'VERSION')).read().strip()
except OSError:
    KIT_Q = ''
SITE = 'https://haa.kkpwebninja.com'
GA, PUB = 'G-2LM85GJN0L', 'ca-pub-1298304917726270'
# 公開日と更新日。更新日は中身（お題・本文）を変えた日に手で進める。再生成しただけでは進めない
PUBLISHED, UPDATED = '2026-09-05', '2026-12-23'

src = open(os.path.join(ROOT, 'data.js'), encoding='utf-8').read()

# data.js を JSON に寄せて読む（構造が単純なので正規表現で十分）
cats = re.findall(r"(\w+): \{\s*label: '([^']+)',\s*desc: '([^']+)',\s*list: \[(.*?)\n    \]\s*\}", src, re.S)
data, order = {}, []
for cid, label, desc, body in cats:
    items = []
    for m in re.finditer(r"\{ word: '([^']+)', acts: \[([^\]]+)\] \}", body):
        acts = [a.strip().strip("'") for a in re.findall(r"'[^']*'", m.group(2))]
        items.append((m.group(1), acts))
    if items:
        order.append((cid, label, desc))
        data[cid] = items

N_WORD = sum(len(v) for v in data.values())
# 年末年始のお題ページ（/odai/nenmatsu/）に載せるカテゴリ。場面の名前と説明はページ用に別に持つ
SEASON = [
 ('bounen', '会社の忘年会・新年会のお題', '会社の忘年会・新年会',
  '乾杯から締めの一本締めまで。上司も新人もいる席で言っても角が立たない一言です。'),
 ('xmas', 'クリスマス会のお題', 'クリスマス会',
  'クリスマス会やホームパーティーで。後半の「ゆき」「あけていい」「ねむれない」は、ひらがなで小さな子も言えます。'),
 ('nenmatsu', 'お正月・親戚の集まりのお題', 'お正月・親戚の集まり',
  '帰省して親戚がそろったときに。子どもからおじいちゃん・おばあちゃんまで、3世代で同じ一言を言い合えます。'),
]
for cid, *_ in SEASON:
    if cid not in data:
        raise SystemExit(f'[NG] 年末年始ページのカテゴリ {cid} が data.js にありません')
N_SEASON = sum(len(data[c]) for c, *_ in SEASON)
N_SEASON_ACT = sum(len(a) for c, *_ in SEASON for _, a in data[c])
N_ACT  = sum(len(a) for v in data.values() for _, a in v)

def esc(t): return html.escape(t, quote=True)

toc = ''.join(f'<a href="#{cid}">{esc(label)}<span>{len(data[cid])}</span></a>' for cid, label, _ in order)

blocks = []
for cid, label, desc in order:
    rows = ''.join(
        f'<div class="w"><h3>「{esc(w)}」<a class="pw" href="{SITE}/?cat={cid}&word={quote(w)}">このお題で遊ぶ</a></h3><ol>' +
        ''.join(f'<li>{esc(a)}</li>' for a in acts) + '</ol></div>'
        for w, acts in data[cid])
    blocks.append(
        f'<section class="cat" id="{cid}"><h2>{esc(label)}<span class="n">{len(data[cid])}お題</span></h2>'
        f'<p class="cd">{esc(desc)}</p>{rows}'
        f'<p class="play"><a class="btn" href="{SITE}/?cat={cid}">「{esc(label)}」のお題で遊ぶ</a></p></section>')

# 2026-11-27 ユーザー承認（11/3「増やす」・確認待ち 旧#12）: お題一覧の広告を末尾1枠→4枠に。
# ito の /odai/ と同じ形で、カテゴリの切れ目に3枠（お題の途中は割らない）。標準の長方形・高さ予約・ラベルつき。
# 手前300pxに来た枠だけ class を付けて1回 push（push は「最初の未使用の枠」を埋めるため、それまでは adsbygoogle-later）。
# 遊ぶ画面（本体）と年末年始ページには足さない
MID_AD = ('<div class="ad-slot ad-mid"><div class="ad-label">広告</div>'
          f'<ins class="adsbygoogle-later" style="display:block" data-ad-client="{PUB}" data-ad-slot="2937937957" '
          'data-ad-format="rectangle" data-full-width-responsive="false"></ins></div>')
MID_AD_JS = '''<script>
(function(){
  var boxes = Array.prototype.slice.call(document.querySelectorAll('.ad-mid'));
  function load(box){
    var ins = box.querySelector('ins.adsbygoogle-later'); if (!ins) return;
    ins.className = 'adsbygoogle';
    var done = false, push = function(){ if (done) return; done = true; try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {} };
    requestAnimationFrame(push); setTimeout(push, 120);
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting) { io.unobserve(e.target); load(e.target); } }); }, { rootMargin: '300px 0px' });
    boxes.forEach(function(b){ io.observe(b); });
  } else boxes.forEach(load);
})();
</script>'''
_n = len(blocks)
# 2026-12-23 ユーザー承認: 1枠目は「あいさつ」（2つ目のカテゴリ）のあと。前は「学校」のあと＝スマホで約22画面下だった
for _i in sorted({2, round(_n / 2), round(_n * 3 / 4)}, reverse=True):
    blocks.insert(_i, MID_AD)
blocks.append(MID_AD_JS)
# 2026-12-23 楽天の商品をカテゴリの切れ目に（scripts_goods.py）。どれも AdSense とは1カテゴリ以上あける
import scripts_goods as G
def after(cid, add):
    k = next(i for i, b in enumerate(blocks) if b.startswith(f'<section class="cat" id="{cid}">'))
    if 'ad-mid' in blocks[k+1]: raise SystemExit(f'[NG] {cid} のあとは広告の枠です')
    blocks.insert(k+1, add)
for _cid, _place in G.AFTER.items(): after(_cid, '\n' + G.row(_place) + '\n')

FAQ = [
 ('お題は自由に使えますか？',
  'この一覧のお題はすべて当サイトのオリジナルです。紙に書き写して遊んでいただいてかまいません。ただし、そのまま転載して配布することはご遠慮ください。'),
 ('市販のカードゲーム『はぁって言うゲーム』のお題と同じですか？',
  '違います。当サイトは非公式で、市販品のお題は一切含んでいません。すべて独自に作成したものです。'),
 ('シチュエーションは何通りありますか？',
  f'{N_WORD}のお題に、それぞれ8通りのシチュエーションを用意しています（全{N_ACT}通り）。人数が8人未満のときは上から必要な数だけ使います。'),
 ('自分でお題を作るコツは？',
  '同じ一言でも「誰に・どんな場面で」言うかを変えると成立します。分かりやすい気持ち（怒り・喜び）と、紛らわしい気持ち（照れ隠し・ごまかし）を混ぜると当てにくくなり盛り上がります。'),
]
faq_ld = json.dumps({'@context':'https://schema.org','@type':'FAQPage','mainEntity':[
  {'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in FAQ]}, ensure_ascii=False)
# 学級レク・授業で使うとき（カテゴリが無くなったらビルドを止める）
for need in ('gakkou', 'kodomo'):
    if need not in data:
        raise SystemExit(f'[NG] 学級レク節からリンクしているカテゴリ {need} が data.js にありません')
page_ld = json.dumps({'@context':'https://schema.org','@type':'Article',
  'headline': f'声と表情で演じるお題一覧【全{N_WORD}お題・{N_ACT}通り】',
  'datePublished': PUBLISHED, 'dateModified': UPDATED, 'inLanguage':'ja',
  'mainEntityOfPage': f'{SITE}/odai/',
  'image': f'{SITE}/ogp.jpg?d=20261023b',
  'author':{'@type':'Organization','name':'web忍者の砦','url':'https://kkpwebninja.com/'},
  'publisher':{'@type':'Organization','name':'web忍者の砦','url':'https://kkpwebninja.com/'}}, ensure_ascii=False)
faq_html = ''.join(f'<dt>{esc(q)}</dt><dd>{esc(a)}</dd>' for q,a in FAQ)

TITLE = f'はぁって言うゲーム風のオリジナルお題一覧【全{N_WORD}お題・{N_ACT}通り】（非公式）'
DESC  = (f'はぁって言うゲームのように、同じ一言を演じ分けて当て合う遊びのお題一覧。「はぁ」「えっ」など{N_WORD}のお題に8通りずつ、'
         f'全{N_ACT}通り。すべてオリジナル（非公式・市販品のお題は含みません）。忘年会・新年会、クリスマス会、お正月の帰省で使えるお題、学級レクや授業での進め方も。')

# d4.css の版はアプリ本体（index.html）に合わせる（2026-11-25。本体と一覧の手直しが再生成で消えていたので生成元に入れた）
_m = re.search(r'href="/d4\.css(\?v=[^"]*)?"', open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read())
D4_Q = (_m.group(1) or '') if _m else ''

def page_head(title, desc, path, lds):
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:site_name" content="声と表情で当てるゲーム">
<meta property="og:image" content="{SITE}/ogp.jpg?d=20261023b">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.json">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="声と表情で当てる">
{lds}
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  // 本番ドメインだけで計測する（*.pages.dev に来るボットの0秒訪問で数字が崩れていたため）
  if (/(^|\\.)kkpwebninja\\.com$/.test(location.hostname)) {{
    var gs = document.createElement('script'); gs.async = true;
    gs.src = 'https://www.googletagmanager.com/gtag/js?id={GA}';
    document.head.appendChild(gs);
    gtag('js', new Date());
    gtag('config', '{GA}');
  }}
</script>
<script async data-overlays="bottom" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB}" crossorigin="anonymous"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;700;800&display=swap" rel="stylesheet">
<!-- 共通部品 D4（kkp-kit を kit/ にコピーしたもの。中は手で直さず kkp-kit 側で直して sync.sh） -->
<!-- k-fonts:start --><!-- k-fonts:end -->
<link rel="stylesheet" href="/kit/kit.css{KIT_Q}">
<script src="/kit/kit.js{KIT_Q}" defer></script>
<style>
/* 読み物ページ：地は白、本文16px・#333・行間1.8。クリームは見出し帯とボタンまわりだけ */
:root{{--orange:#ff8a3d;--orange-d:#a8501a;--cream:#fff8f0;
  --ink:#333;--muted:#6b5a48;--line:#e6dccb}}
*{{box-sizing:border-box}}
body{{margin:0;background:#fff;color:var(--ink);
  font-family:"Hiragino Maru Gothic ProN","ヒラギノ丸ゴ ProN",system-ui,sans-serif;
  font-size:16px;line-height:1.8;-webkit-text-size-adjust:100%}}
.wrap{{max-width:760px;margin:0 auto;padding:18px 16px 60px}}
h1{{font-size:1.4rem;line-height:1.5;margin:.2rem 0 .4rem}}
h1 .c{{display:block;font-size:1rem;color:var(--muted);font-weight:700}}
.upd{{font-size:.875rem;color:var(--muted);margin:0 0 .8rem}}
.lead{{margin:0 0 1rem}}
.cta{{display:block;text-align:center;background:var(--orange);color:#fff;font-weight:800;font-size:.95rem;
  padding:.75rem .5rem;border-radius:8px;text-decoration:none;margin:0 0 1.2rem}}
.toc{{margin:0 0 1.6rem;padding:.5rem 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}}
.toc a{{display:inline-block;padding:.35rem 0;margin-right:1.1rem;white-space:nowrap}}
.toc a span{{color:var(--muted);font-size:.875rem;margin-left:.2rem}}
h2{{font-size:20px;line-height:1.5;margin:0 0 .5rem;padding-left:.6rem;border-left:4px solid var(--orange)}}
.cat,.sec{{margin:0 0 2.4rem}}
.cat h2 .n{{font-size:.875rem;color:var(--muted);font-weight:400;margin-left:.6rem}}
.cd{{margin:0 0 .8rem}}
.sec ol{{margin:0 0 .8rem;padding-left:1.4rem}}
.sec li{{margin:0 0 .3rem}}
/* 2026-11-25 公式の版を探している人への案内 */
.kousiki{{padding:.2rem 0 .6rem;border-top:2px solid var(--orange);border-bottom:1px solid var(--line)}}
.kousiki ul{{margin:0 0 .8rem;padding-left:1.4rem}}
.kousiki .near li{{margin:0 0 .5rem;line-height:1.9}}
.w{{margin:0 0 1.2rem}}
.w h3{{margin:0 0 .3rem;font-size:1.1rem;line-height:1.5;background:var(--cream);padding:.25rem .6rem}}
.w h3 .pw{{float:right;font-size:.875rem;font-weight:700;color:#b3541a;text-decoration:none;padding:.15rem .55rem;border:1px solid var(--orange);border-radius:6px;background:#fff;margin:.1rem 0 0 .6rem}}
.w ol{{margin:0;padding-left:2rem;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:repeat(4,auto);grid-auto-flow:column;column-gap:1.9rem;word-break:auto-phrase;overflow-wrap:anywhere}}
.play{{margin:.4rem 0 0}}
.play .btn{{display:inline-block;font-size:.95rem;color:#b3541a;text-decoration:none;font-weight:700;
  background:var(--cream);border:1px solid var(--orange);border-radius:6px;padding:.3rem .9rem}}
details.block{{border-top:1px solid var(--line);padding:.2rem 0;margin:0}}
details.block:last-of-type{{border-bottom:1px solid var(--line)}}
details.block summary{{cursor:pointer;padding:.6rem 0}}
details.block h2{{display:inline;border:0;padding:0;margin:0}}
details.block p{{margin:0 0 .8rem}}
dt{{font-weight:700;margin-top:1rem}}
dd{{margin:.2rem 0 0}}
dl{{margin:0 0 1rem}}
a{{color:#1565c0}}
.ad-slot{{margin:1.6rem 0 0;padding:12px 0;text-align:center;
  border-top:1px dashed var(--line);border-bottom:1px dashed var(--line)}}
.ad-label{{font-size:10.5px;letter-spacing:.14em;color:var(--muted);margin-bottom:6px}}
.ad-slot ins.adsbygoogle{{display:block;width:300px;height:250px;margin:0 auto}}
.ad-mid{{min-height:288px;box-sizing:content-box}}
.ad-mid ins{{display:block;width:300px;height:250px;margin:0 auto}}
@media(min-width:760px){{h2{{font-size:22px}}.ad-slot ins.adsbygoogle{{width:336px;height:280px}}.ad-mid{{min-height:318px}}.ad-mid ins{{width:336px;height:280px}}}}
/* 2026-10-03 UI/UX指針: 行間を1.7に、「遊ぶ」ボタンは44px以上 */
body{{line-height:1.7}}
.cta{{min-height:48px}}
.play .btn{{min-height:44px;line-height:1.4;padding:.6rem 1rem}}
details.block summary{{min-height:48px}}
</style>
<link rel="stylesheet" href="/d4.css{D4_Q}">
</head>
<body class="k-page d4-read d4-odai">
<div class="wrap">

'''

TAIL = f'''<div class="ad-slot">
  <div class="ad-label">広告</div>
  <ins class="adsbygoogle" style="display:block"
       data-ad-client="{PUB}" data-ad-slot="2937937957"
       data-ad-format="rectangle" data-full-width-responsive="false"></ins>
</div>

<!-- 2026-11-28 お題を選び終わった所に商品1つ（本体ページと同じ商品・楽天で販売中を確認 2026-11-28） -->
<aside class="k-aff" data-zone="affiliate_haa_odai" style="max-width:680px;margin:1.5rem auto 0">
  <p class="k-aff-h"><span class="k-aff-pr">PR</span>カードで遊ぶなら市販の「はぁって言うゲーム」</p>
  <div class="k-aff-item">
    <a class="k-aff-img" href="https://hb.afl.rakuten.co.jp/hgc/11008fdf.72a391c0.11008fe0.307a7b09/_RTLink144151?pc=https%3A%2F%2Fitem.rakuten.co.jp%2Fjism%2F4562283112307-55-67721-n%2F&amp;m=https%3A%2F%2Fitem.rakuten.co.jp%2Fjism%2F4562283112307-55-67721-n%2F" target="_blank" rel="nofollow sponsored noopener" data-store="rakuten" data-item="haa1"><img src="https://thumbnail.image.rakuten.co.jp/@0_mall/jism/cabinet/0809/4562283112307.jpg?_ex=200x200" width="88" height="88" loading="lazy" alt="幻冬舎「はぁって言うゲーム」の箱"></a>
    <div class="k-aff-txt"><b>はぁって言うゲーム</b><span class="k-aff-desc">第1弾・2018年</span>
      <div class="k-aff-btns"><a class="k-aff-rakuten" href="https://hb.afl.rakuten.co.jp/hgc/11008fdf.72a391c0.11008fe0.307a7b09/_RTLink144151?pc=https%3A%2F%2Fitem.rakuten.co.jp%2Fjism%2F4562283112307-55-67721-n%2F&amp;m=https%3A%2F%2Fitem.rakuten.co.jp%2Fjism%2F4562283112307-55-67721-n%2F" target="_blank" rel="nofollow sponsored noopener" data-store="rakuten" data-item="haa1">楽天で見る</a><a class="k-aff-amazon" href="https://www.amazon.co.jp/s?k=%E3%81%AF%E3%81%81%E3%81%A3%E3%81%A6%E8%A8%80%E3%81%86%E3%82%B2%E3%83%BC%E3%83%A0&amp;tag=kkp15-22" target="_blank" rel="nofollow sponsored noopener" data-store="amazon" data-item="haa1">Amazonで見る</a></div></div>
      </div>
</aside>

<!-- WEBNINJA_RELATED_APPS -->
<div class="kkp-rel" style="max-width:680px;margin:2rem auto 0;padding:1rem 1.2rem;background:#fffcf7;border:1px solid #f0e6d2;border-radius:12px;font-family:inherit;">
  <div style="font-weight:800;color:#6e5530;font-size:0.9rem;margin-bottom:0.3rem;">あわせて使えるアプリ</div>
  <a href="https://wordwolf.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">ワードウルフ — 少数派をさがす定番パーティーゲーム</a>
  <a href="https://ito.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">ito お題と数字の配布 — スマホ1台で遊べる協力ゲーム</a>
  <a href="https://pinch.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">みんなのピンチ脱出 — 道具3つで切り抜ける話をする（2〜8人）</a>
  <a href="https://gesture.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">ジェスチャーおでこ当て — 言葉を使わずお題を伝える</a>
  <a href="https://kkpwebninja.com/blog/party/nenmatsu-game" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">忘年会・お正月に使えるゲームを人数で選ぶ — 年末の集まり向け早見表</a>
  <a href="https://kyoutsu.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">共通点探しゲーム — 初対面のアイスブレイクに</a>
  <a href="https://monosashi.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">みんなのものさし — みんなの答えの平均を当てる</a>
  <a href="https://smarpassstory.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">スマホパスストーリー — 回して作る爆笑文章ゲーム</a>
  <a href="https://bingomachine.kkpwebninja.com/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">ビンゴマシン — 忘年会・クリスマス会の景品に</a>
  <a href="https://kuji.kkpwebninja.com/present/" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">プレゼント交換くじ — 自分のが当たらない</a>
  <a href="https://kkpwebninja.com/blog/party/bingo-keihin" style="display:block;padding:0.4rem 0;color:#1565c0;text-decoration:none;font-size:0.92rem;line-height:1.6;border-top:1px solid #f3ecd9;">ビンゴの景品の予算は？ — 人数別の個数の目安（web忍者の砦）</a>
</div>

<!-- WEBNINJA_UNIFIED_FOOTER -->
<footer style="text-align:center;padding:2rem 1rem 2.5rem;font-size:.875rem;color:#5f6b7a;line-height:2;border-top:1px solid #f0e6d2;margin-top:2.5rem;background:#fffcf7;">
  <div style="font-weight:800;color:#6e5530;font-size:.875rem;margin-bottom:0.4rem;">web忍者の砦</div>
  <div class="kkp-anshin">会員登録なし・メールやパスワードの入力欄なし｜<a href="https://privacypolicy.kkpwebninja.com/#nyuryoku" target="_blank" rel="noopener" style="color:inherit;text-decoration:underline;display:inline-block;padding:10px 2px;">入力した内容の扱い</a></div>
  <div>
    <a href="https://kkpwebninja.com/" target="_blank" rel="noopener" style="color:#6e5530;text-decoration:none;margin:0 0.5rem;">本丸トップ</a>·
    <a href="https://privacypolicy.kkpwebninja.com/" target="_blank" rel="noopener" style="color:#6e5530;text-decoration:none;margin:0 0.5rem;">プライバシーポリシー</a>·
    <a href="https://kkpwebninja.com/otoiawase" target="_blank" rel="noopener" style="color:#6e5530;text-decoration:none;margin:0 0.5rem;">お問い合わせ</a>
  </div>
  <div style="margin-top:0.5rem;color:#7a6440;">© 2025-2026 web忍者の砦</div>
</footer>
</div>
<script>
(function(){{ try {{ (adsbygoogle = window.adsbygoogle || []).push({{}}); }} catch(e) {{}} }})();
</script>
<script>document.addEventListener('click',function(e){{var p=e.target.closest&&e.target.closest('a.pw,a.cta');if(p){{try{{if(typeof gtag==='function')gtag('event','haa_odai_play',{{kind:p.classList.contains('cta')?'cta':'word',transport_type:'beacon'}});}}catch(_){{}}}}}});document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[data-ga]');if(!a)return;try{{if(typeof gtag==='function')gtag('event','haa_odai_link',{{to:a.dataset.ga}});}}catch(_){{}}}});</script>
<script src="/af-track.js" defer></script>
</body>
</html>
'''

# 2026-11-25 「夜の／青春の／2 … お題一覧」で探して来る人への案内（GSC 5〜9位）。
# 公式のお題の中身は載せない。版の名前と公式ページへの案内、近い雰囲気のオリジナルお題へのリンクだけ。アフィリリンクは付けない。
# 版の一覧は幻冬舎の特設ページの掲載どおり（確認日はメモリ project_haa_2026_09.md に記録）。新作が出たらここに足す
OFFICIAL_URL = 'https://www.gentosha.co.jp/s/haa-game/'
OFFICIAL_SERIES = ['はぁって言うゲーム', 'はぁって言うゲーム2', 'はぁって言うゲーム3', 'はぁって言うゲーム4',
                   '青春のはぁって言うゲーム', 'こどものはぁって言うゲーム', '信長のはぁって言うゲーム']
def _near(*cids):
    return '・'.join(f'<a href="#{c}" data-ga="near_{c}">{esc(dict((k, l) for k, l, _ in order)[c])}（{len(data[c])}お題）</a>' for c in cids)
OFFICIAL_BLOCK = f'''<section class="sec kousiki" id="koushiki">
<h2>公式の「夜の」「青春の」「2」などのお題を探している人へ</h2>
<p>『はぁって言うゲーム』は幻冬舎のカードゲームです。公式のシリーズは次の{len(OFFICIAL_SERIES)}作です。</p>
<ul class="series">{''.join(f'<li>{esc(t)}</li>' for t in OFFICIAL_SERIES)}</ul>
<p>「夜のはぁって言うゲーム」という名前の版は、2026年11月25日の時点で幻冬舎の公式ページの一覧には見当たりませんでした。</p>
<p><b>このページは非公式で、公式カードのお題の中身は載せていません。</b>ここにあるお題はすべて当サイトのオリジナルです。公式のお題で遊びたい人は、<a href="{OFFICIAL_URL}" target="_blank" rel="noopener" data-ga="official">幻冬舎の公式ページ</a>でカードを確かめてください。</p>
<p>近い雰囲気のオリジナルお題なら、ここから選べます。</p>
<ul class="near">
<li>大人の集まり・夜の飲みの席に：{_near('koi', 'nomikai', 'tere')}</li>
<li>学生どうし・青春っぽく：{_near('gakkou', 'koi')}</li>
<li>はじめての人と：{_near('teiban', 'aisatsu')}</li>
<li>子どもと：{_near('kodomo')}</li>
</ul>
</section>'''

CLASS_BLOCK = f'''<section class="sec" id="class">
<h2>学級レク・授業で使うとき</h2>
<ol>
<li>3〜8人の班に分かれ、班ごとにスマホかタブレットを1台用意して<a href="{SITE}/">ツール</a>を開きます。配役の配布から投票・得点まで端末がやるので、カードやチップの準備は要りません。</li>
<li>カテゴリは<a href="#gakkou">「学校」（{len(data['gakkou'])}お題）</a>か<a href="#kodomo">「こども」（{len(data['kodomo'])}お題）</a>から選びます。</li>
<li>演じるのは声と表情だけで、身振りは使いません。全員が演じ終わったら端末を回して投票します。</li>
<li>端末が教室に1台だけのときは、この一覧をスクリーンに映し、演じる人にだけ番号を伝えて、見ている全員が何番かを当てる形でも進められます。</li>
</ol>
<p>お題は紙やカードに書き写して使ってかまいません。</p>
</section>'''
# 2026-12-23 開いて最初の画面にお題を出すため、説明の2節はお題の間へ移した（前は最初のお題まで2,447px・3画面あった）
_t = next(i for i, b in enumerate(blocks) if b.startswith('<section class="cat" id="aisatsu">')); blocks.insert(_t, OFFICIAL_BLOCK)
_t = next(i for i, b in enumerate(blocks) if b.startswith('<section class="cat" id="gakkou">')); blocks.insert(_t, CLASS_BLOCK)

MAIN_ODAI = f'''<h1>はぁって言うゲーム風のオリジナルお題一覧<span class="c">【全{N_WORD}お題・{N_ACT}通り】声と表情で演じる・非公式</span></h1>
<p class="upd">更新日 <time datetime="{UPDATED}">{UPDATED}</time></p>
<p class="lead">『はぁって言うゲーム』のように、同じ一言を8通りの気持ちで演じ分けて当て合うお題です。すべて当サイトのオリジナルで、市販のカードのお題は含みません。</p>

<a class="cta" href="{SITE}/">このお題でいますぐ遊ぶ（無料・登録不要）</a>

<nav class="toc" aria-label="カテゴリ目次">{toc}</nav>
<p class="season">忘年会・クリスマス・お正月に使うなら：<a href="/odai/nenmatsu/">年末年始のお題（場面別・{N_SEASON}お題）</a>
<br>ほかに：<a href="#koushiki" data-ga="top_koushiki">公式の「夜の」「青春の」「2」を探している人へ</a>・<a href="#class" data-ga="top_class">学級レクで使う</a></p>

{''.join(blocks)}

<details class="block">
  <summary><h2>お題選びのコツ</h2></summary>
  <div>
    <p><b>はじめての人がいる</b>なら「定番」から。日常でよく聞く言い方ばかりなので、演じ方に迷いません。</p>
    <p><b>職場の懇親会</b>では「仕事」が安全です。誰も傷つけずに、共通の場面で笑えます。</p>
    <p><b>子どもと</b>遊ぶなら「学校」「あいさつ」。短い言葉なので低学年でも演じられます。</p>
    <p><b>慣れてきたら</b>「表情だけ」。声を使わないので難易度が上がり、当てにくくなります。</p>
  </div>
</details>

<details class="block">
  <summary><h2>よくある質問</h2></summary>
  <div><dl>{faq_html}</dl></div>
</details>

'''

out = page_head(TITLE, DESC, '/odai/', G.CSS_LINK +  '<script type="application/ld+json">' + page_ld + '</script>\n<script type="application/ld+json">' + faq_ld + '</script>') + MAIN_ODAI + TAIL
# D4: 筆（h1・h2）と太字（遊ぶボタン）で描く字だけを Google Fonts の text= で読む。見出しやボタンの文言を変えても作り直せば追従する
def d4_fonts(html):
    import urllib.parse
    t = ''.join(re.findall(r'<h[12][^>]*>(.*?)</h[12]>', html, flags=re.S))
    t += ''.join(re.findall(r'<a class="(?:cta|btn|pw)"[^>]*>(.*?)</a>', html)) + 'あわせて使えるアプリ'
    t = re.sub(r'<[^>]+>', '', t)
    chars = ''.join(sorted(set(t + '0123456789') - set(' \n\t\r')))
    url = 'https://fonts.googleapis.com/css2?family=Yuji+Syuku&family=RocknRoll+One&display=swap&text=' + urllib.parse.quote(chars, safe='')
    return html.replace('<!-- k-fonts:start --><!-- k-fonts:end -->', '<!-- k-fonts:start -->\n<link href="' + url + '" rel="stylesheet">\n<!-- k-fonts:end -->')
out = d4_fonts(out)
# あわせて使えるアプリ欄の D4（2026-10-20 第6弾と同じ。@media screen だけ・中身とリンクは変えない）
REL_D4 = '<!-- kkp-rel-d4:start -->\n<style id="kkp-rel-d4">\n/* あわせて使えるアプリ（統一仕様の欄）を D4 に: 和紙の面・筆の見出し・墨の字＋オレンジの下線＋道しるべ。入れ物なので影なし（kit: 影は押せるものだけ）。中身とリンクは触らない（インライン style に勝つため !important） */\n@media screen{\n.kkp-rel{box-sizing:border-box;background:var(--k-kinari) url(/kit/img/d4-washi.webp) 0 0/320px auto!important;border:var(--k-bw-s) solid var(--k-sumi)!important;border-radius:var(--k-r)!important;box-shadow:none!important;padding:12px 16px 6px!important;color:var(--k-sumi);text-align:left}\n.kkp-rel>div:first-child,.kkp-rel>b:first-child{display:block;margin:0 0 4px!important;padding:0!important;border:0!important;font-family:var(--k-head)!important;font-weight:800!important;font-size:19px!important;line-height:1.3!important;letter-spacing:.02em;color:var(--k-sumi)!important;font-feature-settings:"palt" 1}\n.kkp-rel>a{display:flex!important;align-items:center;gap:12px;box-sizing:border-box;min-height:48px;margin:0!important;padding:10px 0!important;border:0!important;border-top:1px dashed var(--k-line-soft)!important;background:none!important;color:var(--k-sumi)!important;font-size:15px!important;font-weight:700!important;line-height:1.55!important;letter-spacing:.02em;text-decoration:underline!important;text-decoration-color:var(--k-orange)!important;text-decoration-thickness:2px!important;text-underline-offset:4px;-webkit-tap-highlight-color:transparent}\n.kkp-rel>a::after{content:"";flex:none;width:26px;height:17px;margin-left:auto;background:var(--k-sign) center/100% 100% no-repeat;transition:transform .2s}\n.kkp-rel>a:hover{color:var(--k-shu)!important}\n.kkp-rel>a:hover::after,.kkp-rel>a:active::after,.kkp-rel>a:focus-visible::after{transform:translateX(4px)}\n}\n@media screen and (max-width:712px){.kkp-rel{max-width:calc(100vw - 24px)!important;margin-left:auto!important;margin-right:auto!important}}\n</style>\n<!-- kkp-rel-d4:end -->\n'
if '<!-- kkp-rel-d4:start -->' not in out: out = out.replace('</head>', REL_D4 + '</head>', 1)
os.makedirs(os.path.join(ROOT,'odai'), exist_ok=True)
open(os.path.join(ROOT,'odai','index.html'),'w',encoding='utf-8').write(out)
print(f'[ok] odai/index.html  {N_WORD}お題 / {N_ACT}通り / {len(order)}カテゴリ  {len(out)} bytes')


# ---- 年末年始のお題ページ /odai/nenmatsu/（2026-10-27）---------------------------------
# 「はぁって言うゲーム お題 忘年会／クリスマス／お正月」の上位は公式カードのお題紹介と「ゲーム〜選」の記事で、
# 季節のお題を場面別に並べたページは無かった（Googleの AI 概要は「会社・友人・家族のどれか」を聞き返していた）。
# 半歩: 場面（会社・クリスマス会・親戚）で分け、どれも職場や親戚の前で気まずくならない一言だけにし、1タップでそのお題から遊べる。
# お題は data.js の bounen / xmas / nenmatsu をそのまま使う（ここに直書きしない）。
S_PUBLISHED, S_UPDATED = '2026-10-27', '2026-10-27'
S_PATH = '/odai/nenmatsu/'
S_TITLE = f'はぁって言うゲーム お題【忘年会・クリスマス・お正月】場面別{N_SEASON}お題｜職場や親戚の前でも気まずくない（非公式）'
S_DESC = (f'はぁって言うゲームのように遊べる年末年始のお題を、会社の忘年会・新年会、クリスマス会、お正月の親戚の集まりに分けて{N_SEASON}お題・{N_SEASON_ACT}通り。'
          'いじり・下ネタ・政治や宗教の話は入れていません。すべてオリジナル（非公式）で、スマホ1台でそのまま配役・投票・得点まで遊べます。')
S_FAQ = [
 ('会社の忘年会で使っても気まずくなりませんか？',
  '「会社の忘年会・新年会のお題」は、乾杯・あいさつ・ビンゴ・二次会など、その場で誰もが口にする一言だけにしています。誰かをいじる形のもの、下ネタ、政治や宗教、特定の会社や芸能人の名前は入れていません。'),
 ('子どもやおじいちゃん・おばあちゃんも一緒に遊べますか？',
  '遊べます。「お正月・親戚の集まりのお題」は3世代で言える一言にしています。クリスマス会のお題の後半（ゆき・あけていい・ねむれない）は、ひらがなで小さな子も言えます。'),
 ('9人以上でも遊べますか？',
  '1回に演じられるのは8人までです。9人以上のときは2人1組で1つの役を受け持ち、相談して1人が演じる形にすると全員が参加できます（人数は組の数で設定・16人まで）。'),
 ('市販の『はぁって言うゲーム』のお題ですか？',
  '違います。このページのお題はすべて当サイトのオリジナルで、市販のカードのお題は含みません（非公式のページです）。'),
]
s_faq_ld = json.dumps({'@context':'https://schema.org','@type':'FAQPage','mainEntity':[
  {'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in S_FAQ]}, ensure_ascii=False)
s_page_ld = json.dumps({'@context':'https://schema.org','@type':'Article',
  'headline': f'はぁって言うゲームのお題【忘年会・クリスマス・お正月】場面別{N_SEASON}お題・{N_SEASON_ACT}通り',
  'datePublished': S_PUBLISHED, 'dateModified': S_UPDATED, 'inLanguage':'ja',
  'mainEntityOfPage': f'{SITE}{S_PATH}',
  'image': f'{SITE}/ogp.jpg?d=20261023b',
  'author':{'@type':'Organization','name':'web忍者の砦','url':'https://kkpwebninja.com/'},
  'publisher':{'@type':'Organization','name':'web忍者の砦','url':'https://kkpwebninja.com/'}}, ensure_ascii=False)
s_toc = ''.join(f'<a href="#{cid}">{esc(short)}<span>{len(data[cid])}</span></a>' for cid, _, short, _ in SEASON)
s_blocks = []
for cid, h2, short, intro in SEASON:
    rows = ''.join(
        f'<div class="w"><h3>「{esc(w)}」<a class="pw" href="{SITE}/?cat={cid}&word={quote(w)}">このお題で遊ぶ</a></h3><ol>' +
        ''.join(f'<li>{esc(a)}</li>' for a in acts) + '</ol></div>'
        for w, acts in data[cid])
    s_blocks.append(
        f'<section class="cat" id="{cid}"><h2>{esc(h2)}<span class="n">{len(data[cid])}お題</span></h2>'
        f'<p class="cd">{esc(intro)}</p>{rows}'
        f'<p class="play"><a class="btn" href="{SITE}/?cat={cid}">{esc(short)}のお題で遊ぶ</a></p></section>')
s_faq_html = ''.join(f'<dt>{esc(q)}</dt><dd>{esc(a)}</dd>' for q,a in S_FAQ)
MAIN_SEASON = f'''<h1>はぁって言うゲームのお題【忘年会・クリスマス・お正月】<span class="c">場面別{N_SEASON}お題・{N_SEASON_ACT}通り　声と表情で演じる・非公式</span></h1>
<p class="upd">更新日 <time datetime="{S_UPDATED}">{S_UPDATED}</time></p>
<p class="lead">年末年始の集まりで使える、『はぁって言うゲーム』のように同じ一言を演じ分けるお題です。
会社の忘年会・新年会、クリスマス会、お正月の親戚の集まりに分けました。
どれも職場や親戚の前で言って気まずくならない一言だけで、すべて当サイトのオリジナルです。</p>

<a class="cta" href="{SITE}/?cat=bounen">いますぐ遊ぶ（無料・登録不要）</a>

<nav class="toc" aria-label="場面の目次">{s_toc}</nav>

<section class="sec" id="erabu">
<h2>入れていないもの</h2>
<p>誰かをいじる形のもの、下ネタ、お酒を勧めるもの、政治や宗教、特定の会社や芸能人の名前。上司・新人・子ども・おじいちゃんおばあちゃんが同じ席にいても使えるようにしています。</p>
</section>

{''.join(s_blocks)}

<section class="sec" id="ooninzu">
<h2>9人以上の忘年会で遊ぶとき</h2>
<ol>
<li>2人1組で1つの役を受け持ちます。人数は組の数で設定します（16人まで）。</li>
<li>役は2人で見て、相談して1人が演じます。当てる側も組で相談して投票します。</li>
<li>設定の「1回に演じる人」を減らすと、演じる人を交代しながら短く回せます。</li>
</ol>
</section>

<details class="block">
  <summary><h2>よくある質問</h2></summary>
  <div><dl>{s_faq_html}</dl></div>
</details>

<p>ほかの場面のお題は<a href="/odai/">お題一覧（全{N_WORD}お題）</a>にあります。</p>

'''
s_lds = '<script type="application/ld+json">' + s_page_ld + '</script>\n<script type="application/ld+json">' + s_faq_ld + '</script>'
s_out = page_head(S_TITLE, S_DESC, S_PATH, s_lds) + MAIN_SEASON + TAIL
s_out = d4_fonts(s_out)
s_out = s_out.replace('</head>', REL_D4 + '</head>', 1)
os.makedirs(os.path.join(ROOT,'odai','nenmatsu'), exist_ok=True)
open(os.path.join(ROOT,'odai','nenmatsu','index.html'),'w',encoding='utf-8').write(s_out)
print(f'[ok] odai/nenmatsu/index.html  {N_SEASON}お題 / {N_SEASON_ACT}通り  {len(s_out)} bytes')
