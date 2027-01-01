"""Original, deterministic Chinese educational excerpt of the CMON-published game.

No official artwork, copied rulebook text, random opponents or network access.
The six turns are specially designed for practice, not a full retail-game match.
"""
from copy import deepcopy
from collections import Counter

PRODUCT = "https://www.cmon.com/products/sheriff-of-nottingham-2nd-edition/"
RULEBOOK = "https://www.cmon.com/wp-content/uploads/2023/06/Rulebook.pdf"

_PENALTIES = {"苹果": 2, "奶酪": 2, "面包": 2, "鸡": 2, "蜂蜜酒": 4}
_VALUES = {"苹果": 2, "奶酪": 3, "面包": 3, "鸡": 4, "蜂蜜酒": 7}
_LEGAL = frozenset(("苹果", "奶酪", "面包", "鸡"))
_TOTAL_TURNS = 6

GAME = {
    "id": "sheriff",
    "title": "诺丁汉警长（第二版） | Sheriff of Nottingham 2nd Edition",
    "country_code": "GB",
    "subtitle": "集市、货袋与查验",
    "intro": (
        "诺丁汉的集市即将开市。约翰王子派警长检查进城商人的货物，"
        "以阻止违禁品进入市场。故事取材于罗宾汉传说的世界。"
        "玩家轮流担任商人和警长：商人争取让更多有价值的货物进入自己的摊位，"
        "警长则判断申报是否可信，并决定是否打开货袋。"
        "货物和金币都影响游戏结束时的结算结果。"
    ),
    "scope": (
        "本研究使用原创文字与简化的一步选择练习，模拟包含面包货牌的基础规则（四人及以上）。"
        "六个固定情境中，你交替扮演商人和警长；其他角色由预设脚本控制，不是真实玩家或AI。"
        "省略抽牌换牌、自由议价、其他商人的回合、角色完整轮转、扩展内容与最终货物多数奖励。"
        "以金币和已入市货物的牌面价值作为演示结算值，不计算正式桌游胜负。"
        "每次只需选一个选项；没有最优决策标准，操作不会被判为对错。"
    ),
    "rules": [
        {
            "id": "sheriff-role",
            "title": "商人与警长",
            "body": "商人把货物送入市场以积累摊位价值；警长可挑选货袋检查。角色轮流更换，金币也可因查验与交易而增减。",
            "reference": RULEBOOK + "#page=3",
        },
        {
            "id": "sheriff-declaration",
            "title": "装袋与申报",
            "body": "商人的货袋可装一至五张货牌。申报必须准确说明总张数，而且只能申报一种合法货物；袋内实际货物不一定与申报一致。",
            "reference": RULEBOOK + "#page=8",
        },
        {
            "id": "sheriff-pass",
            "title": "未查验而放行",
            "body": "如果警长不开袋就放行，袋内货物全部进入商人摊位。合法货物公开展示；违禁货物只公开张数，具体种类保密。",
            "reference": RULEBOOK + "#page=9",
        },
        {
            "id": "sheriff-inspect",
            "title": "查验结果",
            "body": "若货袋完全符合申报，商人保留货物并获得警长支付的补偿，金额为这些货牌罚金之和。若申报内容不符，"
                    "与申报相符的货物仍可入市，其余货物全部没收，即使它们本身合法。商人向警长支付被没收货物的罚金。",
            "reference": RULEBOOK + "#page=10",
        },
        {
            "id": "sheriff-bribe",
            "title": "协商与放行",
            "body": "商人可以提出给警长金币以换取放行。警长可拒绝并继续查验，或接受条件并放行；接受条件后不能再打开同一个货袋。",
            "reference": RULEBOOK + "#page=9",
        },
        {
            "id": "sheriff-items",
            "title": "本练习使用的货物",
            "body": "苹果、奶酪、面包和鸡是合法货物，牌面价值分别为2、3、3和4金币，罚金均为2金币；蜂蜜酒是违禁货物，"
                    "牌面价值为7金币、罚金为4金币。罚金和牌面价值是不同的数字。",
            "reference": RULEBOOK + "#page=16",
        },
    ],
    # Novel transfer items. Keep answers private: not passed to the AI tutor.
    "questions": [
        {
            "prompt": "某商人的袋里有五张货牌，其中三张苹果、两张奶酪。以下哪种申报符合申报格式？",
            "options": ["三份苹果", "五份苹果", "三份苹果和两份奶酪", "五份蜂蜜酒"],
            "answer": 1,
        },
        {
            "prompt": "一位商人申报两份鸡，查验后确实都是鸡。按本练习的货牌罚金，谁应向谁支付多少金币？",
            "options": ["商人向警长支付4金币", "警长向商人支付8金币", "警长向商人支付4金币", "双方不支付金币"],
            "answer": 2,
        },
        {
            "prompt": "商人申报四份面包，实际装入两张面包、一张奶酪和一张蜂蜜酒。警长查验时，哪项结果正确？",
            "options": ["四张货牌全部没收", "两张面包入市；其余没收，商人付6金币",
                        "三张合法货物全部入市；只没收蜂蜜酒", "两张面包入市；其余没收，警长付6金币"],
            "answer": 1,
        },
        {
            "prompt": "警长没有查验就放行了一个含有两张合法货牌和一张蜂蜜酒货牌的货袋。哪项结果正确？",
            "options": ["只有两张合法货牌可以入市", "三张货牌全部公开展示",
                        "蜂蜜酒必须被没收并罚款", "三张货牌均可入市，但蜂蜜酒的种类不公开"],
            "answer": 3,
        },
        {
            "prompt": "警长接受了商人提出的四金币交易，并按双方约定将货袋放行。警长是否还能打开同一个货袋？",
            "options": ["不能，放行后该次协商已结束", "能，只要怀疑商人说谎", "能，但要归还金币", "能，但必须先看商人摊位"],
            "answer": 0,
        },
    ],
    "sources": [PRODUCT, RULEBOOK + "#page=3", RULEBOOK + "#page=8",
                RULEBOOK + "#page=9", RULEBOOK + "#page=10", RULEBOOK + "#page=16"],
}

