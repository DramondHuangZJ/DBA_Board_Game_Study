from copy import deepcopy
import json
import pytest
from dba_games import nyakuza,sheriff,peanuts
import tutor

MODULES=(nyakuza,sheriff,peanuts)

@pytest.mark.parametrize("m",MODULES)
def test_every_path(m):
    g=m.GAME
    assert len(g["questions"])==5
    assert len(set(q["prompt"] for q in g["questions"]))==5
    assert all(len(q["options"])==4 and 0<=q["answer"]<4 for q in g["questions"])
    paths=0
    def walk(state,turn):
        nonlocal paths
        visible=m.view(state)
        assert visible["turn"]==turn
        assert visible["done"]==(turn==6)
        assert visible["options"] if turn<6 else not visible["options"]
        if turn==6:
            paths+=1
            with pytest.raises(ValueError):m.apply(state,0)
            return
        before=deepcopy(state)
        with pytest.raises(ValueError):m.apply(state,-1)
        with pytest.raises(ValueError):m.apply(state,len(visible["options"]))
        for i in range(len(visible["options"])):
            new=m.apply(state,i)
            assert new==m.apply(state,i)
            assert state==before
            walk(new,turn+1)
    walk(m.new_state(),0)
    assert paths>0
    print(g["id"],paths,"terminal trajectories")

class Response:
    status_code=200
    def __init__(self,answer):
        self.answer=answer
    def json(self):
        return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps(self.answer)}}],"usage":{"total_tokens":50},"model":"deepseek-flash"}

@pytest.mark.parametrize("m",MODULES)
def test_tutor_payload(m):
    g=m.GAME
    visible=m.view(m.new_state())
    sent=[]
    def post(endpoint,**kwargs):
        assert endpoint==tutor.ENDPOINT
        assert kwargs["allow_redirects"] is False
        assert kwargs["headers"]["Authorization"]=="Bearer test"
        sent.append(kwargs["json"])
        return Response({"answer":"教学解释","source_ids":[g["rules"][0]["id"]]})
    result=tutor.ask(g,"可以说明如何开始吗？","test",visible,post=post)
    assert result["answer"]=="教学解释"
    assert result["usage"]["total_tokens"]==50
    prompt=sent[0]["messages"][0]["content"]
    assert all(q["prompt"] not in prompt for q in g["questions"])
    assert g["country_code"] not in prompt or g["country_code"] in str(g["rules"])
    tutor.ask(g,"能举个例子吗？","test",visible,history=[{"question":"如何开始？",**result}],post=post)
    assert len(sent[-1]["messages"])==4
    def bad(*args,**kwargs):
        return Response({"answer":"错误依据","source_ids":["NOT-A-SOURCE"]})
    with pytest.raises(tutor.TutorError,match="sources"):
        tutor.ask(g,"规则是什么？","test",post=bad)

def test_privacy_and_invalid():
    for q in ["", "x"*1201, "email test@example.com","手机号13812345678"]:
        with pytest.raises(tutor.TutorError):
            tutor.question_valid(q)
    with pytest.raises(tutor.TutorError,match="not_configured"):
        tutor.ask(peanuts.GAME,"规则是什么？","")
