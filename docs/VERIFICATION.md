# Verification · 2027-01-01

- Three separate cloud development reviewers implemented the pure deterministic engines from the official rulebooks. Exhaustive integration tests exercise **594 Nyakuza + 64 Sheriff + 36 Peanuts = 694 terminal paths**, immutable state transitions, legal choices, 6-turn completion and quiz schema.
- Independent reviewer ran full AppTest with both assigned modes and mocked DeepSeek, reviewed official rules, access restrictions, protected knowledge payload, research limits. Findings addressed: all questions four options; removed cultural-distance/purchase-intention cue before later games; corrected Peanuts refill and Nyakuza bid labels; replaced starter README; documented preview-only boundaries.
- AI tests exercise the configured model string, JSON parsing, source allowlist, follow-up messages, personal-information filtering, refusal of missing key. **Mock results are not evidence that the real provider works.** The researcher reports the deployed Streamlit Secrets already configured. Deployment and a synthetic live rule-question test are recorded separately.
- No participant recruitment or persistent research collection; no claim that simplified six-turn encounters fully reproduce retail game.

### v2 · 实物道具概念图与规则插图
- v1 主线已在部署的 Streamlit 测试：Peanuts 最高数字平局的自由提问获得真实 DeepSeek 回复及规则依据；出牌后分数、手牌与对手公开状态正确更新。
- v2 由三位并行游戏专员独立绘制十二张规则图，每款四张。再次独立审核对照官方规则书，核实道具、布局、机制、货物数值以及两组材料一致性。三款游戏增补三个 AI 概念图，标注其非原版实物和非正式开局，并以网页标签说明部件。
- 13项自动化测试通过；包括 AI/control 全流程、所有终局路径、图片 manifest 与资源、分组规则页渲染、AI问答保护。正式招募前仍须审核正式刺激图、移动端与外链控制。
