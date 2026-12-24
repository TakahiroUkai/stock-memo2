#!/usr/bin/env python3
"""data/picks.json と data/quizzes.json から静的サイト(docs/)を生成する。
毎日の更新: data/picks.json の配列の先頭に1件追加して `python3 build.py` を実行する。
記事には任意で flow(儲けの仕組みの図解)と charts(数値表に対応するグラフ)を付けられる。
公開リポジトリなので、非公開の評価データ(チェック表・特定の専門家名など)は絶対にここへ入れない。"""
import json, html, os, re

SITE = "注目銘柄メモ"
TAGLINE = "今は目立たないが、これから重要になりそうな日本企業の個人調査メモ"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
AD_SLOT = '<aside class="ad" aria-label="広告"><!-- AdSense承認後、ここに広告コードを貼る --><span>広告枠</span></aside>'
DISC = ("本ページは個人の調査メモであり、特定の銘柄の売買を勧めるものではありません。"
        "掲載内容の正確性には注意していますが、誤りや時間の経過による変化があり得ます。"
        "投資の判断はご自身の責任で行ってください。株価などの数値は記載時点のものです。")
KASEGI_URL = "https://takahiroukai.github.io/kasegi-torisetsu/methods/index-investing.html"
KASEGI_CARD = ('<aside class="teaser2"><b>個別の銘柄を調べる前に</b><br>'
               f'積立で分散して持つ「インデックス投資」の考え方と、向き不向きは、<a href="{KASEGI_URL}" rel="noopener">稼ぎのトリセツのインデックス投資(積立)のページ</a>にまとめています。</aside>')
FIRST_TERMS = ("PER", "PBR", "配当利回り", "最低購入代金")
QUIZ_DISC = "クイズは投資用語を学ぶための教育目的のもので、特定の銘柄や売買を勧めるものではありません。"
CSS_LEARN = """
.bk{border-top:1px solid var(--ln);padding:12px 0}.bk:first-child{border-top:0}
.bk a{font-weight:700;color:var(--ac);overflow-wrap:anywhere}.bk .by{color:var(--mu);font-size:.84rem}.bk p{margin:4px 0 0;font-size:.92rem}
.aff{background:var(--acs);border-radius:12px;padding:10px 14px;font-size:.84rem;margin:14px 0}
"""
COLORS = ["#ef9a78", "#7db5a3", "#8fa9d6"]
NG = "\u7aaa\u7530"  # 専門家名(公開データに混ざっていたら生成を止めるための安全確認)

