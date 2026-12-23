# -*- coding: utf-8 -*-
"""/odai/ に置く楽天の商品（2026-12-23 ユーザー「次に収益につながりそうなページを改善して」）。

- 人気商品はジェスチャー・ito（ninja-ito/scripts/goods.py）と同じもの。本家シリーズ7作は本体ページと同じ商品。
- 値段は CHECKED の日に商品ページで見た目安。Switch 2 のソフトセット（sw2set）は引きかえ期限が 2027-03-31。それまでに差し替える。
- 置くのはカテゴリの切れ目だけ。AdSense の枠と隣り合わせにしない。公式シリーズの説明（OFFICIAL_BLOCK）の中には入れない。
- クリックは af-track.js の af_click（data-zone＝affiliate_haa_odai_<場所>）で数える。使う側: scripts_build_odai.py
"""
from html import escape
from urllib.parse import quote

CHECKED = '2026年12月23日'
CSS_LINK = '<link rel="stylesheet" href="/odai-goods.css?v=20261223">'
AFF = 'https://hb.afl.rakuten.co.jp/hgc/11008fdf.72a391c0.11008fe0.307a7b09/'

# id: (名前, 値段の目安, 商品ページにある事, ひとこと, 楽天の商品パス, 画像)
ITEMS = {
    'sw2set': ('Nintendo Switch 2 ソフトが選べるセット', '約64,000円', '2026年11月発売・おひとり1点まで', '本体に、マリオカート ワールド・Switch Sports Resort・トモダチコレクション わくわく生活のどれか1本がつきます。ソフトの引きかえは2027年3月31日まで。', 'jism/4902370555257-54-73608-n', 'jism/cabinet/4902370555257.jpg'),
    'sw2': ('Nintendo Switch 2 本体', '約60,000円', '日本語・国内専用', '本体だけ。ソフトは好きなものを。', 'jism/4902370553024-54-73608-n', 'jism/cabinet/4902370553024.jpg'),
    'mk': ('マリオカート ワールド', '約8,700円', 'Switch 2用・全年齢', '家族や友だちとレース。', 'jism/4902370553260-54-73635-n', 'jism/cabinet/0495/4902370553260.jpg'),
    'poko': ('ぽこ あ ポケモン', '約7,900円', 'Switch 2用・全年齢', 'ポケモンと街をつくる。', 'jism/4521329460420-54-73638-n', 'jism/cabinet/0028/4521329460420.jpg'),
    'smash': ('大乱闘スマッシュブラザーズ SPECIAL', '約6,900円', 'Switch用・全年齢', '友だちが集まる日の定番。', 'jism/4902370540734-54-40560-n', 'jism/cabinet/0782/4902370540734.jpg'),
    'spla': ('スプラトゥーン レイダース', '約6,400円', 'Switch 2用・全年齢', '1人でも、最大4人でも。', 'jism/4902370554359-54-73632-n', 'jism/cabinet/0079/4902370554359.jpg'),
    'sports': ('Nintendo Switch Sports Resort', '約6,400円', 'Switch 2用・全年齢', '体を動かして家族で遊ぶ。', 'jism/4902370554892-54-73634-n', 'jism/cabinet/0096/4902370554892.jpg'),
    'za': ('Pokémon LEGENDS Z-A', '約6,200円', 'Switch用・全年齢', '1人でじっくり進める。', 'jism/4902370553550-54-40561-n', 'jism/cabinet/0203/4902370553550.jpg'),
    'mc': ('Minecraft（マインクラフト）', '約3,500円', 'Switch用・全年齢', 'ブロックで何でもつくれる。', 'jism/4549576094113-54-40560-n', 'jism/cabinet/0764/4549576094113.jpg'),
    'life': ('人生ゲーム（8代目）', '約4,000円', '家族で遊べる定番', 'お正月の集まりにも。', 'toysrus/751960501', 'toysrus/cabinet/11039882/751960501a.jpg'),
    'blokus': ('ブロックス', '約3,000円', '7才から・2〜4人', '陣地をひろげる頭脳戦。', 'netbaby/a71246xxx', 'netbaby/cabinet/840/746775363840.jpg'),
    'obake': ('おばけキャッチ', '約2,500円', '8歳から・2〜8人', '早くつかんだ人の勝ち。', 'g-store/obake', 'g-store/cabinet/08331880/obake.jpg'),
    'nanja': ('ナンジャモンジャ・ミドリ', '約1,500円', '4歳から・2〜6人', 'へんな名前をつけて覚える。', 'boardgame-sugorokuya/sg0100amz', 'boardgame-sugorokuya/cabinet/11916301/imgrc0094564983.jpg'),
    'uno': ('ウノ（UNO）', '約1,100円', '7才から・2〜10人', '初めての人もすぐ入れる定番。', 'netbaby/27084057492', 'netbaby/cabinet/492/27084057492.jpg'),
    'haa1': ('はぁって言うゲーム', '約1,200円', '第1弾・2018年', 'はじめて買うならこの1作目から。', 'jism/4562283112307-55-67721-n', 'jism/cabinet/0809/4562283112307.jpg'),
    'haa2': ('はぁって言うゲーム2', '約1,200円', '第2弾・2019年', '1作目を遊びつくした人に。', 'jism/4562283112451-55-67721-n', 'jism/cabinet/1140/4562283112451.jpg'),
    'haa3': ('はぁって言うゲーム3', '約1,200円', '第3弾・2020年', 'お題をもっと増やしたい人に。', 'jism/4562283113151-55-67721-n', 'jism/cabinet/1488/4562283113151.jpg'),
    'haa4': ('はぁって言うゲーム4', '約1,200円', '第4弾・2022年', 'お題をもっと増やしたい人に。', 'jism/4562283113724-55-67721-n', 'jism/cabinet/1772/4562283113724.jpg'),
    'haa_seishun': ('青春のはぁって言うゲーム', '約1,300円', '2023年', '学生どうしの集まりに。', 'jism/4562283114639-55-67721-n', 'jism/cabinet/0122/4562283114639.jpg'),
    'haa_kids': ('こどものはぁって言うゲーム', '約1,400円', 'こども向け・2025年', '子どもといっしょに遊ぶなら。', 'jism/4562283115360-55-67721-n', 'jism/cabinet/0060/4562283115360.jpg'),
    'haa_nobu': ('信長のはぁって言うゲーム', '約1,500円', '2026年', 'シリーズの最新作。', 'jism/4562283115551-55-67721-n', 'jism/cabinet/0089/4562283115551.jpg'),
}
GAME = ('sw2set', 'sw2', 'mk', 'poko', 'smash', 'spla', 'sports', 'za', 'mc')
PARTY = ('life', 'blokus', 'obake', 'nanja', 'uno')
SERIES = ('haa1', 'haa_kids', 'haa_seishun', 'haa_nobu', 'haa2', 'haa3', 'haa4')

