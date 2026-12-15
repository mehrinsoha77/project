"""U4: the field screen /today as pre-generated static HTML, one page per union per pass per language.

Run at build time (app/package.json "prebuild"), so the ~700 generated files aren't committed; they are
rebuilt from the committed data on every build (stdlib only, no third-party packages needed).

    python scripts/gen_today.py                       # the 6 demo passes, 30 Jun - 17 Aug 2023
    python scripts/gen_today.py --dates 2023-07-12    # just one pass

Writes app/public/today/:
  <union>/<date>/index.html      Bangla page (rows in the HTML: place 1 shows even if JavaScript fails)
  <union>/<date>/en/index.html   English page
  <union>/<date>/data.json       the slim list, for the laptop multi-union view
  <union>/index.html             copy of the newest pass (what /today/<union> and the QR open)
  index.html                     union picker; multi/index.html the multi-union shell; sw.js offline cache
Next.js serves them through rewrites in app/next.config.js, including the share link /today?u=<union>&d=<date>.

Everything shown comes from the data files (predictions, banks, reach, place names) and app/i18n/*.json.
No model numbers on the page (no %, no probabilities): the only number about the model is the skill line.
These are demo pages from past passes: each says so in a sticky banner and measures freshness from
pass + 2 days, or from ?asof=YYYY-MM-DD (used to show the stale, very-stale and expired states).
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import html
import json
import math
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_brief as gb  # noqa: E402

ROOT = gb.ROOT
OUT = ROOT / "app" / "public" / "today"
DEMO_DATES = ["2023-06-30", "2023-07-12", "2023-07-24", "2023-08-05", "2023-08-17", "2023-08-29"]
MAP_W, MAP_H = 328, 240
INK, SLATE, PAPER, SHALLOW, DEEP, RISK, CAUTION = "#1B1F23", "#56606B", "#FFFFFF", "#DDEBF3", "#0B4F6C", "#A3161A", "#F4C542"
esc = html.escape


class Lang:
    def __init__(self, code: str):
        self.code = code
        self.d = gb.load(gb.I18N / f"{code}.json")
        self.s = self.d["strings"]
        self.digits = self.d["digits"]
        self.months = self.d["months"]
        self.bn = gb.BN() if code == "bn" else None

    def num(self, x) -> str:
        return "".join(self.digits[int(c)] if c.isdigit() else c for c in str(x))

    def date(self, d: dt.date) -> str:
        if self.code == "bn":
            return f"{self.num(d.day)} {self.months[d.month - 1]} {self.num(d.year)}"
        return f"{d.day} {self.months[d.month - 1][:3]} {d.year}"

    def t(self, key: str, **kw) -> str:
        return self.s[key].format(**{k: (self.num(v) if isinstance(v, (int, float)) else v) for k, v in kw.items()})

    def reason(self, en: str) -> str:
        return self.bn.reason(en) if self.bn else en


def union_label(L: Lang, admin: dict, union: str, upz: str) -> str:
    if L.code == "bn":
        info = admin["union"][union]
        u = info["bn"] if info["paurashava"] else f"{info['bn']} {L.s['union.suffix']}"
        return f"{u}, {admin['upazila'][upz]}"
    return f"{union}{'' if union.endswith('Paurashava') else ' Union'}, {upz}"


def union_short(L: Lang, admin: dict, union: str) -> str:
    return admin["union"][union]["bn"] if L.code == "bn" else union


# ---------------------------------------------------------------- map (screen, 1.9)
def screen_map(L: Lang, reach: dict, pos: dict, union_segs: list[dict], listed: list[dict]) -> str:
    tr = {t["id"]: t for t in reach["transects"]}
    pts = {i: gb.bank_point(t, pos[i], reach["s_range"]) for i, t in tr.items() if pos.get(i) is not None}
    seg_ll = {s["segment_id"]: (s["lon"], s["lat"]) for s in union_segs}

    def where(i):
        return pts.get(i) or seg_ll.get(i) or (tr[i]["lon"], tr[i]["lat"])

    focus = [where(p["id"]) for p in listed] if len(listed) >= 2 else [where(s["segment_id"]) for s in union_segs]
    lat0 = sum(p[1] for p in focus) / len(focus)
    kx, ky = 111_320.0 * math.cos(math.radians(lat0)), 110_540.0
    xs, ys = [p[0] * kx for p in focus], [p[1] * ky for p in focus]
    x0, x1, y0, y1 = min(xs) - 1000, max(xs) + 1000, min(ys) - 1000, max(ys) + 1000
    sc = min((MAP_W - 16) / (x1 - x0), (MAP_H - 56) / (y1 - y0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def xy(ll):
        return (MAP_W / 2 + (ll[0] * kx - cx) * sc, 28 + (MAP_H - 56) / 2 - (ll[1] * ky - cy) * sc)

    paths, shown = [], {"W": 0, "E": 0}
    for bank in ("W", "E"):
        run = []
        for t in sorted((t for t in tr.values() if t["bank"] == bank), key=lambda t: t["chainage_m"]):
            q = xy(pts[t["id"]]) if t["id"] in pts else None
            if q and -60 < q[0] < MAP_W + 60 and -60 < q[1] < MAP_H + 60:
                run.append(f"{q[0]:.1f},{q[1]:.1f}")
                shown[bank] += 0 <= q[0] <= MAP_W and 0 <= q[1] <= MAP_H
            elif run:
                paths.append(run)
                run = []
        if run:
            paths.append(run)
    el = [f'<rect width="{MAP_W}" height="{MAP_H}" fill="{PAPER}"/>', '<g clip-path="url(#mc)">']
    for r in paths:
        if len(r) > 1:
            el.append(f'<path d="M{" L".join(r)}" fill="none" stroke="{DEEP}" stroke-width="2" stroke-linejoin="round"/>')
    placed = []
    for p in listed:
        x, y = xy(where(p["id"]))
        ax, ay = x, y
        side = -1 if p["id"].startswith("W") else 1
        while any(math.hypot(x - u, y - v) < 30 for u, v in placed):
            x += side * 30
        if (x, y) != (ax, ay):
            el.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="1"/>')
        placed.append((x, y))
        hi = p["tier"] == "warning_eligible"
        el.append(f'<g class="pin" data-n="{p["n"]}"><circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="{PAPER}"/>'
                  f'<circle class="ring" cx="{x:.1f}" cy="{y:.1f}" r="18" fill="none" stroke="{DEEP}" stroke-width="4" opacity="0"/>'
                  f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{13 if hi else 12}" fill="{RISK if hi else PAPER}" '
                  f'stroke="{RISK if hi else INK}" stroke-width="{0 if hi else 2}"/>'
                  f'<text x="{x:.1f}" y="{y + 5.5:.1f}" text-anchor="middle" font-size="16" font-weight="700" '
                  f'fill="{PAPER if hi else INK}">{L.num(p["n"])}</text></g>')
    el.append("</g>")
    lab = f'font-size="16" fill="{INK}" paint-order="stroke" stroke="{PAPER}" stroke-width="4" stroke-opacity="0.85"'
    el.append(f'<text x="8" y="20" {lab}>{esc(L.s["map.north"])} ↑</text>')
    km = 1000 * sc
    el.append(f'<path d="M{MAP_W-12-km:.1f},14 H{MAP_W-12}" stroke="{INK}" stroke-width="2"/>'
              f'<text x="{MAP_W-12}" y="32" text-anchor="end" {lab}>{esc(L.s["map.km"])}</text>')
    if shown["W"]:
        el.append(f'<text x="8" y="{MAP_H-10}" {lab}>{esc(L.s["bank.W"])}</text>')
    if shown["E"]:
        el.append(f'<text x="{MAP_W-8}" y="{MAP_H-10}" text-anchor="end" {lab}>{esc(L.s["bank.E"])}</text>')
    return (f'<svg class="map" viewBox="0 0 {MAP_W} {MAP_H}" role="img" aria-label="{esc(L.s["today.map.h2"])}: '
            f'{esc(L.s["today.map.caption"])}" font-family="inherit"><clipPath id="mc"><rect width="{MAP_W}" height="{MAP_H}"/>'
            f'</clipPath>{"".join(el)}</svg>')


def spark(series: list[tuple[str, float]]) -> dict | None:
    """Bank position over the 12 months to this pass, relative to the first value; + = toward the river."""
    if len(series) < 3:
        return None
    b0 = series[0][1]
    vals = [-(v - b0) for _, v in series]                 # bank_pos_m is + landward, so flip
    lo, hi = min(vals + [0]), max(vals + [0])
    span = max(hi - lo, 20)
    w, h = 328, 120
    pts = [(8 + i * (w - 16) / (len(vals) - 1), 8 + (hi - v) * (h - 16) / span) for i, v in enumerate(vals)]
    z = 8 + hi * (h - 16) / span
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    svg = (f'<svg viewBox="0 0 {w} {h}" aria-hidden="true"><path d="M8,{z:.1f} H{w-8}" stroke="{SLATE}" stroke-width="1" '
           f'stroke-dasharray="4 4"/><path d="{d}" fill="none" stroke="{DEEP}" stroke-width="2"/>'
           f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3" fill="{DEEP}"/></svg>')
    return {"svg": svg, "change_m": round(series[-1][1] - b0), "start": series[0][0], "end": series[-1][0]}


# ---------------------------------------------------------------- page
CSS = """*{box-sizing:border-box}html{color-scheme:light;-webkit-text-size-adjust:100%}body{margin:0;background:#fff;color:#1B1F23;
font-family:"Noto Sans Bengali","Kohinoor Bangla","Nirmala UI","Vrinda",system-ui,sans-serif;font-size:1rem;line-height:1.625}
:lang(en){line-height:1.375}a{color:#0B4F6C}.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.skip{position:absolute;left:8px;top:-64px;background:#0B4F6C;color:#fff;padding:12px 16px;z-index:9}.skip:focus{top:8px}
:focus-visible{outline:3px solid #0B4F6C;outline-offset:2px}
.bar{height:56px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;border-bottom:1px solid #DDEBF3}
.app{font-size:1.25rem;font-weight:700}.lang{display:flex;border:1px solid #56606B;border-radius:4px;overflow:hidden}
.lang a{min-width:56px;min-height:48px;display:flex;align-items:center;justify-content:center;font-weight:700;text-decoration:none;color:#1B1F23;padding:0 8px}
.lang a[aria-checked=true]{background:#0B4F6C;color:#fff}
.bn{padding:12px 16px;min-height:48px;font-size:1rem}.bn b{font-weight:700}.demo{background:#F4C542;position:sticky;top:0;z-index:5}
.st{background:#F4C542}.vs{background:#F4C542;border-left:4px solid #A3161A}.off{background:#DDEBF3}.err{border:1px solid #56606B;border-left:4px solid #A3161A}
main{padding:0 16px;max-width:1280px;margin:0 auto}h1{font-size:1.5rem;line-height:1.5;margin:16px 0 8px}
h2{font-size:1.125rem;line-height:1.67;margin:24px 0 8px}
select{width:100%;max-width:560px;min-height:48px;font:inherit;font-size:1.125rem;font-weight:700;color:#1B1F23;background:#fff;
border:1px solid #56606B;border-radius:4px;padding:0 12px}.fresh{color:#56606B;margin:8px 0}
.tools{display:none;gap:12px;flex-wrap:wrap;margin:8px 0}
.btn{display:flex;align-items:center;justify-content:center;width:100%;min-height:48px;padding:0 16px;border-radius:4px;font:inherit;
font-size:1.125rem;font-weight:700;text-decoration:none;cursor:pointer;margin:12px 0 0}.pri{background:#0B4F6C;color:#fff;border:0}
.sec{background:#fff;color:#0B4F6C;border:2px solid #0B4F6C}.btn:active{filter:brightness(.9)}
ol.rows{list-style:none;margin:0;padding:0}.row{display:flex;width:100%;min-height:72px;padding:12px 0;gap:12px;align-items:center;
background:none;border:0;border-bottom:1px solid #DDEBF3;text-align:left;font:inherit;color:inherit;cursor:pointer}
.row[aria-selected=true]{background:#DDEBF3}.badge{flex:0 0 32px;width:32px;height:32px;border-radius:50%;display:flex;
align-items:center;justify-content:center;font-weight:700;align-self:flex-start}
.hi{background:#A3161A;color:#fff}.wa{background:#fff;color:#1B1F23;border:2px solid #1B1F23}
.ex .badge,.ex .tx{opacity:1;color:#56606B}.ex .hi{background:#56606B}
.tx{flex:1;min-width:0}.pl{display:block;font-size:1.25rem;font-weight:700;line-height:1.6}.tier{display:flex;align-items:center;gap:8px}
.mk{width:12px;height:12px;border-radius:50%;display:inline-block}.tier.h{color:#A3161A}.tier.w{color:#56606B}
.why{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.chev{flex:0 0 24px;color:#56606B}
.map{width:100%;max-width:624px;height:auto;display:block;border:1px solid #DDEBF3}.cap{color:#56606B;margin:4px 0}
.status{min-height:26px;margin:8px 0;color:#0B4F6C}.status.e{color:#1B1F23;border-left:4px solid #A3161A;padding-left:8px}
footer{padding:24px 16px 32px;max-width:1280px;margin:0 auto}footer p{margin:0 0 4px}.sl{color:#56606B}
.lnk{display:inline-flex;align-items:center;min-height:48px;font-size:1.125rem}
.ids{font-size:.8125rem;color:#56606B;font-family:system-ui,sans-serif}
.bk{position:fixed;inset:0;background:rgba(27,31,35,.4);z-index:7}.sheet{position:fixed;left:0;right:0;bottom:0;max-height:90vh;
overflow:auto;background:#fff;border-radius:12px 12px 0 0;box-shadow:0 -4px 16px rgba(27,31,35,.16);z-index:8;padding:0 16px 24px;
animation:up .2s cubic-bezier(.2,0,0,1)}@keyframes up{from{transform:translateY(100%)}}
.sh{display:flex;align-items:center;justify-content:space-between;min-height:56px;position:sticky;top:0;background:#fff}
.sh h3{font-size:1.25rem;margin:0}.x{width:48px;height:48px;border:0;background:none;font-size:28px;cursor:pointer;color:#1B1F23}
.sheet ul{padding-left:20px}.sheet li{font-size:1.125rem;line-height:1.67;margin:0 0 8px}.note{color:#56606B}
.multi{position:relative}.multi summary{min-height:48px;display:flex;align-items:center;border:1px solid #56606B;border-radius:4px;
padding:0 12px;font-weight:700;cursor:pointer;width:280px}.multi div{position:absolute;z-index:6;background:#fff;border:1px solid #56606B;
max-height:400px;overflow:auto;width:320px;padding:4px 8px}.multi label{display:flex;gap:8px;align-items:center;min-height:48px}
.multi input{width:24px;height:24px}
@media (min-width:1024px){.bar{height:64px;padding:0 32px}main{display:grid;grid-template-columns:560px 624px;gap:32px;padding:0 32px}
.left{grid-column:1}.right{grid-column:2;grid-row:1/span 9;position:sticky;top:16px;align-self:start}
.tools{display:flex}.tools .btn{width:auto;margin:0}#share{display:none}
.sheet{left:auto;top:0;width:420px;max-height:none;border-radius:0;animation-name:dr}@keyframes dr{from{transform:translateX(100%)}}
.bk{background:none;pointer-events:none}}
@media (prefers-reduced-motion:reduce){.sheet{animation:none}}"""


JS = r"""(function(){var D=JSON.parse(document.getElementById('d').textContent),S=D.s,$=function(i){return document.getElementById(i)};
var NU=window.NADINET_UNIONS[D.lang],us0=$('u'),mf0=$('mf');if(us0){us0.innerHTML=NU.map(function(u){return '<option value="'+u[0]+'"'+(u[0]==D.slug?' selected':'')+'>'+u[1]+'</option>'}).join('')}
if(mf0){mf0.insertAdjacentHTML('afterbegin',NU.map(function(u){return '<label><input type="checkbox" value="'+u[0]+'"'+(u[0]==D.slug?' checked':'')+'>'+u[1]+'</label>'}).join(''))}
function dg(x){return String(x).replace(/[0-9]/g,function(c){return D.digits[+c]})}
function fmt(k,o){return S[k].replace(/\{(\w+)\}/g,function(_,a){return o[a]})}
function dd(iso){var p=iso.split('-');return Date.UTC(+p[0],+p[1]-1,+p[2])}
function nice(iso){var p=iso.split('-');return D.lang=='bn'?dg(+p[2])+' '+D.months[+p[1]-1]+' '+dg(p[0]):(+p[2])+' '+D.months[+p[1]-1].slice(0,3)+' '+p[0]}
function addDays(iso,n){var t=new Date(dd(iso)+n*864e5);return t.toISOString().slice(0,10)}
var q=new URLSearchParams(location.search),asof=q.get('asof');
if(!asof||!/^\d{4}-\d{2}-\d{2}$/.test(asof)){if(D.demo)asof=D.asof;else{var n=new Date(new Date().toLocaleString('en-US',{timeZone:'Asia/Dhaka'}));asof=n.getFullYear()+'-'+('0'+(n.getMonth()+1)).slice(-2)+'-'+('0'+n.getDate()).slice(-2)}}
var age=Math.round((dd(asof)-dd(D.pass))/864e5),st=age>28?'ex':age>24?'vs':age>14?'st':'ok',B=$('fb');
B.className='bn '+(st=='ok'?'':st=='st'?'st':'vs');B.hidden=st=='ok';
if(st=='st')B.textContent=fmt('stale.banner',{n:dg(age),date:nice(addDays(D.pass,Math.ceil((age+1)/12)*12))});
if(st=='vs')B.innerHTML='<b>'+fmt('verystale.banner',{n:dg(age)}).replace(/।|\./,'$&</b>');
if(st=='ex'){B.innerHTML='<b>'+fmt('expired.banner',{date:nice(addDays(D.pass,28))})+'</b>';document.body.classList.add('ex');
[].forEach.call(document.querySelectorAll('.tier span'),function(e){e.textContent=S['expired.tier']})}
document.documentElement.setAttribute('data-fresh',st);
function off(){var o=!navigator.onLine;$('ob').hidden=!o;if(o)$('ob').textContent=fmt('offline.banner',{date:nice(D.pass)})}
addEventListener('online',off);addEventListener('offline',off);off();
var us=$('u');if(us)us.onchange=function(){try{localStorage.union=us.value}catch(e){}location.href='/today/'+us.value+'/'+D.date+(D.lang=='en'?'/en':'')};
try{localStorage.union=D.slug;localStorage.lang=D.lang}catch(e){}
[].forEach.call(document.querySelectorAll('.lang a'),function(a){a.onclick=function(ev){ev.preventDefault();try{sessionStorage.y=scrollY}catch(e){}location.replace(a.href+location.search)}});
try{if(sessionStorage.y){scrollTo(0,+sessionStorage.y);sessionStorage.removeItem('y')}}catch(e){}
var sh=$('sheet'),bk=$('bk'),last=null;
function close(back){if(sh.hidden)return;sh.hidden=true;bk.hidden=true;[].forEach.call(document.querySelectorAll('.row'),function(r){r.setAttribute('aria-selected','false')});
[].forEach.call(document.querySelectorAll('.pin .ring'),function(r){r.setAttribute('opacity','0')});if(last)last.focus();if(back&&history.state&&history.state.sheet)history.back()}
function open(i,push){var p=D.places[i];if(!p)return;var r=document.querySelectorAll('.row')[i];last=r;r.setAttribute('aria-selected','true');
var pin=document.querySelector('.pin[data-n="'+p.n+'"] .ring');if(pin)pin.setAttribute('opacity','1');
var h='<div class="sh"><h3 id="st" tabindex="-1">'+p.place+'</h3><button class="x" id="sx" aria-label="'+S['sheet.close']+'">×</button></div>'+
'<p class="tier '+(p.hi?'h':'w')+'"><i class="mk '+(p.hi?'hi':'wa')+'"></i><span>'+(st=='ex'?S['expired.tier']:p.tier)+'</span></p>'+
'<h4>'+S['sheet.why']+'</h4><ul>'+p.why.map(function(w){return '<li>'+w+'</li>'}).join('')+'</ul>';
if(p.hi&&st!='ex')h+='<a class="btn pri" href="/dashboard?d='+D.date+'&seg='+p.id+'">'+S['sheet.draft']+'</a>';else h+='<p class="note">'+(st=='ex'?S['who.expired']:S['sheet.watchnote'])+'</p>';
h+='<h4>'+S['sheet.history']+'</h4>'+(p.sp?p.sp.svg+'<p>'+p.sp.text+'</p>':'<p>'+S['sheet.history.none']+'</p>')+'<p class="ids" lang="en">'+p.id+' · '+p.ll+' · pass '+D.pass_id+'</p>';
sh.innerHTML=h;sh.hidden=false;bk.hidden=false;$('sx').onclick=function(){close(true)};$('st').focus();
if(push){var u=new URL(location.href);u.searchParams.set('p',p.n);history.pushState({sheet:p.n},'',u)}}
[].forEach.call(document.querySelectorAll('.row'),function(r,i){r.onclick=function(){open(i,true)}});
bk.onclick=function(){close(true)};addEventListener('keydown',function(e){if(e.key=='Escape')close(true)});
addEventListener('popstate',function(e){if(e.state&&e.state.sheet)open(e.state.sheet-1,false);else close(false)});
var p0=+q.get('p');if(p0)open(p0-1,false);
function shareUrl(){return location.origin+'/today?u='+D.slug+'&d='+D.date+(D.lang=='en'?'&lang=en':'')}
function say(k,err){var s=$('ss');s.textContent=S[k];s.className='status'+(err?' e':'')}
function share(){if(!navigator.onLine){say('today.share.offline',1);return}var u=shareUrl();
if(navigator.share){navigator.share({title:document.title,url:u}).catch(function(){})}else copy(u)}
function copy(u){if(!navigator.onLine){say('today.share.offline',1);return}u=u||shareUrl();
(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){say('today.share.copied')},function(){prompt('',u)})}
function csv(){var rows=[['rank','stretch_id','place','tier','top_reason','reason_en','lat_lon','pass_date']].concat(D.places.map(function(p){
return [p.n,p.id,p.place,p.tier,p.why[0]||'',p.why_en[0]||'',p.ll,D.pass]}));
var t='﻿'+rows.map(function(r){return r.map(function(c){c=String(c);return /[",\n]/.test(c)?'"'+c.replace(/"/g,'""')+'"':c}).join(',')}).join('\r\n');
var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/csv;charset=utf-8'}));a.download='nadinet-'+D.slug+'-'+D.date+'.csv';
document.body.appendChild(a);a.click();a.remove()}
var sb=$('share'),sd=$('send');if(sb)sb.onclick=function(){sd.hidden=false;bk.hidden=false;$('sdx').focus()};
if(sd){$('sdx').onclick=function(){sd.hidden=true;bk.hidden=true;sb.focus()};$('sdl').onclick=share}
[].forEach.call(document.querySelectorAll('[data-a]'),function(b){b.onclick=function(){({csv:csv,copy:function(){copy()}})[b.getAttribute('data-a')]()}});
var mf=$('mf');if(mf)mf.onsubmit=function(e){e.preventDefault();var v=[].map.call(mf.querySelectorAll('input:checked'),function(i){return i.value});
if(v.length)location.href='/today?u='+v.join(',')+'&d='+D.date+(D.lang=='en'?'&lang=en':'')};
if('serviceWorker' in navigator)addEventListener('load',function(){navigator.serviceWorker.register('/today/sw.js',{scope:'/today/'}).catch(function(){})});
})();"""


def page(L: Lang, ctx: dict) -> str:
    s = L.s
    other = "en" if L.code == "bn" else "bn"
    base = f"/today/{ctx['slug']}/{ctx['date']}"
    places = ctx["places"]
    rows = []
    for p in places:
        cls = "hi" if p["hi"] else "wa"
        aria = f"{L.num(p['n'])}. {p['place']}. {p['tier']}. {p['why'][0] if p['why'] else ''}"
        rows.append(f'<li><button class="row" aria-selected="false" aria-label="{esc(aria)}"><span class="badge {cls}">{L.num(p["n"])}</span>'
                    f'<span class="tx"><span class="pl">{esc(p["place"])}</span><span class="tier {"h" if p["hi"] else "w"}">'
                    f'<i class="mk {cls}"></i><span>{esc(p["tier"])}</span></span><span class="why">{esc(p["why"][0] if p["why"] else "")}</span></span>'
                    f'<svg class="chev" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                    f'stroke-linecap="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg></button></li>')
    union_lbl = ctx["union_label"]
    if places:
        key = f'<p class="cap">{esc(s["place.km.key"])}</p>' if any(p.get("unv") for p in places) else ""
        listing = f'<h2>{esc(L.t("today.list.h2", n=len(places)))}</h2><ol class="rows">{"".join(rows)}</ol>{key}'
    else:
        listing = (f'<h2>{esc(s["today.empty.h"].format(union=ctx["union_short"]))}</h2><p>{esc(s["today.empty.body"])}</p>'
                   f'<a class="lnk" href="#u">{esc(s["today.empty.link"])}</a>')
    pdf = (f'<a class="btn sec" href="/print/brief/{ctx["slug"]}">{esc(s["today.share.pdf"])}</a>' if ctx["brief"] else "")
    pdf_sheet = (f'<a class="btn pri" href="/print/brief/{ctx["slug"]}">{esc(s["today.share.pdf"])}</a>' if ctx["brief"] else "")
    data = {"lang": L.code, "slug": ctx["slug"], "date": ctx["date"], "pass": ctx["date"], "pass_id": ctx["pass_id"],
            "asof": ctx["asof"], "demo": True, "digits": L.digits, "months": L.months,
            "s": {k: s[k] for k in ("stale.banner", "verystale.banner", "expired.banner", "expired.tier", "offline.banner",
                                    "sheet.close", "sheet.why", "sheet.draft", "sheet.watchnote", "sheet.history",
                                    "sheet.history.none", "who.expired", "today.share.offline", "today.share.copied")},
            "places": [{k: p[k] for k in ("n", "id", "place", "tier", "hi", "why", "why_en", "ll", "sp")} for p in places]}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    fresh = (f'{esc(L.t("fresh.pass", date=L.date(ctx["pass_date"])))}<br>'
             f'{esc(L.t("fresh.next", date=L.date(ctx["pass_date"] + dt.timedelta(days=12))))}')
    return f"""<!doctype html><html lang="{L.code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><title>{esc(s["app.name"])} · {esc(union_lbl)} · {ctx["date"]}</title>
<link rel="canonical" href="/today/{ctx["slug"]}/{ctx["date"]}{"/en" if L.code == "en" else ""}"><style>{CSS}</style></head><body>
<a class="skip" href="#main">{esc(s["nav.skip"])}</a>
<header class="bar"><span class="app">{esc(s["app.name"])}</span><div class="lang" role="radiogroup" aria-label="{esc(s["lang.label"])}">
<a role="radio" lang="bn" aria-checked="{str(L.code == "bn").lower()}" href="{base}">বাংলা</a><a role="radio" lang="en" aria-checked="{str(L.code == "en").lower()}" href="{base}/en">EN</a></div></header>
<p class="bn demo" role="status">{esc(L.t("demo.banner", date=L.date(ctx["pass_date"])))}{"<br>" + esc(s["draft.banner"]) if ctx["draft"] else ""}</p>
<p class="bn" id="fb" role="status" hidden></p><p class="bn off" id="ob" role="status" hidden></p>
<main id="main"><div class="left"><h1>{esc(s["today.h1"])}</h1>
<label class="vh" for="u">{esc(s["today.union.label"])}</label><select id="u"><option value="{ctx["slug"]}" selected>{esc(union_lbl)}</option></select>
<noscript><a class="lnk" href="/today/">{esc(s["today.other.unions"])}</a></noscript>
<p class="fresh">{fresh}</p>
<div class="tools">{pdf}<button class="btn sec" data-a="csv">{esc(s["today.share.csv"])}</button>
<button class="btn sec" data-a="copy">{esc(s["today.share.link"])}</button>
<details class="multi"><summary>{esc(s["today.other.unions"])} ▾</summary><div><form id="mf"><button class="btn pri">OK</button></form></div></details></div>
{listing}<a class="btn sec" href="/field-check/{ctx["slug"]}{"/en" if L.code == "en" else ""}">{esc(s["today.field"])}</a>
<p class="status" id="ss" role="status"></p><button class="btn pri" id="share">{esc(s["today.share"])}</button></div>
<div class="right"><h2>{esc(s["today.map.h2"])}</h2>{ctx["map"]}<p class="cap">{esc(s["today.map.caption"])}</p></div></main>
<footer><p><b>{esc(s["footer.notsafe"])}</b></p><p class="sl">{esc(s["footer.skill"])}</p><a class="lnk" href="/evidence">{esc(s["footer.evidence"])}</a></footer>
<div class="bk" id="bk" hidden></div><div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-labelledby="st" hidden></div>
<div class="sheet" id="send" role="dialog" aria-modal="true" hidden><div class="sh"><h3>{esc(s["today.share.title"])}</h3>
<button class="x" id="sdx" aria-label="{esc(s["sheet.close"])}">×</button></div>{pdf_sheet}<button class="btn sec" id="sdl">{esc(s["today.share.link"])}</button>
<button class="btn sec" data-a="csv">{esc(s["today.share.csv"])}</button></div>
<script id="d" type="application/json">{blob}</script><script src="/today/app.js?v={ctx["ver"]}" defer></script></body></html>"""


SW = """// NadiNet /today offline cache (stale-while-revalidate). Scope /today/.
const C='nadinet-today-v1';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
e.respondWith(caches.open(C).then(c=>c.match(r,{ignoreSearch:r.mode==='navigate'}).then(hit=>{
const net=fetch(r).then(res=>{if(res.ok)c.put(r,res.clone());return res}).catch(()=>hit||c.match('/today/offline'));
return hit||net})))});
"""

MULTI_JS = r"""(function(){var q=new URLSearchParams(location.search),U=(q.get('u')||'').split(',').filter(function(x){return /^[a-z0-9-]+$/.test(x)}),
d=q.get('d')||'',en=q.get('lang')=='en',M=document.getElementById('m'),T=JSON.parse(document.getElementById('t').textContent)[en?'en':'bn'];
document.documentElement.lang=en?'en':'bn';function e(s){return String(s).replace(/[&<>"]/g,function(c){return'&#'+c.charCodeAt(0)+';'})}
document.getElementById('h').textContent=T.h1;
if(!U.length||!/^\d{4}-\d{2}-\d{2}$/.test(d)){M.innerHTML='<p class="bn err" role="alert">'+e(T.err)+'</p>';return}
M.innerHTML='<p role="status">'+e(T.load)+'</p>'+U.map(function(){return'<div class="sk"><i></i><b></b></div>'}).join('');
var slow=setTimeout(function(){var p=document.createElement('p');p.className='bn st';p.setAttribute('role','status');p.textContent=T.slow;M.prepend(p)},8000);
Promise.all(U.map(function(u){return fetch('/today/'+u+'/'+d+'/data.json').then(function(r){if(!r.ok)throw r.status;return r.json()})})).then(function(all){
clearTimeout(slow);M.innerHTML=all.map(function(x){var L=en?x.en:x.bn;return'<h2>'+e(L.union)+'</h2>'+(L.places.length?'<ol class="rows">'+L.places.map(function(p){
return'<li><a class="row" href="/today/'+x.slug+'/'+d+(en?'/en':'')+'?p='+p.n+'"><span class="badge '+(p.hi?'hi':'wa')+'">'+e(p.nn)+'</span><span class="tx"><span class="pl">'+e(p.place)+
'</span><span class="tier '+(p.hi?'h':'w')+'">'+e(p.tier)+'</span><span class="why">'+e(p.why)+'</span></span></a></li>'}).join('')+'</ol>':'<p>'+e(L.empty)+'</p>')}).join('')},
function(){clearTimeout(slow);M.innerHTML='<p class="bn err" role="alert">'+e(T.err)+'</p><a class="btn sec" href="">'+e(T.retry)+'</a>'})})();"""


# ---- Screen C: field check (DESIGN_SPEC 2.3). One page per union for the pass on the printed brief. ----
FIELD_OUT = ROOT / "app" / "public" / "field-check"
FIELD_CSS = """.opt{display:flex;align-items:center;gap:12px;width:100%;min-height:56px;margin:0 0 12px;padding:0 16px;border:1px solid #56606B;
border-radius:4px;background:#fff;font:inherit;font-size:1.125rem;font-weight:700;color:#1B1F23;cursor:pointer;text-align:left}
.opt[aria-checked=true]{background:#DDEBF3;border:2px solid #0B4F6C}.opt .ck{margin-left:auto;visibility:hidden;color:#0B4F6C}
.opt[aria-checked=true] .ck{visibility:visible}textarea{width:100%;min-height:120px;font:inherit;border:1px solid #56606B;border-radius:4px;padding:8px}
.fs{display:block;color:#56606B}.fs.sv{color:#1B1F23;font-weight:700}label.lb{display:block;font-weight:700;margin:24px 0 8px}
table{border-collapse:collapse;width:100%;font-size:.9375rem}th,td{text-align:left;padding:8px;border-bottom:1px solid #DDEBF3;vertical-align:top}
.cnt{background:#DDEBF3}.sec.dang{color:#A3161A;border-color:#A3161A}.priv{color:#56606B;font-size:.9375rem}
@media (min-width:1024px){main.fc{display:block;max-width:880px}}"""

FIELD_JS = r"""(function(){var D=JSON.parse(document.getElementById('d').textContent),S=D.s,$=function(i){return document.getElementById(i)},K='nadinet.field.v1';
var ANS={eroding:S['field.eroding'],stable:S['field.stable'],not_reached:S['field.notreached']},ORD=['eroding','stable','not_reached'];
function e(s){return String(s).replace(/[&<>"]/g,function(c){return'&#'+c.charCodeAt(0)+';'})}
function fmt(k,o){return S[k].replace(/\{(\w+)\}/g,function(_,a){return o[a]})}
function dg(x){return String(x).replace(/[0-9]/g,function(c){return D.digits[+c]})}
function load(){try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(x){return[]}}
function dev(){try{var v=localStorage.getItem('nadinet.device');if(!v){v=rid();localStorage.setItem('nadinet.device',v)}return v}catch(x){return''}}
function rid(){if(window.crypto&&crypto.randomUUID)return crypto.randomUUID();var h='';for(var i=0;i<32;i++)h+=(Math.random()*16|0).toString(16);
return h.slice(0,8)+'-'+h.slice(8,12)+'-4'+h.slice(13,16)+'-a'+h.slice(17,20)+'-'+h.slice(20)}
function dhaka(){return new Date(Date.now()+216e5).toISOString().slice(0,19)+'+06:00'}
function say(k,err){var s=$('ss');s.textContent=S[k];s.className='status'+(err?' e':'')}
function render(){var all=load(),mine={};all.forEach(function(r){if(r.union==D.union&&r.pass_date==D.pass)mine[r.stretch_id]=r});
[].forEach.call(document.querySelectorAll('.row'),function(b,i){var p=D.places[i],r=mine[p.id],f=b.querySelector('.fs');
f.textContent=r?fmt('field.status.saved',{answer:ANS[r.answer]}):S['field.status.none'];f.className='fs'+(r?' sv':'')});
var n=all.length;$('cb').hidden=!n;$('cb2').hidden=!n;$('cb').textContent=fmt('field.unsent.local',{n:dg(n)});$('all').hidden=!n;
$('tb').innerHTML=all.slice().reverse().map(function(r){return'<tr><td>'+e(r.place||r.stretch_id)+'</td><td>'+e(ANS[r.answer]||r.answer)+'</td><td>'+e(r.note)+
'</td><td lang="en">'+e(r.saved_at.slice(0,16).replace('T',' '))+'</td></tr>'}).join('')}
var sh=$('sheet'),bk=$('bk'),last=null,cur=null;
function close(back){if(sh.hidden)return;sh.hidden=true;bk.hidden=true;if(last)last.focus();if(back&&history.state&&history.state.fc)history.back()}
function pick(i,focus){var os=sh.querySelectorAll('.opt');[].forEach.call(os,function(o,j){o.setAttribute('aria-checked',String(j==i));o.tabIndex=j==i?0:-1});
cur.a=ORD[i];$('fe').textContent='';$('fe').className='status';if(focus)os[i].focus();keep()}
function keep(){try{sessionStorage.setItem('fc.'+cur.id,JSON.stringify({a:cur.a,n:$('fn').value}))}catch(x){}}
function open(i,push){var p=D.places[i];if(!p)return;last=document.querySelectorAll('.row')[i];var dr={};try{dr=JSON.parse(sessionStorage.getItem('fc.'+p.id)||'{}')}catch(x){}
cur={id:p.id,place:p.place,a:dr.a||null};var sel=ORD.indexOf(cur.a);
sh.innerHTML='<div class="sh"><h3 id="st" tabindex="-1">'+e(p.place)+'</h3><button class="x" id="sx" aria-label="'+e(S['sheet.close'])+'">×</button></div>'+
'<p class="tier '+(p.hi?'h':'w')+'"><i class="mk '+(p.hi?'hi':'wa')+'"></i><span>'+e(p.tier)+'</span></p><p id="fq"><b>'+e(S['field.q'])+'</b></p>'+
'<div role="radiogroup" aria-labelledby="fq" id="rg">'+ORD.map(function(a,j){return'<button type="button" class="opt" role="radio" aria-checked="'+(j==sel)+
'" tabindex="'+((sel<0?j==0:j==sel)?0:-1)+'">'+e(ANS[a])+'<span class="ck" aria-hidden="true">✓</span></button>'}).join('')+'</div>'+
'<label class="lb" for="fn">'+e(S['field.note'])+'</label><textarea id="fn" maxlength="200"></textarea>'+
'<p class="status" id="fe" role="alert"></p><button class="btn pri" id="fsb">'+e(S['field.submit'])+'</button>';
$('fn').value=dr.n||'';$('fn').oninput=keep;
[].forEach.call(sh.querySelectorAll('.opt'),function(o,j){o.onclick=function(){pick(j,false)};o.onkeydown=function(ev){var k=ev.key,
d=k=='ArrowDown'||k=='ArrowRight'?1:k=='ArrowUp'||k=='ArrowLeft'?-1:0;if(d){ev.preventDefault();pick((j+d+3)%3,true)}else if(k==' '){ev.preventDefault();pick(j,false)}}});
$('fsb').onclick=submit;$('sx').onclick=function(){close(true)};sh.hidden=false;bk.hidden=false;$('st').focus();
if(push)history.pushState({fc:p.id},'')}
function submit(){var fe=$('fe');if(!cur.a){fe.textContent=S['field.pick'];fe.className='status e';
var o=sh.querySelector('.opt[tabindex="0"]');if(o)o.focus();return}
var b=$('fsb');b.textContent=S['field.saving'];b.disabled=true;
var rec={id:rid(),stretch_id:cur.id,union:D.union,pass_date:D.pass,place:cur.place,answer:cur.a,note:$('fn').value.slice(0,200),
saved_at:dhaka(),device:dev(),role:(function(){try{return localStorage.getItem('nadinet.role')||''}catch(x){return''}})()};
setTimeout(function(){try{var all=load();all.push(rec);localStorage.setItem(K,JSON.stringify(all))}catch(x){b.textContent=S['field.submit'];b.disabled=false;
fe.textContent=S['field.storage'];fe.className='status e';return}try{sessionStorage.removeItem('fc.'+cur.id)}catch(x){}close(true);render();say('field.saved.local')},150)}
[].forEach.call(document.querySelectorAll('.row'),function(r,i){r.onclick=function(){open(i,true)}});
bk.onclick=function(){close(true)};addEventListener('keydown',function(ev){if(ev.key=='Escape')close(true)});
addEventListener('popstate',function(){close(false)});
function csv(){var cols=['id','stretch_id','union','pass_date','place','answer','note','saved_at','device','role'],all=load();
var t='﻿'+[cols].concat(all.map(function(r){return cols.map(function(c){return r[c]==null?'':r[c]})})).map(function(r){return r.map(function(c){c=String(c);
return /[",\r\n]/.test(c)?'"'+c.replace(/"/g,'""')+'"':c}).join(',')}).join('\r\n');
var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/csv;charset=utf-8'}));a.download='nadinet-field-reports-'+dhaka().slice(0,10)+'.csv';
document.body.appendChild(a);a.click();a.remove()}
$('csv').onclick=csv;$('cb2').onclick=csv;$('clr').onclick=function(){if(confirm(S['field.clear.confirm'])){try{localStorage.removeItem(K)}catch(x){}render()}};
[].forEach.call(document.querySelectorAll('.lang a'),function(a){a.onclick=function(ev){ev.preventDefault();location.replace(a.href)}});
render();if('serviceWorker' in navigator)addEventListener('load',function(){navigator.serviceWorker.register('/field-check/sw.js',{scope:'/field-check/'}).catch(function(){})});
})();"""

FIELD_KEYS = ("sheet.close", "field.q", "field.eroding", "field.stable", "field.notreached", "field.note", "field.submit", "field.saving",
              "field.saved.local", "field.status.none", "field.status.saved", "field.pick", "field.storage", "field.unsent.local",
              "field.clear.confirm")


def field_page(L: Lang, ctx: dict) -> str:
    s = L.s
    base = f"/field-check/{ctx['slug']}"
    rows = []
    for p in ctx["places"]:
        cls = "hi" if p["hi"] else "wa"
        rows.append(f'<li><button class="row" aria-label="{esc(L.num(p["n"]))}. {esc(p["place"])}. {esc(p["tier"])}"><span class="badge {cls}">{L.num(p["n"])}</span>'
                    f'<span class="tx"><span class="pl">{esc(p["place"])}</span><span class="tier {"h" if p["hi"] else "w"}"><i class="mk {cls}"></i>'
                    f'<span>{esc(p["tier"])}</span></span><span class="fs">{esc(s["field.status.none"])}</span></span>'
                    f'<svg class="chev" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                    f'stroke-linecap="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg></button></li>')
    key = f'<p class="cap">{esc(s["place.km.key"])}</p>' if any(p.get("unv") for p in ctx["places"]) else ""
    listing = (f'<h2>{esc(L.t("field.list.h2", n=len(rows)))}</h2><ol class="rows">{"".join(rows)}</ol>{key}' if rows
               else f'<p>{esc(s["field.empty"])}</p>')
    data = {"lang": L.code, "slug": ctx["slug"], "union": ctx["union"], "pass": ctx["date"], "digits": L.digits,
            "s": {k: s[k] for k in FIELD_KEYS},
            "places": [{k: p[k] for k in ("n", "id", "place", "tier", "hi")} for p in ctx["places"]]}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    today = f"/today/{ctx['slug']}/{ctx['date']}{'/en' if L.code == 'en' else ''}"
    return f"""<!doctype html><html lang="{L.code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="robots" content="noindex"><title>{esc(s["field.title"])} · {esc(ctx["union_label"])}</title>
<style>{CSS}{FIELD_CSS}</style></head><body><a class="skip" href="#main">{esc(s["nav.skip"])}</a>
<header class="bar"><a class="lnk" href="{today}">← {esc(s["nav.back"])}</a><div class="lang" role="radiogroup" aria-label="{esc(s["lang.label"])}">
<a role="radio" lang="bn" aria-checked="{str(L.code == "bn").lower()}" href="{base}">বাংলা</a><a role="radio" lang="en" aria-checked="{str(L.code == "en").lower()}" href="{base}/en">EN</a></div></header>
<p class="bn demo" role="status">{esc(L.t("demo.banner", date=L.date(ctx["pass_date"])))}{"<br>" + esc(s["draft.banner"]) if ctx["draft"] else ""}</p>
<main id="main" class="fc"><h1>{esc(s["field.h1"].format(union=ctx["union_short"]))}</h1><p>{esc(s["field.intro"])}</p>
<p class="priv">{esc(s["field.privacy"])}</p>
<p class="bn cnt" id="cb" role="status" hidden></p><button class="btn sec" id="cb2" hidden>{esc(s["field.csv"])}</button>
<p class="note">{esc(s["field.nosync"])}</p>
{listing}<p class="status" id="ss" role="status"></p>
<section id="all" hidden><h2>{esc(s["field.all.h2"])}</h2><div style="overflow-x:auto"><table><thead><tr><th>{esc(s["field.col.place"])}</th>
<th>{esc(s["field.col.answer"])}</th><th>{esc(s["field.col.note"])}</th><th>{esc(s["field.col.time"])}</th></tr></thead><tbody id="tb"></tbody></table></div>
<button class="btn pri" id="csv">{esc(s["field.csv"])}</button><button class="btn sec dang" id="clr">{esc(s["field.clear"])}</button></section></main>
<footer><p><b>{esc(s["footer.notsafe"])}</b></p></footer>
<div class="bk" id="bk" hidden></div><div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-labelledby="st" hidden></div>
<script id="d" type="application/json">{blob}</script><script src="/field-check/fc.js?v={ctx["ver"]}" defer></script></body></html>"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dates", nargs="*", default=DEMO_DATES)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--field-out", default=None, help="default: field-check/ next to --out")
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    fout = Path(a.field_out) if a.field_out else out.parent / FIELD_OUT.name
    if fout.exists():
        shutil.rmtree(fout)
    fout.mkdir(parents=True)
    langs = {c: Lang(c) for c in ("bn", "en")}
    reach = gb.load(gb.APP_DATA / "reach.json")
    pn = gb.load(gb.PLACES)["segments"]
    by_id = {s["segment_id"]: s for s in pn}
    admin = gb.load(gb.ADMIN_BN)
    codes = gb.load(gb.UNIONS)
    seg_union = {s["segment_id"]: s["union"] for s in pn}
    upz_of = {s["union"]: s["upazila"] for s in pn}
    brief_idx = gb.load(gb.OUT / "index.json") if (gb.OUT / "index.json").exists() else {}
    banks = {}

    def bank_year(y):
        if y not in banks:
            f = gb.APP_DATA / "banks" / f"{y}.json"
            banks[y] = gb.load(f) if f.exists() else None
        return banks[y]

    sizes = []
    ver = hashlib.sha1(JS.encode()).hexdigest()[:8]
    # Screen C lists the places on the printed brief, so it uses the brief's pass (the newest pass if no brief).
    field_date = brief_idx.get("pass_date") if brief_idx.get("pass_date") in a.dates else max(a.dates)
    fver = hashlib.sha1(FIELD_JS.encode()).hexdigest()[:8]
    n_field = 0
    union_lists = {c: sorted(({"slug": u["slug"], "union": u["union"], "label": union_label(L, admin, u["union"], upz_of[u["union"]]),
                               "upz": upz_of[u["union"]]} for u in codes), key=lambda u: (u["upz"], u["label"]))
                   for c, L in langs.items()}
    for date in a.dates:
        d = dt.date.fromisoformat(date)
        pred = gb.load(gb.APP_DATA / "predictions" / f"{date}.json")
        listed = sorted((r for r in pred if r["tier"] in gb.LISTED_TIERS), key=lambda r: r["rank"])
        by = bank_year(d.year)
        pass_id = next(p for p in by["passes"] if p.startswith(d.strftime("%Y%m%d")))
        pos = dict(zip(by["transects"], by["pos"][by["passes"].index(pass_id)]))
        # 12-month series per transect (this year's and last year's passes up to the date)
        series: dict[str, list] = {}
        for y in (d.year - 1, d.year):
            b = bank_year(y)
            if not b:
                continue
            for j, pid in enumerate(b["passes"]):
                pd_ = dt.date(int(pid[:4]), int(pid[4:6]), int(pid[6:8]))
                if d - dt.timedelta(days=365) <= pd_ <= d:
                    for t, v in zip(b["transects"], b["pos"][j]):
                        if v is not None:
                            series.setdefault(t, []).append((pd_.isoformat(), v))
        for u in codes:
            name, slug = u["union"], u["slug"]
            segs = [s for s in pn if s["union"] == name]
            rows = [r for r in listed if seg_union.get(r["id"]) == name]
            slim = {}
            for code, L in langs.items():
                places = []
                for k, r in enumerate(rows, 1):
                    s = by_id[r["id"]]
                    bank = L.s[f"bank.{s['bank']}"]
                    place = (L.t("place.village", village=s["village_name"], bank=bank) if s["verification_status"] == "VERIFIED"
                             and s.get("village_name") else L.s["place.km"].format(union=union_short(L, admin, name),
                                                                                    km=L.num(f"{s['km']:.1f}"), bank=bank))
                    hi = r["tier"] == "warning_eligible"
                    sp = spark(series.get(r["id"], []))
                    if sp:
                        ch = sp.pop("change_m")
                        sp["text"] = L.t("sheet.history.retreat" if ch >= 0 else "sheet.history.advance", n=abs(ch))
                    t = by_id[r["id"]]
                    places.append({"n": k, "id": r["id"], "place": place, "hi": hi,
                                   "unv": not (s["verification_status"] == "VERIFIED" and s.get("village_name")),
                                   "tier": L.s["tier.high"] if hi else L.s["tier.watch"],
                                   "why": [L.reason(x) for x in r.get("reasons") or []], "why_en": list(r.get("reasons") or []),
                                   "ll": f"{t['lat']:.4f} N, {t['lon']:.4f} E", "sp": sp})
                ctx = {"slug": slug, "date": date, "pass_date": d, "pass_id": pass_id,
                       "asof": (d + dt.timedelta(days=2)).isoformat(), "places": places,
                       "union_label": union_label(L, admin, name, upz_of[name]), "union_short": union_short(L, admin, name),
                       "unions": union_lists[code], "map": screen_map(L, reach, pos, segs, places),
                       "brief": brief_idx.get("pass_date") == date,
                       "draft": L.d["_meta"]["status"] != "REVIEWED", "ver": ver}
                html_ = page(L, ctx)
                if date == field_date:
                    fctx = {**ctx, "union": name, "ver": fver}
                    ff = fout / slug / ("en" if code == "en" else "") / "index.html"
                    ff.parent.mkdir(parents=True, exist_ok=True)
                    ff.write_text(field_page(L, fctx), encoding="utf-8")
                    n_field += 1
                f = out / slug / date / ("en" if code == "en" else "") / "index.html"
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(html_, encoding="utf-8")
                sizes.append(len(gzip.compress(html_.encode())))
                slim[code] = {"union": ctx["union_label"], "empty": L.s["today.empty.h"].format(union=ctx["union_short"]),
                              "places": [{"n": p["n"], "nn": L.num(p["n"]), "place": p["place"], "tier": p["tier"], "hi": p["hi"],
                                          "why": p["why"][0] if p["why"] else ""} for p in places]}
            (out / slug / date / "data.json").write_text(json.dumps({"slug": slug, "date": date, **slim}, ensure_ascii=False,
                                                                    separators=(",", ":")), encoding="utf-8")
    newest = max(a.dates)
    for u in codes:
        for sub in ("", "en"):
            src = out / u["slug"] / newest / sub / "index.html"
            dst = out / u["slug"] / sub / "index.html"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
    # picker, multi shell, offline fallback, service worker
    bn, en = langs["bn"], langs["en"]
    links = "".join(f'<li><a class="lnk" href="/today/{u["slug"]}/{newest}">{esc(u["label"])}</a></li>' for u in union_lists["bn"])
    picker = (f'<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
              f'<title>{esc(bn.s["app.name"])}</title><style>{CSS}</style></head><body><header class="bar"><span class="app">{esc(bn.s["app.name"])}'
              f'</span></header><main><div class="left"><h1>{esc(bn.s["today.union.label"])}</h1><ul style="list-style:none;padding:0">{links}</ul>'
              f'</div></main><script>try{{if(localStorage.union)location.replace("/today/"+localStorage.union+"/{newest}"+(localStorage.lang=="en"?"/en":""))}}catch(e){{}}'
              f'</script></body></html>')
    (out / "index.html").write_text(picker, encoding="utf-8")
    t = {c: {"h1": L.s["today.h1"], "load": L.s["loading"], "slow": L.s["slow"], "err": L.s["error.list"], "retry": L.s["retry"]}
         for c, L in langs.items()}
    multi = (f'<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             f'<title>{esc(bn.s["app.name"])}</title><style>{CSS}.sk{{display:flex;gap:12px;padding:12px 0}}.sk i{{width:32px;height:32px;'
             f'border-radius:50%;background:#DDEBF3}}.sk b{{width:200px;height:16px;background:#DDEBF3;margin-top:8px}}a.row{{text-decoration:none}}'
             f'</style></head><body><header class="bar"><span class="app">{esc(bn.s["app.name"])}</span></header><main><div class="left">'
             f'<h1 id="h"></h1><div id="m"></div></div></main><script id="t" type="application/json">{json.dumps(t, ensure_ascii=False)}</script>'
             f'<script>{MULTI_JS}</script></body></html>')
    (out / "multi").mkdir()
    (out / "multi" / "index.html").write_text(multi, encoding="utf-8")
    (out / "sw.js").write_text(SW, encoding="utf-8")
    nu = {c: [[u["slug"], u["label"]] for u in union_lists[c]] for c in langs}
    (out / "app.js").write_text("window.NADINET_UNIONS=" + json.dumps(nu, ensure_ascii=False, separators=(",", ":")) + ";\n" + JS,
                                encoding="utf-8")
    flinks = "".join(f'<li><a class="lnk" href="/field-check/{u["slug"]}">{esc(u["label"])}</a></li>' for u in union_lists["bn"])
    (fout / "index.html").write_text(
        f'<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="robots" content="noindex"><title>{esc(bn.s["field.title"])}</title><style>{CSS}</style></head><body><header class="bar">'
        f'<span class="app">{esc(bn.s["field.title"])}</span></header><main><div class="left"><h1>{esc(bn.s["field.pick.union"])}</h1>'
        f'<ul style="list-style:none;padding:0">{flinks}</ul></div></main></body></html>', encoding="utf-8")
    (fout / "fc.js").write_text(FIELD_JS, encoding="utf-8")
    (fout / "sw.js").write_text(SW.replace("/today", "/field-check").replace("nadinet-today-v1", "nadinet-field-v1"), encoding="utf-8")
    n_pages = len(sizes)
    print(f"/today: {n_pages} pages ({len(codes)} unions x {len(a.dates)} passes x 2 languages); "
          f"gzipped HTML median {sorted(sizes)[n_pages // 2] / 1024:.1f} KB, max {max(sizes) / 1024:.1f} KB")
    print(f"/field-check: {n_field} pages for the {field_date} pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