CSS = """
:root{--bg:#fff8ef;--s:#ffffff;--fg:#4a403a;--mu:#85776c;--ln:#f0e2d0;--ac:#b5532f;--acs:#fde9d6;--gr:#e4f2ec;--gr2:#3f7d6b;--r:16px}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.85 "Zen Maru Gothic","Hiragino Maru Gothic ProN","Hiragino Sans","Noto Sans JP",sans-serif;padding:0 16px 48px}
.wrap{max-width:760px;margin:0 auto}
header{padding:24px 0 8px}header a{color:inherit;text-decoration:none}
h1{font-size:1.6rem;line-height:1.35;margin:0;font-weight:700}
.tag{color:var(--mu);font-size:.88rem;margin:4px 0 0}
nav.links{font-size:.88rem;margin:12px 0;display:flex;flex-wrap:wrap;gap:8px}
nav.links a{color:var(--ac);background:var(--s);border:1px solid var(--ln);border-radius:99px;padding:3px 14px;text-decoration:none}
.list{background:var(--s);border:1px solid var(--ln);border-radius:var(--r);overflow:hidden}
.list a{display:grid;grid-template-columns:6rem 1fr;gap:2px 10px;padding:12px 16px;border-top:1px solid var(--ln);color:inherit;text-decoration:none}
.list a:first-child{border-top:0}.list a:hover{background:var(--acs)}
.list .d{color:var(--mu);font-size:.82rem}.list .t{color:var(--mu);font-size:.85rem;grid-column:2}
article,.card{background:var(--s);border:1px solid var(--ln);border-radius:var(--r);padding:20px 18px;margin-top:14px}
article h2{font-size:1.4rem;line-height:1.45;margin:0 0 4px}
article h3{font-size:1.12rem;margin:26px 0 8px;padding:6px 0 0 12px;border-left:5px solid #f3b79a}
article h4{font-size:1rem;margin:18px 0 4px;color:var(--gr2)}
.theme{color:var(--mu);margin:0 0 12px}
.concl{background:var(--acs);border-radius:12px;padding:12px 16px;margin:14px 0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(7rem,1fr));gap:8px;margin:14px 0}
.stats div{background:var(--gr);border-radius:12px;padding:8px 12px}
.stats dt{font-size:.72rem;color:var(--gr2);margin:0}.stats dd{margin:0;font-weight:700}
.scroll{overflow-x:auto;margin:8px 0;background:linear-gradient(to right,#fff 30%,rgba(255,255,255,0)) left center/40px 100% no-repeat local,linear-gradient(to left,#fff 30%,rgba(255,255,255,0)) right center/40px 100% no-repeat local,radial-gradient(farthest-side at 0 50%,rgba(0,0,0,.28),rgba(0,0,0,0)) left center/12px 100% no-repeat scroll,radial-gradient(farthest-side at 100% 50%,rgba(0,0,0,.28),rgba(0,0,0,0)) right center/12px 100% no-repeat scroll}
table{border-collapse:collapse;width:100%;font-size:.88rem}
th,td{border-bottom:1px solid var(--ln);padding:6px 8px;text-align:left;vertical-align:top}
th{color:var(--gr2);white-space:nowrap;background:#f7fbf9}
td.long{min-width:9em}
.note,.src,.disc{font-size:.82rem;color:var(--mu)}
.src a,footer a{color:var(--ac);overflow-wrap:anywhere}
.disc{border-top:1px solid var(--ln);padding-top:12px;margin-top:18px}
.ad{margin:20px 0;min-height:90px;border:2px dashed var(--ln);border-radius:12px;display:flex;align-items:center;justify-content:center;color:var(--mu);font-size:.75rem}
footer{margin-top:24px;font-size:.8rem;color:var(--mu)}
.flow{margin:14px 0;padding:14px;background:#fffdf9;border:1px solid var(--ln);border-radius:var(--r)}
.flow figcaption{font-weight:700;color:var(--gr2);margin-bottom:10px}
.steps{display:flex;flex-direction:column;align-items:stretch;gap:6px}
.box{background:var(--gr);border-radius:14px;padding:10px 14px;flex:1 1 0;min-width:0}
.box b{display:block;font-size:.95rem}.box span{display:block;font-size:.84rem;color:var(--fg);line-height:1.6}
.arrow{display:flex;align-items:center;justify-content:center;gap:8px;color:var(--ac);font-size:.78rem;line-height:1.4;text-align:center}
.arrow .ar::before{content:"\\2193";font-size:1.4rem}
.arrow em{font-style:normal;max-width:17em}
.fnote{font-size:.82rem;color:var(--mu);margin:10px 0 0}
@media(min-width:680px){.steps{flex-direction:row;align-items:center}.arrow{flex-direction:column;flex:0 0 6.5em}.arrow em{max-width:none}.box:nth-child(3){flex:1.5 1 0}.arrow .ar::before{content:"\\2192"}}
.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:12px;margin:12px 0}
.chart{background:#fffdf9;border:1px solid var(--ln);border-radius:var(--r);padding:10px 12px}
.chart h5{margin:0 0 4px;font-size:.88rem;color:var(--gr2)}
.chart svg{width:100%;height:auto;display:block}
.legend{font-size:.78rem;color:var(--mu);display:flex;gap:12px;flex-wrap:wrap;margin-bottom:2px}
.legend i{display:inline-block;width:.8em;height:.8em;border-radius:3px;margin-right:4px;vertical-align:-1px}
.hbar{display:flex;flex-direction:column;gap:6px;margin-top:6px}
.hbar .row{display:grid;grid-template-columns:10.5em 1fr 3.8em;gap:8px;align-items:center;font-size:.82rem}
.hbar .bar{background:var(--ln);border-radius:99px;height:14px;overflow:hidden}
.hbar .bar i{display:block;height:100%;background:#ef9a78;border-radius:99px}
.hbar .v{text-align:right;font-variant-numeric:tabular-nums}
.chart .cnote{font-size:.74rem;color:var(--mu);margin:4px 0 0}
.q{font-size:1.08rem;font-weight:700;margin:6px 0 14px}
.choices{display:flex;flex-direction:column;gap:10px}
.choice{all:unset;box-sizing:border-box;cursor:pointer;display:flex;gap:12px;align-items:center;background:#fffdf9;border:2px solid var(--ln);border-radius:14px;padding:12px 14px;line-height:1.5}
.choice:hover:not(:disabled){background:var(--acs);border-color:#f3b79a}
.choice:focus-visible{outline:3px solid var(--gr2);outline-offset:2px}
.choice .mk{flex:0 0 2em;height:2em;border-radius:50%;background:var(--acs);color:var(--ac);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:.9rem}
.choice.right{background:var(--gr);border-color:#7db5a3}.choice.right .mk{background:#7db5a3;color:#fff}
.choice.wrong{background:#fdecea;border-color:#e8a29a}.choice.wrong .mk{background:#e8a29a;color:#fff}
.choice:disabled:not(.right):not(.wrong){opacity:.6;cursor:default}
.result{font-weight:700;font-size:1.1rem;margin:14px 0 4px}
.explain{background:var(--gr);border-radius:14px;padding:6px 16px 12px;margin:10px 0}
.explain .calc{background:#fff;border-radius:10px;padding:8px 12px;font-weight:700}
.pager{display:flex;justify-content:space-between;gap:10px;margin-top:16px;flex-wrap:wrap}
.pager a{color:var(--ac);background:var(--s);border:1px solid var(--ln);border-radius:99px;padding:6px 16px;text-decoration:none;font-size:.9rem}
.teaser{display:block;margin-top:14px;padding:14px 18px;background:var(--gr);border-radius:var(--r);color:var(--fg);text-decoration:none}
.teaser b{color:var(--gr2)}
.teaser2{margin:16px 0;padding:12px 16px;background:var(--gr);border-radius:var(--r);font-size:.9rem}
.teaser2 b{color:var(--gr2)}.teaser2 a{color:var(--ac);overflow-wrap:anywhere}
"""

FONT_LINK = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap">')


def esc(s):
    return html.escape(str(s))


def decs(vals):
    """グラフ内の小数桁を揃える(0〜2桁)。"""
    for k in (0, 1, 2):
        if all(abs(v - round(v, k)) < 1e-9 for v in vals):
            return k
    return 2


def fmt(v, k=0):
    return f"{v:,.{k}f}"


