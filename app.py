"""CityU DBA independent, Chinese-only controlled study development preview."""
from __future__ import annotations
import hmac
from pathlib import Path
import json
import os
import random
import secrets
import threading
import time
from collections import deque
import streamlit as st
from dba_games import nyakuza, sheriff, peanuts
import tutor
import visuals

VERSION="DBA-2027-01-01-v2"
MODULES={m.GAME["id"]:m for m in (nyakuza,sheriff,peanuts)}
STAGES=("intro","rules","play","quiz","handoff")
st.set_page_config(page_title="桌游互动体验研究",page_icon="🎲",layout="wide",initial_sidebar_state="collapsed")

def setting(key, default=""):
    if key in os.environ:
        return os.environ[key]
    try:
        return str(st.secrets.get(key,default))
    except (FileNotFoundError, KeyError):
        return default

def truth(value):
    return str(value).lower().strip() in {"true","1","yes"}

def css():
    st.markdown("""
    <style>
    .stApp {background:#F5F7FA;color:#18324A}
    .block-container {max-width:1050px;padding-top:2rem;padding-bottom:3rem}
    [data-testid="stHeader"] {background:rgba(245,247,250,.95)}
    [data-testid="stMetric"] {background:white;border:1px solid #DDE5EB;border-radius:13px;padding:12px}
    [data-testid="stExpander"] {background:white;border-radius:12px}
    [data-testid="stChatMessage"] {background:white;border:1px solid #E2E8EF;border-radius:12px}
    div.stButton > button, div.stFormSubmitButton > button {border-radius:9px;min-height:44px}
    .hero {background:#193B57;border-radius:18px;padding:26px 30px;color:white;margin-bottom:20px}
    .hero h1 {font-size:2rem;line-height:1.25;margin:0;color:white}
    .hero p {margin:8px 0 0;opacity:.92}
    .rulecard {background:white;border:1px solid #E1E7EC;border-radius:12px;}
    </style>
    """,unsafe_allow_html=True)

@st.cache_resource
def global_rate_guard():
    return threading.Lock(),deque()

def allow_global_request():
    # A process-level preview guard, not a provider-account-wide billing limit.
    lock,queue=global_rate_guard()
    now=time.monotonic()
    with lock:
        while queue and now-queue[0]>=3600:
            queue.popleft()
        if len(queue)>=60:
            return False
        queue.append(now)
        return True

def new_session(ai_mode, forced_order=None):
    order=list(MODULES)
    random.SystemRandom().shuffle(order)
    if forced_order is not None:
        if set(forced_order)!=set(order) or len(forced_order)!=len(order):
            raise ValueError("invalid order")
        order=list(forced_order)
    ai=bool(secrets.randbelow(2)) if ai_mode=="随机分组" else ai_mode=="AI辅助组（测试）"
    return {"id":"DBA-DEMO-"+secrets.token_hex(4).upper(),"order":order,"group":int(ai),
            "idx":0,"stage":"intro","games":{},"events":[],"created_at":time.time()}

def session():
    return st.session_state.get("dba_session")

def game_state(s,gid):
    if gid not in s["games"]:
        s["games"][gid]={"play":MODULES[gid].new_state(),"chat":[],"attempts":0,
                          "last_request":0.0,"quiz":None}
    return s["games"][gid]

def stage(s,name):
    s["stage"]=name
    st.rerun()

def restart():
    for k in list(st.session_state.keys()):
        if k.startswith(("dba_","quiz_","move_","chat_","start_")):
            del st.session_state[k]
    st.rerun()

def set_stage(s,name):
    s["stage"]=name

def continue_button(s,label,next_stage,key):
    st.button(label,key=key,type="primary",width="stretch",on_click=set_stage,args=(s,next_stage))

