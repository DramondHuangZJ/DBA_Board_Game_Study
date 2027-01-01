"""Nyakuza: original Chinese, deterministic six-turn teaching adaptation.

Game-rule facts paraphrased from CMON's public rules.  No copyrighted
illustrations, official board layout, or reproduced rulebook text are included.
This is an introductory task, not the retail game's competitive simulation.
"""
from copy import deepcopy

RULEBOOK = "https://www.cmon.com/wp-content/uploads/2024/09/NYA-rulebook-20-Digital.pdf"
PRODUCT = "https://www.cmon.com/products/nyakuza/"
GAME = {
    "id": "nyakuza",
    "title": "Nyakuza｜海湾猫家族",
    "country_code": "JP",
    "subtitle": "以小判金币竞投船只，在海湾经营摊位",
    "intro": (
        "在虚构的 Oki-Yo 海湾，不同猫家族竞争渔业经营权。"
        "你要利用小判金币（Kōban）竞投派船的机会，连接海上的资源和岸边的位置，"
        "逐步开设海鲜摊位。游戏考验的是竞价、空间规划和资源管理。"
        "原版支持2–4人，参考时间约45分钟。"
    ),
    "rules": [
        {"id": "NY1", "title": "竞价派船",
         "body": "每轮补入资源后，玩家秘密出价并同时揭晓。正数出价的第一名把出价交到码头，获得3艘船。第二名保留出价金币，获得2艘船；其他正数出价者保留金币并获得1艘船。并列按持有护符的玩家起顺时针确定名次。",
         "reference": RULEBOOK + "#page=2"},
        {"id": "NY2", "title": "保留现金",
         "body": "选择出价0意味着这一轮不获得竞价船只，却能领取码头积存的金币。多个零出价者平分这笔钱，分不尽的部分留在码头。金币在后续竞价和建摊时还会用到。",
         "reference": RULEBOOK + "#page=2"},
        {"id": "NY3", "title": "连接船队",
         "body": "船可以停在未被占用且已有资源牌的资源格；也可以停在与己方船只相邻的空海域或空岸位。相邻的己方船形成连通的船队。已被其他船占用的格不能再放船。",
         "reference": RULEBOOK + "#page=2"},
        {"id": "NY4", "title": "建立摊位",
         "body": "连通船队若覆盖未使用的浮木、鲑鱼和金枪鱼、章鱼和鱿鱼，或两块蜘蛛蟹资源中的一组，再占有同组空岸位，就必须立刻建摊。每消耗一块资源付一枚金币；资源只能用于建摊一次，但船只仍属于连通船队。资金不足时应另寻合法落船位置。",
         "reference": RULEBOOK + "#page=3"},
        {"id": "NY5", "title": "达成目标",
         "body": "建完自己的普通摊位后，可以按相同条件建大市场摊位，最先完成者立即获胜。原版如耗尽资源则再进行最后一轮；未有人建成大市场时，以普通摊位数比较，仍相同则比较剩余金币。",
         "reference": RULEBOOK + "#page=3"},
    ],
    "scope": (
        "六轮教学练习：每轮选择出价，系统按规则计算船只与码头金币，"
        "沿一条预设的简化资源路线代为落船并判定建摊。"
        "对手采用预设竞价策略；其地图和建设过程省略。"
        "示意资源提前摆好，路线不体现原版的地图争夺或随机资源抽取。"
        "第6轮结束后只显示个人累计结果，不判定原版胜负。"
    ),
    "questions": [
        {"prompt": "三名玩家分别出价1、4、5枚金币，且你出价4枚。仅考虑此次竞价，你获得几艘船，支出多少金币？",
         "options": ["3艘，4枚", "2艘，0枚", "1艘，4枚", "2艘，4枚"], "answer": 1},
        {"prompt": "亮出出价前码头已有2枚金币。三人分别出价0、0、5枚。竞价结束后，两名零出价者各获得多少，码头留下多少？",
         "options": ["各3枚，留1枚", "各2枚，留3枚", "各5枚，留0枚", "各4枚，留0枚"], "answer": 0},
        {"prompt": "你的船队与某空海格不相邻。另有一块无人占用的鲑鱼资源格，以及一块被另一玩家占用的岸格。哪一格允许你直接放船？",
         "options": ["另一玩家的岸格", "不相邻的空海格", "无人占用的鲑鱼资源格", "无人占用且不相邻的空岸位"], "answer": 2},
        {"prompt": "同一连通船队占有两块尚未用于建摊的蜘蛛蟹资源和一处空岸位。你有足够金币。完成建摊需付几枚金币？",
         "options": ["1枚", "2枚", "3枚", "4枚"], "answer": 1},
        {"prompt": "甲已建完自己的普通摊位，乙仍缺一个普通摊位。甲随后满足条件建成大市场摊位，乙手中金币比甲更多。按原版正常结束规则谁获胜？",
         "options": ["乙，金币较多", "两人共同获胜", "甲，率先建成大市场摊位", "需再进行一轮才能结束"], "answer": 2},
    ],
    "sources": [PRODUCT, RULEBOOK],
}