NOGA = ('<script>(function(){try{var m=location.search.match(/[?&]noga=([01])/),k="noga",id="G-MS9416YMMM";'
        'if(m){if(m[1]=="1")localStorage.setItem(k,"1");else localStorage.removeItem(k);'
        'var f=function(){var d=document.createElement("div");d.setAttribute("role","status");'
        'd.style.cssText="position:fixed;left:8px;right:8px;bottom:8px;z-index:99;padding:10px 14px;background:#222;color:#fff;border-radius:8px;font:14px sans-serif;text-align:center";'
        'd.textContent=m[1]=="1"?"この端末のブラウザを、アクセス解析から除外しました":"この端末のブラウザの、アクセス解析の除外をやめました";'
        'document.body.appendChild(d);setTimeout(function(){d.remove()},4000)};'
        'if(document.body)f();else addEventListener("DOMContentLoaded",f)}'
        'if(localStorage.getItem(k)=="1")window["ga-disable-"+id]=true}catch(e){}})();</script>')


GA_TAG = (NOGA + '<script async src="https://www.googletagmanager.com/gtag/js?id=G-MS9416YMMM"></script>'
          '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
          "gtag('js',new Date());gtag('config','G-MS9416YMMM');</script>")


def page(title, body, depth=0, desc="", head=""):
    pre = "../" * depth
    return ('<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc or TAGLINE)}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc or TAGLINE)}">'
            f'<meta property="og:image" content="{BASE_URL}ogp.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta name="twitter:card" content="summary_large_image">{FONT_LINK}{GA_TAG}'
            f'<link rel="stylesheet" href="{pre}style.css">{head}</head><body><div class="wrap">'
            f'<header><h1><a href="{pre}index.html">{SITE}</a></h1><p class="tag">{TAGLINE}</p>'
            f'<nav class="links"><a href="{pre}index.html">新着一覧</a><a href="{pre}learn/index.html">先人から知る投資</a><a href="{pre}quiz/index.html">投資用語クイズ</a>'
            f'<a href="{pre}about.html">このサイトについて・免責</a></nav></header>{body}'
            f'<footer><p>{DISC}</p></footer></div></body></html>')


def flow_html(f):
    parts = []
    for st in f["steps"]:
        if "a" in st:
            parts.append(f'<div class="arrow"><span class="ar" aria-hidden="true"></span><em>{esc(st["a"])}</em></div>')
        else:
            parts.append(f'<div class="box"><b>{esc(st["t"])}</b><span>{esc(st["s"])}</span></div>')
    note = f'<p class="fnote">{esc(f["note"])}</p>' if f.get("note") else ""
    return ('<figure class="flow"><figcaption>儲けの仕組み(図解)</figcaption>'
            f'<div class="steps">{"".join(parts)}</div>{note}</figure>')


def vbar(c):
    labels, series = c["labels"], c["series"]
    n, m = len(labels), len(series)
    W, H, top, bot, side = 360, 210, 26, 34, 8
    allv = [v for s in series for v in s["values"]]
    assert min(allv) >= 0, "負の値のグラフは未対応です"
    mx = max(allv) or 1
    k = decs(allv)
    ph = H - top - bot
    gw = (W - side * 2) / n
    bw = gw * 0.72 / m
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(c["title"])}の棒グラフ">']
    out.append(f'<line x1="{side}" y1="{H-bot}" x2="{W-side}" y2="{H-bot}" stroke="#f0e2d0" stroke-width="2"/>')
    for i, lab in enumerate(labels):
        gx = side + i * gw + gw * 0.14
        fc = "予想" in lab
        for j, s in enumerate(series):
            v = s["values"][i]
            h = ph * v / mx
            x = gx + j * bw
            y = H - bot - h
            col = COLORS[j % len(COLORS)]
            extra = f' fill-opacity="0.5" stroke="{col}" stroke-dasharray="3 2"' if fc else ""
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-2:.1f}" height="{max(h,1):.1f}" rx="4" fill="{col}"{extra}/>')
            out.append(f'<text x="{x+(bw-2)/2:.1f}" y="{y-5:.1f}" text-anchor="middle" font-size="10.5" fill="#4a403a">{fmt(v, k)}</text>')
        out.append(f'<text x="{side+i*gw+gw/2:.1f}" y="{H-bot+16}" text-anchor="middle" font-size="10.5" fill="#85776c">{esc(lab)}</text>')
    out.append("</svg>")
    leg = ""
    if m > 1:
        leg = '<div class="legend">' + "".join(f'<span><i style="background:{COLORS[j%len(COLORS)]}"></i>{esc(s["name"])}</span>' for j, s in enumerate(series)) + "</div>"
    cnote = '<p class="cnote">うすい色は会社予想です。</p>' if any("予想" in l for l in labels) else ""
    return f'<div class="chart"><h5>{esc(c["title"])}</h5>{leg}{"".join(out)}{cnote}</div>'


def hbar(c):
    s = c["series"][0]
    mx = max(s["values"]) or 1
    k = decs(s["values"])
    rows = "".join(
        f'<div class="row"><span class="l">{esc(l)}</span><span class="bar"><i style="width:{max(v/mx*100,2):.1f}%"></i></span><span class="v">{fmt(v, k)}</span></div>'
        for l, v in zip(c["labels"], s["values"]))
    unit = f'(単位:{esc(c["unit"])})' if c.get("unit") else ""
    return f'<div class="chart"><h5>{esc(c["title"])}{unit}</h5><div class="hbar">{rows}</div></div>'


