"""Original, accessible teaching graphics using only public game-state fields."""
from __future__ import annotations
from html import escape
from base64 import b64encode
from pathlib import Path

COLORS={"nyakuza":"#176984","sheriff":"#85521F","peanuts":"#325E85"}
PALE={"nyakuza":"#E5F3F6","sheriff":"#F8F0DE","peanuts":"#E9F1F9"}
DIAGRAMS={
 "nyakuza":[
   ("1","秘密竞价","选择投入金币","0 / 3 / 5（按余额）"),
   ("2","揭晓排名","第一名付出价；第二名保留金币","3 艘 / 2 艘"),
   ("3","连接资源","船只依次覆盖资源与岸位","资源 → 岸位"),
   ("4","建设摊位","满足资源组并支付建摊成本","摊位 +1"),
 ],
 "sheriff":[
   ("1","商人装袋","选择一组货物","3 张货牌"),
   ("2","申报货物","申报总数与一种合法品类","例如：3份苹果"),
   ("3","警长决定","不开袋放行，或开袋查验","放行 / 查验"),
   ("4","结算金币","按真实货物和申报计算罚金","金币 ↔ 货物"),
 ],
 "peanuts":[
   ("1","准备手牌","首轮及手牌用尽时补至三张","1 · 4 · 5"),
   ("2","轮流表演","每人打出一张数字牌","2 → 4 → 5"),
   ("3","比较点数","最高者胜；同点后出者胜","5 获胜"),
   ("4","结算与补牌","赢家加才艺分；其他人领金币","+5 分 / 金币"),
 ],
}
PRODUCT_ICONS={"nyakuza":("金币","船只","渔获","摊位"),"sheriff":("货袋","申报","查验","集市"),"peanuts":("手牌","舞台","才艺分","金币")}
STYLE="""
<style>
.dba-graphic{font-family:system-ui,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
 color:#17334B;background:white;border:1px solid #D6E3E9;border-radius:15px;padding:18px;margin:8px 0 16px}
.dba-head{font-weight:750;font-size:16px;letter-spacing:.03em;margin-bottom:12px}
.dba-flow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.dba-card{background:var(--pale);border:1px solid #DCE5E8;border-radius:12px;padding:12px;min-width:0;min-height:130px}
.dba-num{font-size:12px;background:var(--accent);color:white;border-radius:100px;padding:3px 9px;display:inline-block;font-weight:700}
.dba-label{font-size:16px;font-weight:700;margin:8px 0 4px}
.dba-desc{font-size:13px;line-height:1.55;color:#354A5A}
.dba-symbol{background:white;color:var(--accent);font-size:14px;font-weight:700;padding:8px;border-radius:7px;margin-top:10px;border:1px solid #E3E8EC;text-align:center}
.dba-board{display:grid;gap:9px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr))}
.dba-board-row{border:1px solid #D6E3E9;background:var(--pale);border-radius:10px;padding:12px;min-width:0}
.dba-board-title{font-size:13px;font-weight:650;letter-spacing:.04em;color:var(--accent);margin-bottom:8px}
.dba-tiles{display:flex;gap:5px;flex-wrap:wrap;align-items:center}
.dba-tile{border:1px solid #AFC4D0;background:white;color:#17334B;display:inline-block;font-size:13px;border-radius:7px;padding:7px 8px;font-weight:650;line-height:1.5}
.dba-tile.used{background:#D7E7DF;border-color:#A4C3AF;color:#214C33}
.dba-tile.hidden{background:#E7EBF0;color:#4B5C6A;border-style:dashed}
.dba-bar{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.dba-chip{padding:8px 12px;background:var(--pale);border:1px solid #CBD9E2;border-radius:20px;font-weight:700;font-size:14px}
.dba-logo{height:150px;display:flex;justify-content:center;align-items:center;background:#fff;border:1px solid #D6E3E9;border-radius:14px;margin:8px 0 18px;padding:12px}.dba-logo img{max-height:126px;max-width:350px;width:100%;height:100%;object-fit:contain}
.dba-note{font-size:12px;color:#526575;margin-top:10px}
@media(max-width:700px){.dba-flow{grid-template-columns:repeat(2,minmax(0,1fr))}.dba-graphic{padding:12px}.dba-card{min-height:120px}}
@media(max-width:360px){.dba-flow{grid-template-columns:1fr}.dba-board{grid-template-columns:1fr}}
</style>
"""