def render_header(s):
    stage_names={"intro":"游戏介绍","rules":"规则学习","play":"互动体验","quiz":"规则理解题","handoff":"问卷衔接","done":"完成"}
    st.caption("澳门城市大学 · DBA研究 · 简体中文开发预览")
    if not s:
        st.markdown('<div class="hero"><h1>桌游互动体验研究</h1><p>了解规则 · 体验操作 · 完成理解任务</p></div>',unsafe_allow_html=True)
        return
    if s["stage"]=="done":
        st.progress(1,text="已完成三款游戏的体验")
        return
    title=stage_names[s["stage"]]
    st.progress((s["idx"]*len(STAGES)+STAGES.index(s["stage"]))/(len(MODULES)*len(STAGES)),
                text=f"第 {s['idx']+1} / {len(MODULES)} 款游戏 · {title}")

def preview_entry():
    st.info("仅供研究人员进行开发与技术测试。未开放正式参与者招募，不收集正式研究数据。本次试玩会话仅保存在服务器内存，刷新或关闭可能丢失。")
    st.markdown("本预览包含三个游戏。您会阅读简体中文材料、完成六次简短操作及五道规则理解题。AI辅助组可向教练输入自己的问题并继续追问。")
    st.caption("游戏内容采用研究者编写的中文说明、原版道具参考及原创教学示意图。产品标识与道具参考仅用于研究预览，不代表出版社认可或正式授权的商业改编。本体验不是完整商业版对局。")
    mode=st.radio("测试模式",["随机分组","AI辅助组（测试）","无AI辅助组（测试）"],horizontal=True,key="start_mode")
    ai_enabled=truth(setting("AI_HELPER_ENABLED","false"))
    configured=bool(setting("DEEPSEEK_API_KEY","").strip())
    if ai_enabled and configured:
        st.success("AI教练：服务器配置已就绪。实际连通状态以发送问题后的回复为准。")
    else:
        st.warning("AI教练尚未配置完成；仍可测试游戏和无AI流程。")
    agree=st.checkbox("我了解此页面仅用于技术测试；如使用AI教练，问题和有限公开游戏状态将发送至DeepSeek，请勿输入个人信息。",key="start_ack")
    if st.button("开始测试",type="primary",width="stretch",disabled=not agree,key="start_btn"):
        st.session_state.dba_session=new_session(mode)
        st.rerun()

def render_intro(s,m):
    g=m.GAME
    st.header(g["title"])
    st.html(visuals.logo(g["id"],g["title"]))
    st.subheader(g["subtitle"])
    st.write(g["intro"])
    st.html(visuals.product(g["id"]))
    st.caption("下方仅为通用学习示意；不会显示答案或实验假设。")
    st.markdown("#### 体验流程")
    a,b,c=st.columns(3)
    a.metric("01","阅读规则")
    b.metric("02","互动操作")
    c.metric("03","完成理解题")
    continue_button(s,"继续：规则学习","rules","dba_intro_next")

ERRORS={"question_length":"请输入1至1200字的问题。","personal_data":"请移除邮箱、手机号码或身份证号等个人信息后再提问。",
        "not_configured":"AI密钥尚未配置。","authentication":"AI服务身份验证失败，请研究者检查配置。",
        "balance":"AI服务账号余额不足，请研究者检查。","rate_limit":"AI服务暂时繁忙，请稍后再试。",
        "provider_error":"AI服务暂时不可用。","network":"连接暂未完成，请稍后尝试。",
        "incomplete":"回答未完整生成，请尝试简短问题。","invalid_response":"暂时未收到有效回答。",
        "sources":"回答引用了当前规则之外的资料，请重新提问。","knowledge":"教学资料暂不可用。"}