def widen_text_cells(h):
    """列が4つ以上の表で、長い文のセルに幅を確保する(スマホで1〜2文字ずつ折り返さないように。表は横に動かして読む)。"""
    def table(m):
        t = m.group(0)
        first = re.search(r"<tr.*?</tr>", t, re.S)
        if not first or len(re.findall(r"<t[hd][ >]", first.group(0))) < 4:
            return t
        def cell(c):
            text = html.unescape(re.sub(r"<[^>]+>", "", c.group(2))).strip()
            if len(text) < 15 or "class=" in (c.group(1) or ""):
                return c.group(0)
            return f'<td class="long"{c.group(1) or ""}>{c.group(2)}</td>'
        return re.sub(r"<td(\s[^>]*)?>(.*?)</td>", cell, t, flags=re.S)
    return re.sub(r"<table[ >].*?</table>", table, h, flags=re.S)


def apply_extras(p):
    secs = []
    for s in p["sections"]:
        h = s["html"]
        if p.get("flow") and "<p><b>儲けの仕組み</b></p>" in h:
            h = h.replace("<p><b>儲けの仕組み</b></p>", "<p><b>儲けの仕組み</b></p>" + flow_html(p["flow"]), 1)
        mine = [c for c in p.get("charts", []) if c["section"] == s["title"]]
        by_table = {}
        for c in mine:
            by_table.setdefault(c.get("table", 0), []).append(c)
        marker = "</table></div>"
        pos, start = [], 0
        while True:
            k = h.find(marker, start)
            if k < 0:
                break
            pos.append(k + len(marker))
            start = k + len(marker)
        for t in sorted(by_table, reverse=True):
            assert t < len(pos), f"{p['id']}: {s['title']} に表{t}がありません"
            cs = "".join(hbar(c) if c["type"] == "hbar" else vbar(c) for c in by_table[t])
            h = h[:pos[t]] + f'<div class="charts">{cs}</div>' + h[pos[t]:]
        secs.append((s["title"], widen_text_cells(h)))
    return secs



TAGS = [
    ("edu", "教育・学習", ["教育", "学習", "塾", "学び", "検定", "スクール", "eラーニング", "学力"]),
    ("lang", "語学・翻訳", ["語学", "英語", "日本語", "翻訳", "多言語", "音声認識"]),
    ("ai", "AI・音声", ["AI", "音声認識"]),
    ("dev", "ソフト開発・IT", ["アプリ", "開発", "ソフト", "IT", "SDV", "テスト", "デジタル", "システム"]),
    ("hr", "人材・研修", ["人材", "研修", "リカレント", "外国人", "社会人"]),
]


def tags_of(p):
    """手動指定(p['tags'])があればそれを使い、なければテーマ文のキーワードに当てはまる数が多い順に、最大2つ付ける。"""
    names = {k: n for k, n, _ in TAGS}
    if p.get("tags"):
        return [k for k in p["tags"] if k in names]
    text = p["name"] + p["theme"]
    scored = [(sum(text.count(w) for w in kws), -i, k) for i, (k, n, kws) in enumerate(TAGS)]
    scored = [x for x in scored if x[0] > 0]
    scored.sort(reverse=True)
    return [k for _, _, k in scored[:2]]


def num(v):
    m = re.search(r"\d+(?:\.\d+)?", str(v))
    return float(m.group(0)) if m else None


def row(p, pre=""):
    a = {"minbuy": num(p["minBuy"]), "per": num(p["per"]), "pbr": num(p["pbr"]), "yield": num(p["yield"])}
    attrs = " ".join(f'data-{k}="{v}"' for k, v in a.items() if v is not None)
    tg = " ".join(tags_of(p))
    def short(x):
        s = re.sub(r"[()（）].*$", "", str(x)).replace("約", "").strip()
        return s if "実績" in s and "予想" in s else s.replace("予想", "").strip()
    meta = (f'最低 {esc(short(p["minBuy"]))} ／ PER {esc(short(p["per"]))} ／ PBR {esc(short(p["pbr"]))} ／ 利回り {esc(short(p["yield"]))}')
    return (f'<a href="{pre}posts/{p["id"]}.html" data-id="{p["id"]}" data-tags="{tg}" {attrs} '
            f'data-q="{esc(p["name"] + " " + p["code"] + " " + p["theme"])}">'
            f'<span class="d">{p["date"]}</span><span><b>{esc(p["name"])}</b>({esc(p["code"])})</span>'
            f'<span class="t">{esc(p["theme"])}</span><span class="m">{meta}</span></a>')


def tag_chips(p, pre=""):
    names = {k: n for k, n, _ in TAGS}
    return "".join(f'<a class="chip" href="{pre}theme/{k}.html">{names[k]}</a>' for k in tags_of(p))