# These are only visible descriptions. A sheriff does not see actual bag contents.
_SCENARIOS = (
    ("商人", "从手中的货牌选一种装袋方案。无论选择哪种方案，都向警长申报三份苹果。"
     "本情境中的警长随后会查验。",
     "你可以选择装三张苹果，或两张苹果加一张奶酪。",
     ["装三张苹果；申报三份苹果", "装两张苹果和一张奶酪；申报三份苹果"]),
    ("警长", "一位商人交给你一个封好的货袋，申报其中有两份面包。你可以查验或直接放行。",
     "两份面包（仅为商人的申报；实际货物未知）",
     ["打开货袋查验", "不查验，直接放行"]),
    ("商人", "选择货物入袋。无论选哪种方案，都申报两份奶酪；本情境中的警长随后会直接放行。",
     "你可以选择装两张奶酪，或一张奶酪加一张蜂蜜酒。",
     ["装两张奶酪；申报两份奶酪", "装一张奶酪和一张蜂蜜酒；申报两份奶酪"]),
    ("警长", "另一位商人交给你封好的货袋，申报其中有三份苹果。你可以查验或直接放行。",
     "三份苹果（仅为商人的申报；实际货物未知）",
     ["打开货袋查验", "不查验，直接放行"]),
    ("商人", "你的货袋已装好，你向警长申报两份面包。警长表示：如果你支付三金币，"
     "他将不开袋放行；否则会查验。你可选择是否支付。",
     "自己的货袋：一张面包、一张蜂蜜酒。",
     ["支付三金币，按约定放行", "不支付；接受查验"]),
    ("警长", "一位商人申报三份奶酪并提议向你支付三金币，条件是不开袋放行。"
     "你可以接受条件，也可以拒绝并查验。",
     "三份奶酪（仅为商人的申报；实际货物未知）",
     ["接受三金币，不查验放行", "拒绝交易，打开货袋查验"]),
)


def new_state():
    return {
        "turn": 0,
        "gold": 50,
        "goods": {name: 0 for name in _VALUES},
        "last": "",
    }