def render_tutor(s,m,gs,public_board=None):
    if s["group"]!=1 or s["stage"] not in ("rules","play"):
        return
    with st.expander("🤖 AI游戏教练",expanded=True):
        st.write("可自由输入与当前游戏有关的问题、要求进一步解释或追问。教练只解释规则与可见的状态，不替您操作。")
        st.caption("问题、最近4轮对话和有限的公开试玩信息将发送至DeepSeek。请勿输入任何个人资料。AI回答可能不准确。")
        if not truth(setting("AI_HELPER_ENABLED","false")) or not setting("DEEPSEEK_API_KEY","").strip():
            st.info("教练暂未启用或未配置密钥。游戏仍可正常体验。")
            return
        for turn in gs["chat"]:
            with st.chat_message("user"):
                st.text(turn["question"])
            with st.chat_message("assistant",avatar="🤖"):
                st.text(turn["answer"])
                names={x["id"]:x["title"] for x in tutor.knowledge(m.GAME)}
                st.caption("知识依据："+" · ".join(names.get(i,i) for i in turn["source_ids"]))
                st.caption("回答时的试玩回合："+str(turn["turn"]))
        st.caption(f"本游戏已发起 {gs['attempts']} / {tutor.MAX_ATTEMPTS} 次请求。")
        if gs["attempts"]>=tutor.MAX_ATTEMPTS:
            st.info("已达到本游戏提问上限。仍可继续体验。")
            return
        with st.form("chat_"+m.GAME["id"],clear_on_submit=True):
            question=st.text_area("您的问题",max_chars=tutor.MAX_QUESTION,height=100,placeholder="请输入您对游戏规则的疑问…",key="chat_input_"+m.GAME["id"])
            asked=st.form_submit_button("询问AI教练",type="primary")
        if asked:
            try:
                question=tutor.question_valid(question)
            except tutor.TutorError as e:
                st.warning(ERRORS.get(str(e),"请检查问题。"));return
            now=time.monotonic()
            if now-gs["last_request"]<tutor.COOLDOWN_SECONDS:
                st.warning("请稍候几秒后再提问。");return
            if not allow_global_request():
                st.warning("本预览服务已达到暂时请求上限；不影响游戏。");return
            gs["attempts"]+=1
            gs["last_request"]=now
            try:
                with st.spinner("AI教练正在核对规则……"):
                    result=tutor.ask(m.GAME,question,setting("DEEPSEEK_API_KEY").strip(),public_board,gs["chat"],
                                     setting("DEEPSEEK_MODEL",tutor.DEFAULT_MODEL).strip() or tutor.DEFAULT_MODEL)
                gs["chat"].append({"question":question,"turn":public_board.get("turn",0) if public_board else 0,**result})
                s["events"].append({"game_id":m.GAME["id"],"type":"coach_success","turn":gs["chat"][-1]["turn"],
                                    "source_ids":result["source_ids"],"model":result["served_model"],
                                    "latency_ms":result["latency_ms"],"usage":result["usage"],
                                    "prompt_version":result["prompt_version"],"knowledge_sha256":result["knowledge_sha256"]})
                st.rerun()
            except tutor.TutorError as e:
                s["events"].append({"game_id":m.GAME["id"],"type":"coach_error","code":str(e)})
                st.warning(ERRORS.get(str(e),"教练暂时不可用；您的试玩进度不受影响。"))

ASSET_ROOT=Path(__file__).resolve().parent

@st.cache_data
def load_rule_visuals(game_id):
    path=ASSET_ROOT/"assets"/"rules"/game_id/"manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []

def render_rule_visuals(records, section):
    entries=[r for r in records if r["after"]==section]
    labels={"official excerpt":"原版实物／规则书图","schematic":"原创教学示意图","ai concept":"AI生成的道具概念图"}
    for entry in entries:
        kind=labels[entry["kind"]]
        if entry["kind"]=="ai concept":
            st.html(visuals.annotated_concept(ASSET_ROOT/entry["file"], entry.get("callouts", []),entry["caption"]))
            st.caption(f"{kind} · {entry['caption']}")
        else:
            st.image(str(ASSET_ROOT/entry["file"]),caption=f"{kind} · {entry['caption']}",width="stretch")