def _outer(game,body,title):
    return STYLE+f'<section class="dba-graphic" aria-label="{escape(title,quote=True)}" style="--accent:{COLORS[game]};--pale:{PALE[game]}"><div class="dba-head">{escape(title)}</div>{body}</section>'

def logo(game,title):
    path=Path(__file__).resolve().parent/"assets"/"logos"/f"{game}.png"
    if not path.is_file():
        return ""
    data=b64encode(path.read_bytes()).decode("ascii")
    return STYLE+f'<div class="dba-logo"><img alt="{escape(title,quote=True)} 游戏标识" src="data:image/png;base64,{data}"></div>'

def product(game):
    body='<div class="dba-bar">' + ''.join(
        f'<span class="dba-chip">{escape(x)}</span>' for x in PRODUCT_ICONS[game])+'</div>'
    return _outer(game,body,"游戏要素示意")

def rules(game):
    cards=[]
    for num,title,description,symbol in DIAGRAMS[game]:
        cards.append(f'<div class="dba-card"><span class="dba-num">{num}</span><div class="dba-label">{escape(title)}</div><div class="dba-desc">{escape(description)}</div><div class="dba-symbol">{escape(symbol)}</div></div>')
    return _outer(game,'<div class="dba-flow">'+''.join(cards)+'</div><p class="dba-note">从左至右阅读；示意仅说明当前教学机制，不是原版组件图。</p>',"一轮操作 · 图解")

def _tile(text):
    style=" used" if any(x in text for x in ("已用","已建","己方船")) else " hidden" if any(x in text for x in ("未知","未公开","等待出牌")) else ""
    return f'<span class="dba-tile{style}">{escape(text)}</span>'

def board(game,public):
    rows=[]
    for row in public.get("board",[]):
        if isinstance(row,dict) and len(row)>=2:
            vals=list(row.values())
            label=str(vals[0]);content=" · ".join(str(x) for x in vals[1:])
        else:
            label="公开信息";content=str(row)
        pieces=content.split(" → ") if game=="nyakuza" else [content]
        tiles='<div class="dba-tiles">'+'<span aria-hidden="true">→</span>'.join(_tile(part) for part in pieces)+'</div>'
        rows.append(f'<div class="dba-board-row"><div class="dba-board-title">{escape(label)}</div>{tiles}</div>')
    body='<div class="dba-board">'+''.join(rows)+'</div>'
    return _outer(game,body,"公开试玩面板 · 当前状态")

def annotated_concept(path, callouts, alt):
    """HTML labels remain legible on desktop and mobile; underlying photo is unmodified."""
    data=b64encode(path.read_bytes()).decode("ascii")
    badges=[]
    legend=[]
    for i,callout in enumerate(callouts):
        letter=chr(65+i)
        label=escape(str(callout["label"]))
        x,y=float(callout["x"]),float(callout["y"])
        if not (0 <= x <= 100 and 0 <= y <= 100):
            raise ValueError("callout outside image")
        badges.append(f'<span class="dba-photo-badge" style="left:{x}%;top:{y}%" aria-hidden="true">{letter}<span class="dba-photo-badge-label"> {label}</span></span>')
        legend.append(f'<span><b>{letter}</b> {label}</span>')
    legend_html="".join(legend)
    badges_html="".join(badges)
    return f"""
    <style>
    .dba-photo-wrap{{position:relative;border-radius:12px;overflow:hidden;border:1px solid #d9e0e7;background:#fbf5ef}}
    .dba-photo-wrap img{{width:100%;height:auto;display:block}}
    .dba-photo-badge{{position:absolute;transform:translate(-50%,-50%);color:#17334b;background:#ffffffed;border:1.5px solid #17334b;border-radius:6px;padding:4px 7px;box-shadow:0 2px 5px #0003;font:700 clamp(11px,1.6vw,16px)/1.2 system-ui,sans-serif;white-space:nowrap}}
    .dba-photo-legend{{display:flex;gap:6px 16px;flex-wrap:wrap;font:500 14px/1.5 system-ui,sans-serif;color:#17334b;background:#fff;border:1px solid #d9e0e7;padding:10px 12px;margin-top:6px;border-radius:9px}}
    @media(max-width:580px){{.dba-photo-badge-label{{display:none}}}}
    </style>
    <div class="dba-photo-wrap"><img src="data:image/jpeg;base64,{data}" alt="{escape(alt,quote=True)}">{badges_html}</div>
    <div class="dba-photo-legend" aria-label="道具名称">{legend_html}</div>
    """