# 場所: (見出し, 主役にする商品, 横に並べる商品)
ROWS = {
    'series': ('公式のカード『はぁって言うゲーム』シリーズ', None, SERIES),
    'game': ('みんなが集まる日に、人気のゲーム機とソフト', GAME[0], GAME[1:]),
    'party': ('家族や友だちで遊べる、人気のカードとボードゲーム', None, PARTY),
}
# どのカテゴリのあとに置くか（AdSense は aisatsu・kazoku・haishin のあとと末尾）
AFTER = {'teiban': 'series', 'shigoto': 'game', 'kodomo': 'party'}


def card(key, hero=False):
    name, price, info, why, path, img = ITEMS[key]
    u = quote(f'https://item.rakuten.co.jp/{path}/', safe='')
    return (f'<a class="goods-card{" goods-hero" if hero else ""}" href="{AFF}?pc={u}&amp;m={u}" target="_blank" rel="nofollow sponsored noopener" data-item="{key}">'
            f'<img src="https://thumbnail.image.rakuten.co.jp/@0_mall/{img}?_ex=300x300" width="200" height="200" loading="lazy" alt="">'
            f'<span class="goods-name">{escape(name)}</span><span class="goods-price">{escape(price)}</span>'
            f'<span class="goods-info">{escape(info)}</span><span class="goods-why">{escape(why)}</span><span class="goods-go">楽天で見る</span></a>')


def row(place):
    title, hero, rest = ROWS[place]
    return (f'<section class="goods-row" data-zone="affiliate_haa_odai_{place}" aria-labelledby="g-{place}">\n'
            f'<h2 id="g-{place}">{escape(title)}</h2>\n'
            f'<p class="goods-note"><b>PR</b>楽天の商品です。値段は{CHECKED}に見た目安。買う前に、商品ページで値段と届く日を確かめてください。</p>\n'
            + (card(hero, True) + '\n' if hero else '')
            + f'<div class="goods-scroll" tabindex="0" role="group" aria-label="{escape(title)}">\n' + '\n'.join(card(k) for k in rest) + '\n</div>\n</section>')