def render_rules(s,m,gs):
    g=m.GAME
    st.header(g["title"]+" · 规则学习")
    records=load_rule_visuals(g["id"])
    if records:
        with st.container(border=True):
            st.markdown("#### 认识游戏道具与桌面")
            st.caption("根据原版道具的功能和形状绘制。颜色、图案及空间位置为原创或 AI 生成的教学示意，并非原版实物照片或精确复刻；下方互动采用简化教学版。")
            render_rule_visuals(records,"overview")
            st.caption(f"[查看原版实物及产品图片（出版社官网，仅开发预览）]({g['sources'][0]})")
    st.info(g["scope"])
    st.html(visuals.rules(g["id"]))
    for rule in g["rules"]:
        with st.container(border=True):
            st.markdown("#### "+rule["title"])
            st.write(rule["body"])
            render_rule_visuals(records,rule["title"])
    render_tutor(s,m,gs)
    continue_button(s,"开始／返回互动体验","play","dba_rules_next")

def render_play(s,m,gs):
    g=m.GAME
    current=m.view(gs["play"])
    st.header(g["title"]+" · 互动体验")
    st.caption("缩短规则体验 · 不代表正式零售版对局或最终胜负")
    st.write(g["scope"])
    metrics=list(current["metrics"].items())
    for i in range(0,len(metrics),4):
        chunk=metrics[i:i+4]
        cols=st.columns(len(chunk))
        for c,(name,value) in zip(cols,chunk):
            c.metric(str(name),str(value))
    if current["last"]:
        st.success(current["last"])
    with st.container(border=True):
        st.subheader("当前情境")
        st.write(current["description"])
        st.html(visuals.board(g["id"],current))
    turn=max(0,int(current["turn"]))
    st.progress(1.0 if current["done"] else min(turn/6,1.0),text=f"已完成 {min(turn,6)} / 6 次操作")
    if not current["done"]:
        options=list(current["options"])
        if not options:
            st.error("没有可用选项，请返回规则或重新开始测试。");return
        with st.form(f"move_{g['id']}_{turn}"):
            choice=st.radio("请选择您的行动",range(len(options)),format_func=lambda i:options[i],index=None,key=f"move_choice_{g['id']}_{turn}")
            submitted=st.form_submit_button("确认操作",type="primary")
        if submitted:
            if choice is None:
                st.warning("请先选择行动。")
            else:
                try:
                    # Engine validates allowed choice; only accepted move mutates the session.
                    next_state=m.apply(gs["play"],choice)
                    after=m.view(next_state)
                    gs["play"]=next_state
                    s["events"].append({"game_id":g["id"],"type":"move","turn":turn,"choice":choice,"feedback":after["last"]})
                    st.rerun()
                except (ValueError,IndexError):
                    st.warning("该选项无法执行，请重新选择。")
        st.button("返回规则说明",key="dba_back_rules",on_click=set_stage,args=(s,"rules"))
        render_tutor(s,m,gs,public_board=current)
    else:
        st.success("已完成本游戏的互动目标。")
        render_tutor(s,m,gs,public_board=current)
        continue_button(s,"继续：规则理解题","quiz","dba_play_next")

def submit_quiz(s,g,gs):
    answers=[st.session_state.get(f"quiz_{g['id']}_{i}") for i in range(len(g["questions"]))]
    if any(x is None for x in answers):
        st.session_state.dba_quiz_warning=True
        return
    st.session_state.pop("dba_quiz_warning",None)
    score=sum(x==q["answer"] for x,q in zip(answers,g["questions"]))
    gs["quiz"]={"score":score,"n":len(answers),"answers":answers}
    s["events"].append({"game_id":g["id"],"type":"quiz","score":score,"n":len(answers)})
    set_stage(s,"handoff")

