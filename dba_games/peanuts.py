"""Chinese research practice for Peanuts Talent Show! — original text and simplified play.

Uses factual tabletop mechanics disclosed in the official public rulebook;
no proprietary artwork, logos, rulebook images or extended quotation.
This deterministic practice is not a licensed adaptation or complete retail game.
"""
from copy import deepcopy

RULEBOOK = "https://www.cmon.com/wp-content/uploads/2026/03/Peanuts-Talent-Show-Rulebook-v6_Web.pdf"
PRODUCT = "https://www.cmon.com/products/peanuts-talent-show/"
ORIGIN = "https://www.peanuts.com/about-peanuts"

GAME = {
    "id": "peanuts",
    "title": "花生漫画：才艺秀（Peanuts Talent Show!）",
    "country_code": "US",
    "subtitle": "才艺舞台上的数字卡牌竞赛",
    "intro": "查理·布朗、史努比与伙伴们参加一场才艺表演。每位玩家轮流派出表演者，争取获得才艺分；未获胜的玩家可以积累金币，招募新的表演者。正式桌游适合2–4人，约30分钟，兼具数字牌比较和牌组构筑机制。",
    "rules": [
        {
            "id": "goal",
            "title": "游戏目标",
            "body": "通过每轮表演和管理牌组积累才艺分。正式游戏中，最先到达50才艺分的玩家立即获胜。",
            "reference": f"{RULEBOOK}（印刷页4、9）",
        },
        {
            "id": "setup",
            "title": "起始牌组与出牌",
            "body": "每位玩家最初有数字1至5各一张牌，抽取三张组成手牌。由持有起始标记的玩家先出一张牌，其他玩家顺时针各出一张；上一轮赢家获得下一轮的起始标记。",
            "reference": f"{RULEBOOK}（印刷页4–6）",
        },
        {
            "id": "round",
            "title": "比较表演",
            "body": "普通数字牌按点数比较，点数最大者赢得该轮。如果最高点数相同，则其中最后出牌者获胜。赢家把牌放入弃牌区，并在按获胜牌点数增加才艺分和移除一张弃牌之间选择。",
            "reference": f"{RULEBOOK}（印刷页6–7）",
        },
        {
            "id": "coins",
            "title": "金币与新牌",
            "body": "非赢家弃置所出的牌，并按各自牌面点数领取金币，最多持有30枚。随后非赢家可以招募一张表演牌放入弃牌区、支付五枚金币换取一才艺分，或不采取行动。该轮赢家不参与上述招募阶段。",
            "reference": f"{RULEBOOK}（印刷页7–8）",
        },
        {
            "id": "refill",
            "title": "补充手牌",
            "body": "完成三轮后手牌用尽，从牌堆补到三张。如果牌堆不够，先抽完剩余牌，再把弃牌洗成新牌堆继续抽。新招募的牌因此可能在之后的轮次进入手牌。",
            "reference": f"{RULEBOOK}（印刷页9）",
        },
    ],
    "scope": "这是六轮教学试玩，不是正式游戏。采用三位玩家、普通数字牌和固定的初始牌序；电脑对手按固定顺序出牌，非智能对战。赢家自动选择增加才艺分，其他玩家仅领取金币，不进行招募、换分或删牌。补牌时固定弃牌重组次序，不使用特殊牌或版图奖励。六轮后结束，仅展示试玩累计分和金币，不宣告正式游戏胜负。",
    "questions": [
        {
            "prompt": "普通牌按规定顺序打出：甲打出3、乙打出2、丙打出3。本轮由谁获胜？",
            "options": ["甲", "乙", "丙", "甲、丙并列获胜"],
            "answer": 2,
        },
        {
            "prompt": "某玩家打出普通牌2，但对手的牌点数更大。此玩家在结算招募之前先得到什么？",
            "options": ["2才艺分", "2枚金币", "一张任意新牌", "什么都没有"],
            "answer": 1,
        },
        {
            "prompt": "正式游戏中，一位玩家凭普通牌4赢得本轮并决定增加才艺分。该玩家的才艺分增加多少？",
            "options": ["1分", "2分", "3分", "4分"],
            "answer": 3,
        },
        {
            "prompt": "上一轮的普通牌赢家是谁，将影响下一轮的什么安排？",
            "options": ["由该赢家先出牌", "由该赢家最后出牌", "其他玩家必须跳过出牌", "所有玩家立即重新得分"],
            "answer": 0,
        },
        {
            "prompt": "在正式游戏中，哪种情况可以让一位玩家直接赢得整场游戏？",
            "options": ["拥有30枚金币", "达到50才艺分", "刚完成三轮出牌", "打出最后一张手牌"],
            "answer": 1,
        },
    ],
    "sources": [PRODUCT, RULEBOOK, ORIGIN],
}