def _goods_text(goods):
    counts = Counter(goods)
    return "、".join(f"{n}张{item}" for item, n in counts.items()) or "无"


def _settle_inspection(bag, declared):
    retained = tuple(x for x in bag if x == declared)
    seized = tuple(x for x in bag if x != declared)
    if seized:
        return retained, seized, sum(_PENALTIES[x] for x in seized)
    # Negative means the sheriff compensates the merchant.
    return retained, (), -sum(_PENALTIES[x] for x in retained)


def _own_goods(state, goods):
    for name in goods:
        state["goods"][name] += 1


def _inspect(state, bag, declared, role):
    passed, seized, merchant_pays = _settle_inspection(bag, declared)
    if role == "商人":
        state["gold"] -= merchant_pays
        _own_goods(state, passed)
    else:
        state["gold"] += merchant_pays
    detail = f"已查验：货袋内有{_goods_text(bag)}。"
    if seized:
        return (detail + f"与申报相符的{_goods_text(passed)}进入商人摊位；"
                f"没收{_goods_text(seized)}。商人向警长支付{merchant_pays}金币。")
    return (detail + f"货物全部与申报相符，警长向商人支付{-merchant_pays}金币补偿；"
            "全部货物进入商人摊位。")


def _merchant_pass(state, bag, bribe=0):
    state["gold"] -= bribe
    _own_goods(state, bag)
    prefix = f"你支付了{bribe}金币。" if bribe else "你没有支付金币。"
    return prefix + f"警长未查验，货袋内的{_goods_text(bag)}全部进入你的摊位。"


def view(state):
    """Return only information visible to the person playing, no opponent bag data."""
    turn = state["turn"]
    goods = state["goods"]
    cash = state["gold"]
    item_value = sum(goods[name] * _VALUES[name] for name in goods)
    done = turn >= _TOTAL_TURNS
    rows = [
        {"位置": "你的摊位", "内容": "、".join(f"{name}×{goods[name]}" for name in _VALUES if name in _LEGAL) or "空"},
        {"位置": "已入市的违禁货物", "内容": f"{sum(goods[n] for n in _VALUES if n not in _LEGAL)}张（具体种类不向对手展示）"},
    ]
    if done:
        description = "六个情境演示已完成。以下为本次练习累计金币与货物的结算，不代表正式桌游胜负。"
        options = []
        role = "已结束"
    else:
        role, description, visible_bag, options = _SCENARIOS[turn]
        rows.insert(0, {"位置": "当前货袋", "内容": visible_bag})
    return {
        "description": description,
        "metrics": {
            "你的身份": role,
            "持有金币": cash,
            "入市货物价值": item_value,
            "演示结算值": cash + item_value,
        },
        "board": rows,
        "options": list(options),
        "last": state["last"],
        "done": done,
        "turn": turn,
    }


def apply(state, choice):
    """Take one of two visible actions. Return a new independent state."""
    if type(choice) is not int or choice not in (0, 1):
        raise ValueError("请选择有效选项。")
    turn = state["turn"]
    if not 0 <= turn < _TOTAL_TURNS:
        raise ValueError("练习已结束。")
    result = deepcopy(state)
    if turn == 0:
        bag = ("苹果", "苹果", "苹果" if choice == 0 else "奶酪")
        last = _inspect(result, bag, "苹果", "商人")
    elif turn == 1:
        last = _inspect(result, ("面包", "面包"), "面包", "警长") if choice == 0 else (
            "你未经查验放行。对手获得袋内货物；你不打开货袋，也无罚金或补偿。")
    elif turn == 2:
        bag = ("奶酪", "奶酪" if choice == 0 else "蜂蜜酒")
        last = _merchant_pass(result, bag)
    elif turn == 3:
        last = _inspect(result, ("苹果", "苹果", "奶酪"), "苹果", "警长") if choice == 0 else (
            "你未经查验放行。对手获得袋内货物；你不打开货袋，也无罚金或补偿。")
    elif turn == 4:
        bag = ("面包", "蜂蜜酒")
        last = (
            _merchant_pass(result, bag, bribe=3) if choice == 0 else
            _inspect(result, bag, "面包", "商人")
        )
    else:
        if choice == 0:
            result["gold"] += 3
            last = "你收到三金币并按约定不开袋放行。对手获得货物；你不能再查验这个货袋。"
        else:
            last = "你拒绝交易。" + _inspect(
                result, ("奶酪", "奶酪", "蜂蜜酒"), "奶酪", "警长")
    result["turn"] += 1
    result["last"] = last
    return result