def render_quiz(s,m,gs):
    g=m.GAME
    st.header(g["title"]+" · 规则理解题")
    st.write("请根据刚才的学习和试玩独立选择答案。此阶段不提供AI辅助。")
    if st.session_state.pop("dba_quiz_warning",False):
        st.warning("请回答全部题目。")
    with st.form("quiz_"+g["id"]):
        for i,q in enumerate(g["questions"]):
            st.radio(f"{i+1}. {q['prompt']}",range(len(q["options"])),index=None,
                     format_func=lambda opt,q=q:q["options"][opt],key=f"quiz_{g['id']}_{i}")
        st.form_submit_button("提交并继续",type="primary",on_click=submit_quiz,args=(s,g,gs))

def finish_handoff(s,gid):
    s["events"].append({"game_id":gid,"type":"preview_handoff"})
    s["idx"]+=1
    set_stage(s,"intro" if s["idx"]<len(s["order"]) else "done")

def render_handoff(s,m):
    st.header(m.GAME["title"]+" · 问卷衔接")
    st.info("已完成当前游戏。正式研究问卷平台、链接、回传和同意机制尚未配置。本开发预览不会向外部问卷传输任何信息。")
    st.write("此页面仅为流程占位。测试结束后可继续下一款游戏。")
    st.button("完成问卷流程演练，继续",type="primary",width="stretch",key="dba_handoff_next",on_click=finish_handoff,args=(s,m.GAME["id"]))

def done(s):
    st.header("感谢您完成体验")
    st.success("三款游戏的开发预览流程均已完成。")
    st.caption("此处仅供研究者检查；没有保存正式参与者数据或发送外部问卷。")
    for gid in s["order"]:
        m=MODULES[gid];gs=s["games"][gid]
        info=m.view(gs["play"]); q=gs["quiz"]
        with st.container(border=True):
            st.markdown("**"+m.GAME["title"]+"**")
            a,b,c=st.columns(3);a.metric("已完成操作",info["turn"]);b.metric("理解题得分",f"{q['score']}/{q['n']}");c.metric("AI调用尝试",gs["attempts"])
    # Only test-only event summary and score metadata, not chat text or raw private state.
    report={"version":VERSION,"mode":"development_preview","test_only":True,"group":s["group"],"order":s["order"],
            "events":s["events"],"games":{gid:{"quiz":s["games"][gid]["quiz"],"attempts":s["games"][gid]["attempts"]} for gid in s["order"]}}
    st.download_button("下载本次预览测试记录（JSON）",data=json.dumps(report,ensure_ascii=False,indent=2),
                       file_name="DBA_preview_test.json",mime="application/json",key="dba_export")
    if st.button("开始新的测试",width="stretch",key="dba_reset"):
        restart()

css()
if setting("DBA_MODE","preview").lower()!="preview":
    st.error("正式研究模式尚未获准启用。仅允许开发预览。")
    st.stop()
password=setting("DBA_PREVIEW_PASSWORD","")
if password and not st.session_state.get("dba_authenticated"):
    st.title("研究者预览")
    with st.form("dba_access"):
        entered=st.text_input("预览访问密码",type="password")
        go=st.form_submit_button("进入")
    if go and hmac.compare_digest(entered.encode(),password.encode()):
        st.session_state.dba_authenticated=True
        st.rerun()
    elif go:
        st.error("密码不正确。")
    st.stop()
s=session()
render_header(s)
if s is None:
    preview_entry()
elif s["stage"]=="done":
    done(s)
else:
    gid=s["order"][s["idx"]]
    m=MODULES[gid]
    gs=game_state(s,gid)
    if s["stage"]=="intro":
        render_intro(s,m)
    elif s["stage"]=="rules":
        render_rules(s,m,gs)
    elif s["stage"]=="play":
        render_play(s,m,gs)
    elif s["stage"]=="quiz":
        render_quiz(s,m,gs)
    elif s["stage"]=="handoff":
        render_handoff(s,m)
    with st.sidebar:
        st.caption("仅开发预览 · 非正式实验")
        if st.button("结束并清除本次预览",key="dba_reset_sidebar"):
            restart()
