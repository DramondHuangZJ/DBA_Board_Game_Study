# CityU DBA · Board Game Study / 桌游互动体验研究

独立的简体中文 Streamlit 研究开发预览，与 UMinho PhD 主实验项目及其数据完全分离。当前三款实际 CMON 发布的游戏：Nyakuza（日本文化参照）、Sheriff of Nottingham 2nd Edition（英国文化参照）、Peanuts Talent Show!（美国漫画文化参照）。国家代码 JP/GB/US 是研究者元数据，不在参与者流程中强制标注。国家层面的文化距离不是参与者的感知文化距离，不能由三个游戏间差异直接得出文化距因果效应。

## 启动与测试

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q
.venv/bin/python -m streamlit run app.py
```

### 体验流程

开始开发预览 → 三款游戏随机排列 → 产品介绍及等布局的游戏标识 → 中文规则图解 → 六次交互式规则演练 → 五道四选一理解题 → 问卷衔接预览 → 下一款游戏 → 测试结果。可选择 AI 组、无 AI 组或随机分组。视觉组件为研究者绘制示意，无原版人物美术及棋盘复制。规则学习页按相同布局展示每款游戏一张标注部件的 AI 概念图和四张原创道具、地图／桌面布局、卡牌及关键物件图，并提供出版社产品页链接以便预览核对实物；插图不等同原版产品照片，不复制原版人物美术或完整地图。三种六轮演练各有明确的简化范围，不是商业版完整对局，也不声称六轮得分就是正式胜负。完整规则的事实来自各官方规则书。

## DeepSeek AI 游戏教练

现有 Streamlit Secrets 直接兼容：
```toml
AI_HELPER_ENABLED = true
DEEPSEEK_API_KEY = "在私密Secrets中配置"
DEEPSEEK_MODEL = "deepseek-flash"
DBA_MODE = "preview"
```
不将真实密钥写入任何源代码、日志或 Git。环境变量优先于 Secrets。建议在公共开发预览使用独立的 `DBA_PREVIEW_PASSWORD`（可选，不设时为公开预览）。选择 AI 测试组，进入规则或试玩页面，输入任意当前游戏规则问题并继续追问。AI 接口与 PhD 一致：固定 DeepSeek HTTPS chat completions、禁用 thinking、JSON 答复及规则依据编号校验、最多4轮上下文。AI不代替用户操作、不允许在理解题及问卷阶段使用；每游戏每会话最多20次尝试，3秒冷却，运行进程全局60次/小时防滥用（不是账号级硬支出限额）。问题及有限可见试玩状态可能传至 DeepSeek；请勿输入个人信息。严禁正式招募前调用真实参与者数据。

## 研究边界

- 本网站为开发预览；任何 collection 模式均被拒绝。没有正式数据采集/数据库持久化/真实问卷跳转，也没有自动上传参与者记录或 chat 日志。当前会话只保留内存状态；仅在测试完成时提供合成测试记录下载。
- 真实研究开启前须明确 CityU 批准的协议、随机化/样本量、实际暴露时长、等效难度、游戏IP/使用权（尤其 Peanuts）、外部问卷回传、数据管理与持久化、隐私告知和 DeepSeek 数据处理，以及独立的预检。当前随机化只用于测试，不是正式平衡分配器；公开仓库含练习题参考答案，不用于正式计分题。
- 本实现不修改 PhD 研究网站、数据库、参与者或 Secrets。
- 见 [来源和研究决策](docs/STIMULI_AND_SCOPE.md)。

## Streamlit Community Cloud

Repository: `DramondHuangZJ/DBA_Board_Game_Study`, branch `main`, entry `app.py`. Existing deployed app can pull the new revision. Do not place keys into GitHub.