if __name__ == "__main__":
    import itertools
    import unittest

    class SheriffEngineTests(unittest.TestCase):
        def test_all_64_paths(self):
            for choices in itertools.product((0, 1), repeat=_TOTAL_TURNS):
                state = new_state()
                for t, c in enumerate(choices):
                    visible = view(state)
                    self.assertEqual(visible["turn"], t)
                    self.assertFalse(visible["done"])
                    self.assertEqual(len(visible["options"]), 2)
                    original = deepcopy(state)
                    updated = apply(state, c)
                    self.assertEqual(state, original)
                    self.assertIsNot(state, updated)
                    self.assertEqual(updated, apply(state, c))
                    self.assertGreaterEqual(updated["gold"], 0)
                    self.assertGreaterEqual(min(updated["goods"].values()), 0)
                    state = updated
                self.assertTrue(view(state)["done"])
                self.assertEqual(view(state)["options"], [])
                self.assertEqual(state["turn"], 6)
                self.assertEqual(view(state)["metrics"]["演示结算值"],
                                 state["gold"] + sum(_VALUES[n] * v for n, v in state["goods"].items()))
                with self.assertRaises(ValueError):
                    apply(state, 0)

        def test_inspection_cash_and_confiscation(self):
            honest = apply(new_state(), 0)
            self.assertEqual(honest["gold"], 56)
            self.assertEqual(honest["goods"]["苹果"], 3)
            dishonest = apply(new_state(), 1)
            self.assertEqual(dishonest["gold"], 48)
            self.assertEqual(dishonest["goods"]["苹果"], 2)
            self.assertEqual(dishonest["goods"]["奶酪"], 0)
            self.assertEqual(apply(honest, 0)["gold"], 52)
            self.assertEqual(apply(honest, 1)["gold"], 56)
            step3 = apply(apply(honest, 1), 1)
            self.assertEqual(step3["goods"]["蜂蜜酒"], 1)
            step4 = apply(step3, 0)
            self.assertEqual(step4["gold"], 58)
            paid = apply(step4, 0)
            checked = apply(step4, 1)
            self.assertEqual(paid["gold"], 55)
            self.assertEqual(paid["goods"]["蜂蜜酒"], 2)
            self.assertEqual(checked["gold"], 54)
            self.assertEqual(checked["goods"]["蜂蜜酒"], 1)
            self.assertEqual(apply(paid, 0)["gold"], 58)
            self.assertEqual(apply(paid, 1)["gold"], 59)

        def test_visibility(self):
            state = apply(new_state(), 0)
            self.assertIn("未知", view(state)["board"][0]["内容"])
            passed = apply(state, 1)
            self.assertNotIn("面包", passed["last"])
            state = apply(passed, 0)
            self.assertIn("未知", view(state)["board"][0]["内容"])
            passed = apply(state, 1)
            self.assertNotIn("奶酪", passed["last"])
            state = apply(passed, 0)
            self.assertIn("未知", view(state)["board"][0]["内容"])
            passed = apply(state, 0)
            self.assertNotIn("蜂蜜酒", passed["last"])

        def test_invalid(self):
            for invalid in (-1, 2, None, "0", True, 0.0):
                with self.assertRaises(ValueError):
                    apply(new_state(), invalid)

        def test_quiz_integrity(self):
            self.assertEqual(len(GAME["questions"]), 5)
            for item in GAME["questions"]:
                self.assertTrue(0 <= item["answer"] < len(item["options"]))
                self.assertEqual(len(set(item["options"])), len(item["options"]))
                self.assertTrue(item["prompt"])

    unittest.main()