FILTER_JS = """<script>(function(){var L=document.getElementById('plist');if(!L)return;
var items=[].slice.call(L.querySelectorAll('a[data-id]')),q=document.getElementById('fq'),s=document.getElementById('fs'),
c=document.getElementById('fc'),cnt=document.getElementById('fn'),chips=[].slice.call(document.querySelectorAll('[data-tagbtn]')),tag='';
function val(a,k){var v=parseFloat(a.getAttribute('data-'+k));return isNaN(v)?null:v}
function run(){var w=q.value.trim().toLowerCase(),n=0;items.forEach(function(a){
var ok=(!w||a.getAttribute('data-q').toLowerCase().indexOf(w)>=0)&&(!tag||(' '+a.getAttribute('data-tags')+' ').indexOf(' '+tag+' ')>=0);
if(ok&&c.checked){var m=val(a,'minbuy');ok=m!==null&&m<=10}
a.style.display=ok?'':'none';if(ok)n++});
var key=s.value,arr=items.slice();
var L5=document.getElementById('latest5'),plain=!w&&!tag&&!c.checked&&key==='new',top={};
if(L5){[].forEach.call(L5.querySelectorAll('a[data-id]'),function(a){top[a.getAttribute('data-id')]=1});var fb=document.querySelector('.fbox'),t0=fb?fb.getBoundingClientRect().top:0,was=L5.style.display;L5.style.display=plain?'':'none';if(fb&&was!==L5.style.display&&window.scrollY>0){var d=fb.getBoundingClientRect().top-t0;if(d)window.scrollBy(0,d)}
if(plain)items.forEach(function(a){if(top[a.getAttribute('data-id')])a.style.display='none'})}
if(key!=='new'){var dir=key==='yield'?-1:1;arr.sort(function(x,y){var a=val(x,key==='min'?'minbuy':key),b=val(y,key==='min'?'minbuy':key);
if(a===null&&b===null)return 0;if(a===null)return 1;if(b===null)return -1;return dir*(a-b)})}
else{arr.sort(function(x,y){return x.getAttribute('data-id')<y.getAttribute('data-id')?1:-1})}
arr.forEach(function(a){L.appendChild(a)});cnt.textContent=plain&&L5?'最新の5件は上に表示中。ここには残りの'+(n-5)+'件を表示':n+'件を表示';document.getElementById('fe').style.display=n?'none':''}
q.addEventListener('input',run);s.addEventListener('change',run);c.addEventListener('change',run);
chips.forEach(function(b){b.addEventListener('click',function(){tag=b.getAttribute('data-tagbtn')===tag?'':b.getAttribute('data-tagbtn');
chips.forEach(function(x){x.setAttribute('aria-pressed',x.getAttribute('data-tagbtn')===tag?'true':'false')});run()})});run()})();</script>"""

CSS_LIST = """
.list .m{grid-column:2;color:var(--mu);font-size:.8rem}
.chip{display:inline-block;margin:2px 6px 2px 0;padding:1px 12px;border-radius:99px;border:1px solid var(--ln);background:var(--s);color:var(--ac);font:inherit;font-size:.82rem;text-decoration:none;cursor:pointer}
.chip[aria-pressed="true"]{background:var(--ac);color:#fff;border-color:var(--ac)}
.fbox{background:var(--s);border:1px solid var(--ln);border-radius:var(--r);padding:12px 14px;margin:10px 0}
.fbox input[type=search],.fbox select{font:inherit;font-size:.92rem;padding:6px 10px;border:1px solid var(--ln);border-radius:10px;background:#fff;color:var(--fg);max-width:100%}
.fbox input[type=search]{width:100%;margin-bottom:8px}.fbox label{font-size:.88rem;margin-right:12px;display:inline-block;margin-top:6px}
.sh{font-size:1.1rem;margin:22px 0 6px}
.toc{margin:14px 0 4px}.toc .note{display:block;margin-bottom:4px}
article h3[id]{scroll-margin-top:12px}
"""


def article_ld(p, title, desc):
    """検索エンジン向けの記事情報(構造化データ)。記事に書いてある内容だけを入れる。"""
    org = {"@type": "Organization", "name": SITE, "url": BASE_URL}
    data = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
            "datePublished": p["date"], "inLanguage": "ja", "mainEntityOfPage": f"{BASE_URL}posts/{p['id']}.html",
            "author": org, "publisher": org}
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + '</script>')


def terms_card(quizzes):
    """記事の末尾に置く、数字の用語のクイズへの案内。"""
    first = [q for q in quizzes if q["term"] in FIRST_TERMS]
    if not first:
        return ""
    chips = "".join(f'<a class="chip" href="../quiz/{q["id"]}.html">{esc(q["term"])}</a>' for q in first)
    return ('<aside class="fbox"><b>数字の用語でつまずいたら</b><br>'
            '<span class="note">1問ずつの選択式クイズです。答えると解説が出ます。</span>'
            f'<div>{chips}</div></aside>')