# Resource route, grouped to make the four legal resource combinations explicit.
# It is designed for the teaching adaptation, not copied from the retail board.
_ROUTE = (
    ("浮木", "空岸位"),
    ("鲑鱼", "金枪鱼", "空岸位"),
    ("章鱼", "鱿鱼", "空岸位"),
    ("蜘蛛蟹", "蜘蛛蟹", "空岸位"),
    ("浮木", "空岸位"),
    ("鲑鱼", "金枪鱼", "空岸位"),
    ("章鱼", "鱿鱼", "空岸位"),
)
_PATH = tuple((segment, resource) for segment, row in enumerate(_ROUTE) for resource in row)
# Both other players act from a limited private budget.  Scripted base bids
# are capped at their available cash.  Ties follow the amulet, starting at A.
_OPPONENT_BIDS = ((2, 4), (4, 2), (1, 3), (3, 2), (1, 4), (3, 1))
_NAMES = ("你", "家族甲", "家族乙")
_TURNS = 6


def new_state():
    return {
        "round": 0,
        "banks": [16, 16, 16],
        "wharf": 0,
        "amulet": 1,
        "cursor": 0,
        "stalls": 0,
        "spent_build": 0,
        "patrol": 0,
        "last": "",
    }


def _choices(state):
    cash = state["banks"][0]
    return list(dict.fromkeys((0, min(3, cash), min(5, cash))))


def _position_text(state):
    cursor = state["cursor"]
    offset = 0
    rows = []
    for index, names in enumerate(_ROUTE[:6]):
        cells = []
        for name in names:
            if offset < cursor:
                if name == "空岸位":
                    cells.append("摊位已建")
                elif index < state["stalls"]:
                    cells.append(f"{name}（已用）")
                else:
                    cells.append(f"{name}（己方船）")
            else:
                cells.append(name)
            offset += 1
        rows.append({"路线": f"区段{index + 1}", "资源与岸位": " → ".join(cells)})
    return rows


def view(state):
    done = state["round"] >= _TURNS
    next_cell = _PATH[state["cursor"]][1] if state["cursor"] < len(_PATH) else "无"
    desc = (
        "请选择秘密出价。系统随后同时揭晓其他家族的竞价，结算船只和金币，并沿示意路线自动布置船只。"
        if not done else "六轮练习结束。以下记录你的累计成果，不代表完整原版桌游的胜负。"
    )
    return {
        "description": desc,
        "metrics": {
            "手中金币": state["banks"][0],
            "码头金币": state["wharf"],
            "本人船只": state["cursor"] + state["patrol"],
            "已建普通摊位": state["stalls"],
            "额外水域船只": state["patrol"],
            "下一个路线位置": next_cell if not done else "练习结束",
        },
        "board": _position_text(state),
        "options": [] if done else [
            "不参与竞价（0枚）" if bid == 0 else f"投入{bid}枚金币"
            for bid in _choices(state)
        ],
        "last": state["last"],
        "done": done,
        "turn": state["round"],
    }


def apply(state, choice):
    """Pure transition: no IO, randomness, global mutation or external service."""
    if state["round"] >= _TURNS:
        raise ValueError("练习已经结束。")
    choices = _choices(state)
    if type(choice) is not int or not 0 <= choice < len(choices):
        raise ValueError("请选择当前列出的有效选项。")
    s = deepcopy(state)
    banks = s["banks"]
    user_bid = choices[choice]
    scripted = _OPPONENT_BIDS[s["round"]]
    bids = [user_bid, min(banks[1], scripted[0]), min(banks[2], scripted[1])]
    positive = sorted(
        (i for i, bid in enumerate(bids) if bid > 0),
        key=lambda i: (-bids[i], (i - s["amulet"]) % 3),
    )
    boats = [0, 0, 0]
    if positive:
        winner = positive[0]
        banks[winner] -= bids[winner]
        s["wharf"] += bids[winner]
        s["amulet"] = winner
        for rank, i in enumerate(positive):
            boats[i] = 3 - rank
    else:
        winner = None
    zeros = [i for i, bid in enumerate(bids) if bid == 0]
    receipts = [0, 0, 0]
    if zeros:
        each = s["wharf"] // len(zeros)
        for i in zeros:
            banks[i] += each
            receipts[i] = each
        s["wharf"] -= each * len(zeros)

    placements = []
    for _ in range(boats[0]):
        cursor = s["cursor"]
        if cursor >= len(_PATH):
            s["patrol"] += 1
            placements.append("扩展至空海域")
            continue
        segment, cell = _PATH[cursor]
        if cell != "空岸位":
            s["cursor"] += 1
            placements.append(f"占有{cell}")
            continue
        cost = len(_ROUTE[segment]) - 1
        if banks[0] < cost:
            # Retail rules forbid the unaffordable placement that would trigger a
            # stall.  The practice's adjacent-water branch is an alternate route.
            s["patrol"] += 1
            placements.append("金币不足，转向相邻空海域")
            continue
        banks[0] -= cost
        s["spent_build"] += cost
        s["cursor"] += 1
        s["stalls"] += 1
        placements.append(f"支付{cost}枚金币并建成摊位")
    s["round"] += 1
    recap = "；".join(f"{name}出价{bid}枚、获得{n}艘船" for name, bid, n in zip(_NAMES, bids, boats))
    if winner is not None:
        recap += f"。{_NAMES[winner]}将{bids[winner]}枚金币交到码头"
    if zeros:
        recap += "。" + "、".join(f"{_NAMES[i]}领取{receipts[i]}枚金币" for i in zeros)
    recap += "。" + ("；".join(placements) if placements else "本轮你不派船") + "。"
    s["last"] = recap
    return s

