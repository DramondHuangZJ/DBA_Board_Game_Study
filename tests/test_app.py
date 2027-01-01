from pathlib import Path
import json
from streamlit.testing.v1 import AppTest
from dba_games import nyakuza,sheriff,peanuts
import tutor
import pytest

ROOT=Path(__file__).resolve().parents[1]

def button(at,label):
    return next(b for b in at.button if b.label==label)

def check(at):
    assert not at.exception, [e.message for e in at.exception]

def run(at):
    at.run(timeout=20)
    check(at)
    return at

@pytest.mark.parametrize("mode",["AI辅助组（测试）","无AI辅助组（测试）"])
def test_complete(monkeypatch,mode):
    monkeypatch.setenv("AI_HELPER_ENABLED","true")
    monkeypatch.setenv("DEEPSEEK_API_KEY","test-mock-not-a-key")
    monkeypatch.setenv("DEEPSEEK_MODEL","deepseek-flash")
    monkeypatch.setenv("DBA_MODE","preview")
    monkeypatch.setenv("DBA_PREVIEW_PASSWORD","")
    calls=[]
    def mock_ask(game,question,key,board,history,model):
        calls.append((game["id"],question,board,history,model))
        return {"answer":"模拟规则解释。","source_ids":[game["rules"][0]["id"]],"served_model":model,"latency_ms":8,
                "usage":{"total_tokens":42},"prompt_version":tutor.PROMPT_VERSION,"knowledge_sha256":"mock"}
    monkeypatch.setattr(tutor,"ask",mock_ask)
    at=run(AppTest.from_file(str(ROOT/"app.py"),default_timeout=20))
    at.radio[0].set_value(mode)
    at.checkbox[0].set_value(True)
    button(at,"开始测试").click()
    run(at)
    s=at.session_state["dba_session"]
    assert len(s["order"])==3 and len(set(s["order"]))==3
    seen=[]
    for _ in range(3):
        s=at.session_state["dba_session"]
        gid=s["order"][s["idx"]];seen.append(gid)
        assert s["stage"]=="intro"
        button(at,"继续：规则学习").click();run(at)
        assert at.session_state["dba_session"]["stage"]=="rules"
        assert bool(at.text_area)==(mode.startswith("AI"))
        manifest=json.loads((ROOT/"assets"/"rules"/gid/"manifest.json").read_text(encoding="utf-8"))
        assert len(at.get("imgs"))==sum(r["kind"]!="ai concept" for r in manifest)
        assert len([m for m in at.get("html") if "dba-photo-wrap" in m.proto.body])==sum(r["kind"]=="ai concept" for r in manifest)

        if mode.startswith("AI"):
            at.text_area[0].set_value("如何开始？")
            button(at,"询问AI教练").click();run(at)
        button(at,"开始／返回互动体验").click();run(at)
        for turn in range(6):
            at.radio[0].set_value(0)
            button(at,"确认操作").click();run(at)
        button(at,"继续：规则理解题").click();run(at)
        assert len(at.radio)==5
        assert not at.text_area
        for w in at.radio:
            w.set_value(0)
        button(at,"提交并继续").click();run(at)
        assert not at.text_area
        button(at,"完成问卷流程演练，继续").click();run(at)
    s=at.session_state["dba_session"]
    assert s["stage"]=="done"
    assert set(seen)=={m.GAME["id"] for m in (nyakuza,sheriff,peanuts)}
    assert sum(e["type"]=="move" for e in s["events"])==18
    assert sum(e["type"]=="quiz" for e in s["events"])==3
    assert len(calls)==(3 if mode.startswith("AI") else 0)
    assert not at.text_area

def test_collection_blocked(monkeypatch):
    monkeypatch.setenv("DBA_MODE","collection")
    at=run(AppTest.from_file(str(ROOT/"app.py")))
    assert len(at.error)==1
    assert not any(b.label=="开始测试" for b in at.button)