def post(p, picks=(), quizzes=()):
    st = "".join(f"<div><dt>{k}</dt><dd>{esc(v)}</dd></div>" for k, v in
                 [("株価", f"{p['price']}({p['asOf']})"), ("最低購入代金", p["minBuy"]), ("PER", p["per"]), ("PBR", p["pbr"]), ("配当利回り", p["yield"])])
    secs = ""
    toc = []
    for i, (t, h) in enumerate(apply_extras(p)):
        toc.append(f'<a class="chip" href="#s{i}">{esc(t)}</a>')
        secs += f'<h3 id="s{i}">{esc(t)}</h3>{h}'
        if i == 0:
            secs += AD_SLOT
    src = "".join(f'<li><a href="{esc(x["url"])}" rel="noopener">{esc(x["title"])}</a></li>' for x in p["sources"])
    mine = set(tags_of(p))
    names = {k: n for k, n, _ in TAGS}
    same = [x for x in picks if x is not p and mine & set(tags_of(x))][:3]
    rel = ""
    if same:
        label = "、".join(f"「{names[k]}」" for k in tags_of(p))
        rel = (f'<h3 id="rel">同じテーマの記事</h3><p class="note">{esc(label)}{"のいずれか" if len(tags_of(p)) > 1 else ""}に関わる、ほかの会社のメモです。</p>'
               f'<nav class="list">{"".join(row(x, "../") for x in same)}</nav>')
    pn = ""
    idx = next((i for i, x in enumerate(picks) if x is p), None)
    if idx is not None:
        newer = picks[idx - 1] if idx > 0 else None
        older = picks[idx + 1] if idx + 1 < len(picks) else None
        if newer or older:
            pn = ('<nav class="pager" aria-label="前後の記事">'
                  + (f'<a href="{older["id"]}.html">← 前の記事:{esc(older["name"])}</a>' if older else '<span></span>')
                  + (f'<a href="{newer["id"]}.html">次の記事:{esc(newer["name"])} →</a>' if newer else '<span></span>')
                  + '</nav>')
    body = (f'<article><div class="note">{p["date"]} ／ 証券コード {esc(p["code"])}</div><h2>{esc(p["name"])}</h2>'
            f'<div>{tag_chips(p, "../")}</div><p class="theme">{esc(p["theme"])}</p><dl class="stats">{st}</dl><p class="concl">{p["conclusion"]}</p><nav class="toc" aria-label="この記事の目次"><span class="note">この記事の目次</span><div>{"".join(toc)}<a class="chip" href="#src">参考にした資料</a></div></nav>{secs}'
            f'{AD_SLOT}<h3 id="src">参考にした資料</h3><ul class="src">{src}</ul>{terms_card(quizzes)}{rel}{pn}{KASEGI_CARD}</article>')
    title = f"{p['name']}({p['code']})の事業内容・PER・PBR"
    desc = f"{p['name']}({p['code']})の事業内容・数字・気をつける点のメモ。{p['theme']}"
    return page(f"{title} | {SITE}", body, 1, desc, article_ld(p, title, desc))


QUIZ_JS = """<script>(function(){
var box=document.getElementById('quiz'),ans=+box.dataset.answer,txt=box.dataset.text;
var btns=box.querySelectorAll('.choice'),res=document.getElementById('result'),ex=document.getElementById('explain'),done=false;
btns.forEach(function(b,i){b.addEventListener('click',function(){
if(done)return;done=true;
btns.forEach(function(x,j){x.disabled=true;if(j===ans)x.classList.add('right');else if(j===i)x.classList.add('wrong');});
res.textContent=(i===ans)?'正解です!':'おしい! 正解は「'+txt+'」です。';
ex.hidden=false;ex.scrollIntoView({behavior:'smooth',block:'nearest'});
});});
})();</script>"""

MARKS = "アイウエ"


def quiz_page(qz, prev, nxt, total):
    n = int(qz["id"][1:])
    ch = "".join(f'<button type="button" class="choice"><span class="mk">{MARKS[i]}</span><span>{esc(c)}</span></button>' for i, c in enumerate(qz["choices"]))
    memo = f'<h4>初心者向けメモ</h4><p>{esc(qz["memo"])}</p>'
    tip = f'<h4>見るときのポイント</h4><p>{esc(qz["tip"])}</p>' if qz.get("tip") else ""
    pager = '<div class="pager">'
    pager += f'<a href="{prev["id"]}.html">← 前の問題</a>' if prev else '<span></span>'
    pager += '<a href="index.html">問題一覧</a>'
    pager += f'<a href="{nxt["id"]}.html">次の問題 →</a>' if nxt else '<span></span>'
    pager += "</div>"
    body = (f'<article><div class="note">投資用語クイズ 第{n}問(全{total}問) ／ 用語:{esc(qz["term"])}</div>'
            f'<h2>{esc(qz["term"])}クイズ</h2><p class="q">{esc(qz["question"])}</p>'
            f'<div id="quiz" data-answer="{qz["answer"]}" data-text="{esc(qz["choices"][qz["answer"]])}"><div class="choices">{ch}</div>'
            '<p id="result" class="result" role="status" aria-live="polite"></p>'
            f'<div id="explain" class="explain" hidden><h4>解説</h4><p class="calc">{esc(qz["calc"])}</p>{memo}{tip}</div></div>'
            '<noscript><style>#explain[hidden]{display:block}</style></noscript>'
            f'{AD_SLOT}{pager}<p class="disc">{QUIZ_DISC}</p></article>{QUIZ_JS}')
    return page(f"{qz['term']}クイズ 第{n}問 | {SITE}", body, 1, f"投資用語「{qz['term']}」の選択式クイズ(第{n}問)。答えたあとに、初心者向けの解説と、数字を見るときのポイントが出ます。")