NAMES = ("你", "甲", "乙")
ROUNDS = 6


def new_state() -> dict:
    """Internal state; all players begin with one copy of each value 1–5."""
    return {
        "turn": 0,
        "lead": 1,
        "hands": [[1, 4, 5], [2, 4, 1], [4, 1, 3]],
        "decks": [[2, 3], [3, 5], [5, 2]],
        "discards": [[], [], []],
        "scores": [0, 0, 0],
        "coins": [0, 0, 0],
        "last": "准备开始第一轮。",
        "last_plays": [],
    }


def _order(state: dict) -> tuple:
    return tuple((state["lead"] + i) % 3 for i in range(3))


def view(state: dict) -> dict:
    """Public current position; never includes opponent hand or next card."""
    done = state["turn"] >= ROUNDS
    board = []
    if done:
        for p, value in state["last_plays"]:
            board.append({"label": NAMES[p], "value": f"最后一轮出牌：{value}"})
        description = "六轮试玩已结束。以下仅是本次练习的累计结果。"
        options = []
    else:
        for p in _order(state):
            if p == 0:
                hand = "、".join(map(str, state["hands"][0]))
                board.append({"label": "你", "value": f"手牌：{hand}，请选一张"})
            elif 0 not in _order(state)[:_order(state).index(p)]:
                board.append({"label": NAMES[p], "value": f"已出牌：{state['hands'][p][0]}"})
            else:
                board.append({"label": NAMES[p], "value": "等待出牌（牌面未公开）"})
        description = f"第{state['turn'] + 1}轮 / 共{ROUNDS}轮。由{NAMES[state['lead']]}先出牌，请选择一张手牌。"
        options = [f"打出数字 {value}" for value in state["hands"][0]]

    return {
        "description": description,
        "metrics": {
            "你的才艺分": state["scores"][0],
            "你的金币": state["coins"][0],
            "甲的才艺分": state["scores"][1],
            "甲的金币": state["coins"][1],
            "乙的才艺分": state["scores"][2],
            "乙的金币": state["coins"][2],
        },
        "board": board,
        "options": options,
        "last": state["last"],
        "done": done,
        "turn": state["turn"],
    }


def _refill(state: dict) -> None:
    # Fixed discard order replaces shuffling only in the teaching exercise.
    for p in range(3):
        while len(state["hands"][p]) < 3:
            if not state["decks"][p]:
                if not state["discards"][p]:
                    raise ValueError("无法补牌")
                state["decks"][p] = state["discards"][p][:]
                state["discards"][p].clear()
            state["hands"][p].append(state["decks"][p].pop(0))


def apply(state: dict, choice: int) -> dict:
    """Apply one complete round and return a new state. Choice is zero-based."""
    if state["turn"] >= ROUNDS:
        raise ValueError("试玩已结束")
    if type(choice) is not int or not 0 <= choice < len(state["hands"][0]):
        raise ValueError("请选择一张有效手牌")
    next_state = deepcopy(state)
    plays = []
    for p in _order(next_state):
        value = next_state["hands"][p].pop(choice if p == 0 else 0)
        plays.append([p, value])
        next_state["discards"][p].append(value)
    # Enumerated play index breaks ties in favour of the later card.
    _, (winner, value) = max(enumerate(plays), key=lambda item: (item[1][1], item[0]))
    next_state["scores"][winner] += value
    for p, card in plays:
        if p != winner:
            next_state["coins"][p] = min(30, next_state["coins"][p] + card)
    next_state["lead"] = winner
    next_state["turn"] += 1
    next_state["last_plays"] = plays
    evidence = "，".join(f"{NAMES[p]}出{card}" for p, card in plays)
    loser_text = "，".join(
        f"{NAMES[p]}获{next_state['coins'][p] - state['coins'][p]}枚金币"
        for p, _ in plays if p != winner
    )
    next_state["last"] = (
        f"第{next_state['turn']}轮：{evidence}。"
        f"{NAMES[winner]}获胜（试玩自动增加{value}才艺分）；{loser_text}。"
    )
    if next_state["turn"] == 3:
        _refill(next_state)
        next_state["last"] += "所有玩家已补至三张手牌。"
    return next_state