def learn_page():
    cfg = json.load(open(os.path.join(ROOT, "data", "learn.json"), encoding="utf8"))
    tag, author = cfg["amazon_tag"], cfg["author"]
    groups = []
    for b in cfg["books"]:
        if b["g"] not in groups:
            groups.append(b["g"])
    body = ""
    for g in groups:
        items = ""
        for b in cfg["books"]:
            if b["g"] != g:
                continue
            url = f"https://www.amazon.co.jp/s?k={b['isbn']}&amp;tag={tag}"
            items += (f'<div class="bk"><a href="{url}" rel="sponsored noopener" target="_blank">{esc(b["title"])}</a>'
                      f'<div class="by">{esc(author)} / {esc(b["pub"])} / {b["year"]}年 / ISBN {b["isbn"]}</div><p>{esc(b["note"])}</p></div>')
        body += f"<h3>{esc(g)}</h3>{items}"
    intro = (f"<article><h2>先人から知る投資</h2>"
             f"<p class=\"theme\">経験のある人の考え方を、本で学ぶためのページです。ここでは、{esc(author)}さんの書籍を、出版年の新しい順ではなく、読みやすい順にまとめました。</p>"
             f"<p class=\"aff\"><b>広告について</b> このページの書籍リンクはアフィリエイトリンク(広告)です。リンク先で購入されると、運営者に報酬が入ることがあります。"
             f"Amazonのアソシエイトとして、{SITE}は適格販売により収入を得ています。</p>"
             f"<p>{esc(author)}さんは、楽天証券経済研究所のチーフ・ストラテジストとして、投資に関する解説を書いています。"
             f"当サイトは、{esc(author)}さんや各出版社とは関係のない、個人の運営です。紹介は、当サイトの運営者の判断によるものです。</p>"
             f"{AD_SLOT}{body}"
             f"<h3>先人の本を読むときの注意</h3><ul>"
             f"<li>出版年が古い本は、制度や税金、市場の状況が今と違うことがあります。</li>"
             f"<li>本に書かれているのは、著者の考え方と、書かれた時点の事例です。同じ結果になるとは限りません。</li>"
             f"<li>紹介文は、書名と出版社の情報から書いたもので、本の中身を要約したものではありません。内容は、各書籍のページで確かめてください。</li>"
             f"<li>書籍は参考です。投資の判断は、ご自身の責任で行ってください。</li></ul>"
             f"<p class=\"disc\">{DISC}</p></article>")
    os.makedirs(os.path.join(OUT, "learn"), exist_ok=True)
    open(os.path.join(OUT, "learn", "index.html"), "w", encoding="utf8").write(
        page("先人から知る投資 | " + SITE, intro, 1, f"{author}さんの書籍を、読みやすい順に紹介するページです。"))


BASE_URL = "https://takahiroukai.github.io/stock-memo2/"


def write_sitemap(picks):
    """docs/ にある公開ページから sitemap.xml と robots.txt を作る(毎回のビルドで更新される)。"""
    # 更新日は、記事なら記事の日付、一覧ページなら載っているいちばん新しい記事の日付。分からないページには付けない。
    dates = {f"posts/{p['id']}.html": p["date"] for p in picks}
    dates[""] = max(p["date"] for p in picks)
    for k, _, _ in TAGS:
        sub = [p["date"] for p in picks if k in tags_of(p)]
        if sub:
            dates[f"theme/{k}.html"] = max(sub)
    urls = []
    for dirpath, _, files in os.walk(OUT):
        for f in files:
            if not f.endswith(".html") or f.startswith("google"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, f), OUT).replace(os.sep, "/")
            if rel == "index.html":
                rel = ""
            elif rel.endswith("/index.html"):
                rel = rel[: -len("index.html")]
            urls.append(BASE_URL + rel)
    def entry(u):
        d = dates.get(u[len(BASE_URL):])
        mod = f"<lastmod>{d}</lastmod>" if d else ""
        return f"<url><loc>{html.escape(u)}</loc>{mod}</url>"
    body = "".join(entry(u) for u in sorted(set(urls)))
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf8").write(
        f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n")
    return len(set(urls))


def add_canonical():
    """全ページに、そのページ自身のURLを正規URL(canonical)として入れる。"""
    for dirpath, _, files in os.walk(OUT):
        for f in files:
            if not f.endswith(".html") or f.startswith("google"):
                continue
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, OUT).replace(os.sep, "/")
            if rel == "index.html":
                rel = ""
            elif rel.endswith("/index.html"):
                rel = rel[: -len("index.html")]
            h = open(path, encoding="utf8").read()
            if 'rel="canonical"' in h:
                continue
            tag = f'<link rel="canonical" href="{html.escape(BASE_URL + rel)}">'
            h = h.replace('<meta name="twitter:card"', tag + '<meta name="twitter:card"', 1)
            open(path, "w", encoding="utf8").write(h)


def main():
    picks = json.load(open(os.path.join(ROOT, "data", "picks.json"), encoding="utf8"))
    quizzes = json.load(open(os.path.join(ROOT, "data", "quizzes.json"), encoding="utf8"))
    blob = json.dumps(picks, ensure_ascii=False) + json.dumps(quizzes, ensure_ascii=False)
    assert NG not in blob, "非公開の評価内容が混ざっています"
    for d in ("posts", "quiz"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
        for f in os.listdir(os.path.join(OUT, d)):
            os.remove(os.path.join(OUT, d, f))
    for d in ("theme",):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
        for f in os.listdir(os.path.join(OUT, d)):
            os.remove(os.path.join(OUT, d, f))
    for p in picks:
        open(os.path.join(OUT, "posts", p["id"] + ".html"), "w", encoding="utf8").write(post(p, picks, quizzes))
    rows = "".join(row(p) for p in picks)
    latest = "".join(row(p) for p in picks[:5])
    teaser = (f'<a class="teaser" href="quiz/index.html"><b>投資用語クイズ(全{len(quizzes)}問)</b><br>'
              'PER・PBR・配当利回りなどを、選択式で楽しく学べます。回答後に初心者向けの解説つき。</a>')
    teaser += ('<a class="teaser" href="learn/index.html" style="margin-top:10px"><b>先人から知る投資</b><br>'
               '経験のある人の書籍を、読みやすい順に紹介します(広告リンクを含みます)。</a>')
    counts = {k: sum(1 for p in picks if k in tags_of(p)) for k, _, _ in TAGS}
    tagbtns = "".join(f'<button type="button" class="chip" data-tagbtn="{k}" aria-pressed="false">{n}({counts[k]})</button>'
                      for k, n, _ in TAGS if counts[k])
    theme_links = "".join(f'<a class="chip" href="theme/{k}.html">{n}</a>' for k, n, _ in TAGS if counts[k])
    fbox = ('<div class="fbox"><input type="search" id="fq" placeholder="社名・コード・キーワードで探す" aria-label="検索">'
            f'<div>{tagbtns}</div>'
            '<label>並べ替え <select id="fs"><option value="new">新しい順</option><option value="min">最低購入代金が安い順</option>'
            '<option value="per">PERが低い順</option><option value="pbr">PBRが低い順</option><option value="yield">配当利回りが高い順</option></select></label>'
            '<label><input type="checkbox" id="fc"> 最低購入代金10万円以下</label> <span class="note" id="fn"></span></div>')
    idx = (f'{teaser}<div id="latest5"><h2 class="sh">最新の5件</h2><nav class="list">{latest}</nav></div>'
           f'<h2 class="sh">テーマから探す</h2><div>{theme_links}</div>{AD_SLOT}'
           f'<h2 class="sh">すべての記事(全{len(picks)}件)</h2>{fbox}'
           f'<nav class="list" id="plist">{rows}</nav><p class="note" id="fe" style="display:none">条件に合う記事はありません。</p>{FILTER_JS}')
    for k, n, _ in TAGS:
        sub = [p for p in picks if k in tags_of(p)]
        if not sub:
            continue
        body = (f'<article><h2>{n}</h2><p>「{n}」に関わる記事です(全{len(sub)}件)。分類は、記事のテーマ文のキーワードから自動で付けています。</p>'
                f'<nav class="list">{"".join(row(p, "../") for p in sub)}</nav>{AD_SLOT}</article>')
        open(os.path.join(OUT, "theme", k + ".html"), "w", encoding="utf8").write(
            page(f"{n} | {SITE}", body, 1, f"{n}に関わる日本の上場企業の調査メモ一覧。"))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf8").write(page(f"{SITE} | 日本株の事業内容・PER・PBRを、1社ずつまとめた個人メモ", idx, 0, "日本株の注目銘柄を1日1社ずつ、事業内容・PER・PBR・配当利回り・気をつける点でまとめた個人の調査メモ。スマホで3分ほどで読めます。10万円前後で買える銘柄の一覧、テーマ別の一覧つき。"))
    qrows = "".join(f'<a href="{q["id"]}.html"><span class="d">第{int(q["id"][1:])}問</span><span><b>{esc(q["term"])}</b></span>'
                    f'<span class="t">{esc(q["question"])}</span></a>' for q in quizzes)
    first = [q for q in quizzes if q["term"] in FIRST_TERMS]
    qfirst = ('<div class="fbox"><b>記事を読む前に、まずこの%d問</b><br><span class="note">記事の一覧に並ぶ数字(最低購入代金・PER・PBR・利回り)の用語です。</span><div>%s</div></div>'
              % (len(first), "".join(f'<a class="chip" href="{q["id"]}.html">{esc(q["term"])}</a>' for q in first))) if first else ""
    qbody = (f'<article><h2>投資用語クイズ</h2><p>投資指標の用語を、選択式のクイズで学べます。1問ごとに1ページで、回答すると初心者向けの解説が出ます。</p>{qfirst}'
             f'<nav class="list">{qrows}</nav>{AD_SLOT}<p class="disc">{QUIZ_DISC}</p></article>')
    open(os.path.join(OUT, "quiz", "index.html"), "w", encoding="utf8").write(page("投資用語クイズ(PER・PBRなど) | " + SITE, qbody, 1, "PER・PBR・配当利回りなどの投資用語を、選択式クイズで確かめられます。答えたあとに初心者向けの解説が出ます。"))
    for i, q in enumerate(quizzes):
        prev = quizzes[i - 1] if i > 0 else None
        nxt = quizzes[i + 1] if i + 1 < len(quizzes) else None
        open(os.path.join(OUT, "quiz", q["id"] + ".html"), "w", encoding="utf8").write(quiz_page(q, prev, nxt, len(quizzes)))
    about = (f"<article><h2>このサイトについて</h2><p>今は目立たないが、今後重要性が増しそうな日本の上場企業を、事業内容を中心にまとめた個人の調査メモです。"
             f"株価指標や用語の簡単な解説、投資用語のクイズもあります。</p><h3>免責事項</h3><p>{DISC}</p>"
             f"<p>情報の出典は各記事の末尾に記載しています。確認できなかった項目は「未確認」と書き、推測では埋めないようにしています。</p>"
             f"<h3>広告について</h3><p>当サイトは広告を掲載することがあります。広告の内容と記事の評価は無関係です。</p></article>")
    open(os.path.join(OUT, "about.html"), "w", encoding="utf8").write(page("このサイトについて・免責 | " + SITE, about, 0, "注目銘柄メモの書き方、数字の時点と出典の扱い、免責事項。売買を勧めるものではなく、個人の調査メモです。"))
    learn_page()
    open(os.path.join(OUT, "style.css"), "w", encoding="utf8").write(CSS + CSS_LEARN + CSS_LIST)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    add_canonical()
    n_urls = write_sitemap(picks)
    print("built", len(picks), "posts,", len(quizzes), "quizzes, sitemap", n_urls, "urls")


if __name__ == "__main__":
    main()
