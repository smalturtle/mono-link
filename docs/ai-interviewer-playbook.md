# AI 面试官项目 — 逐步 playbook（问答 / 预期 / 验收）

> 目标：练 **快速学习 + 指挥 AI**；产物是 **通用 AI 模拟面试官**（单题打分 + 引用原话 + 1 追问）。  
> 仓库内已加项目 Skill：`.cursor/skills/ai-interviewer-build/SKILL.md`

---

## 工具分工（别重复造轮子）

| 阶段 | 用什么 | 作用 | 注意 |
|------|--------|------|------|
| 0 想法还虚 | **`/grill-me`**（Matt Pocock，个人 skill） | 一次一问，把 v1 边界问到能写 contract | **新开对话**；不写代码、不改仓库 |
| 0b 可选 | **`/onboard`** → Start a new project | 产出 Project seed，建议 Plan | 只 handoff，不替你实现 |
| 1 架构与里程碑 | **Plan 模式** | 目录、API、里程碑、不做清单 | Plan **只出方案**；满意后 **新开 Agent 对话** 写代码 |
| 2 固化流程 | **`/create-skill`** 或项目内 `ai-interviewer-build` | 以后每次改代码都按同一顺序 | 项目 Skill 已在本仓库 |
| 3 长任务 | **`/goal …`** | 追到 v0 验收点 | 目标必须可验证（curl / pytest / eval） |
| 4 有代码后对齐 | **`grill-with-docs`**（可选，同仓库） | 读代码 + ADR，防架构漂移 | v0 没有代码前不用 |
| 5 前端壳 | **anthropics `web-artifacts-builder`**（可选） | Web 演示页 | 评分逻辑仍在后端，不在前端 |
| 6 学 Skill 本身 | **`learn-skill-method`**（你已有） | 维护自己写的 Skill | 不是搭项目用 |

安装 `grill-me`（若尚未安装）：

```bash
npx skills add https://github.com/mattpocock/skills --skill grill-me
# 或手动：clone 后 cp skills/productivity/grill-me ~/.cursor/skills/grill-me
```

装好后 **重启 Cursor 或新开 Agent**，输入 `/grill-me` 应出现在 skill 列表。

---

## 总流程（7 步，约 2～3 周业余）

```text
Step 0  grill-me 定 v1
Step 1  Plan 出架构与里程碑
Step 2  你写 contract + 2 份样例 + 人工分
Step 3  Agent 脚手架 + POST /grade
Step 4  Validator + pytest
Step 5  反例改 contract + failure-log
Step 6  eval 回归集 + eval_run
Step 7  演示页 + 自述 + 面试稿
```

---

## Step 0：`/grill-me` 对齐 v1（约 30～60 分钟）

### 你要提供

- 一段话：通用 AI 面试官，单题文字，结构化打分 + 1 追问；练 AI 协作；技术倾向 FastAPI + LangChain。
- 明确 **不要**：RAG、多 Agent、语音、无限聊天。

### 怎么问（复制开新对话）

```text
/grill-me

我想做通用 AI 模拟面试官。v1：选题 → 用户文字作答 → 四维分 + 必须引用原话的扣分理由 + 只追问最低分那一维。
主要目的是练我给 AI 下任务和回归验收，不是堆功能。
技术倾向 Python FastAPI + LangChain structured output，temperature=0。
请逐条拷问我，直到 v1 边界、四维定义、失败场景、第一里程碑都清楚。
```

### 预期产出

- 你认可的一页 **Project seed**：Goal / First workflow / First milestone。
- 决策记录：模型用哪家、几轮对话、追问是否 v1 只做 1 次。

### 验收标准

- [ ] 能用 30 秒说清 v1 **做啥、不做啥**
- [ ] 四维各有一句定义（structure / depth / accuracy / relevance 或你定的名字）
- [ ] 第一里程碑 ≤「contract + curl 能打分」，不含 Vue

### 注意点

- **不要**在本对话里让 Agent 写代码；结束后再开 **Plan** 或 **Agent**。
- grill-me **一次只问一题**；你简短答，别长篇让 AI 代劳。

---

## Step 1：Plan 模式 — 架构与里程碑（约 20 分钟）

### 模式

Cursor 切 **Plan**（或 onboard handoff 里选 Switch to Plan）。

### 怎么问

```text
根据下面 Project seed，给出 ai-interviewer 的 v0 技术方案：
- 模块化单体：FastAPI + LangChain + JSON 题库 + eval 脚本
- 列出目录树、POST /grade 请求响应、GradeResult 字段、Validator 规则清单
- 分 3 个 milestone，每个有可运行验收命令
- 不要写实现代码

[粘贴 Step 0 的 Project seed]
```

### 预期产出

- 目录树、`POST /grade` 契约、Milestone M1/M2/M3。

### 验收标准

- [ ] Plan 里 **没有** RAG/Agent（若有，要求删再出 Plan）
- [ ] M1 = contract + 最小 API；M2 = validator + 2 样例；M3 = eval 10 条

### 注意点

- Plan 过长时：要求「只保留 v0，v1.1 放附录一行」。
- **满意后新开 Agent 对话** 实现 M1；避免在同一线程又 Plan 又写码又改需求。

---

## Step 2：你写 contract + 样例（约 1～2 小时，**必须手写**）

### 你要提供（给下一步 Agent）

1. `prompts/contract-v1.md`（≤30 行：维度、封顶分、追问规则、禁止编造）
2. 一题「介绍一个项目」：**好答** + **虚答**（各 150～300 字）
3. 两段的 **人工四维分**（整数 0～5）

### 怎么问 AI（只整理，不代写分数）

```text
请把我下面的 contract 整理成给 LLM 的 system prompt，并检查：
- 虚答是否在 depth/relevance 上应 ≤2
- 是否缺「quote 必须来自回答原文」
不要写代码。若 contract 有漏洞请指出，不要擅自删我的禁止项。

[粘贴 contract + 好答 + 虚答 + 你的人工分]
```

### 预期产出

- 定稿 `contract-v1.md`；AI 列出虚答预期分区间（与你人工分一致）。

### 验收标准

- [ ] 虚答 **不能** 在 depth 上「合理」到 4 分
- [ ] contract 含：**无具体细节 depth≤2**、**追问=最低分维**、**禁止虚构经历**

### 注意点

- **人工分必须你填**；AI 填的分不能当面试证据。
- 样例内容必须 **真实或你改到真实**；否则后面 eval 没意义。

---

## Step 3：M1 — 脚手架 + `POST /grade`（Agent 模式，约 2～4 小时）

### 你要提供

- Plan 里的目录树（或让 Agent 读 `docs/ai-interviewer-playbook.md`）
- `contract-v1.md` 全文
- `.env.example` 变量名：`OPENAI_API_KEY` 或 `DASHSCOPE_API_KEY`、模型名
- 说明：「遵循项目 Skill `ai-interviewer-build`，禁止 Agent/RAG」

### 怎么问

```text
在 mono-link 下新建 ai-interviewer/，实现 Milestone M1：
1. FastAPI POST /api/v1/grade { questionCode, answer }
2. LangChain：system=contract-v1.md，user=题干+回答，structured output → Pydantic GradeResult
3. temperature=0，失败重试 1 次
4. 本地 questions.json 一题
5. README：如何 uvicorn 启动、curl 示例

不要 Validator、不要前端、不要 Docker。
实现后你自己 curl 虚答，把 JSON 贴出来。
```

### 预期产出

- 能 `curl` 返回合法 JSON；`reasons[].quote` 字段存在。

### 验收标准

- [ ] `curl` 好答、虚答 **各 1 次**，保存 `artifacts/grade-good.json`、`grade-fluff.json`
- [ ] 虚答若 depth≥3 → **记录到 `docs/failure-log.md`**（第一版失败，正常）

### 注意点

- Agent 若先写「面试官人设」长 prompt：**贴 contract 要求重做**。
- **同一对话**只做 M1；M2 可新对话，附带两个 JSON 路径。

---

## Step 4：M2 — Validator + pytest（约 1～2 小时）

### 怎么问

```text
实现 validate(grade: GradeResult, answer: str)：
- quote 必须是 answer 子串
- followup_dimension 等于 scores 最低维（并列：depth > accuracy > structure > relevance）
- 若 reason 指出无具体细节，depth 封顶 2
写 pytest，用 grade-fluff.json 作 fixture，虚答 depth 必须 ≤2（若模型高了由 validator cap）
```

### 验收标准

- [ ] `pytest` 全绿
- [ ] 故意改坏 quote，测试必须失败

### 注意点

- Validator 是 **你的工程含金量**；别让 AI 说「靠 prompt 就行」。

---

## Step 5：反例改 contract（约 1 小时，**你要留记录**）

### 怎么问（禁止「更专业一点」）

```text
虚答 curl 结果如下，depth=4，违反 contract。
请只改 contract-v1.md 最少句子，并说明改了哪一条、预期虚答 depth 上限。
不要改代码，我先审 contract diff。

[粘贴 grade-fluff.json]
```

审完后再：

```text
contract 已更新为 v2，请同步 chain 引用的文件并再 curl 虚答/好答，对比 v1 JSON。
```

### 验收标准

- [ ] `failure-log.md` 至少 1 条：**现象 → 原因 → contract 改句 → 前后对比**
- [ ] 虚答 depth **≤2**（模型或 validator）

---

## Step 6：M3 — eval 回归（约 3～5 小时）

### 你要提供

- `eval/eval_set.json`：≥10 条，含 `human_scores`、`is_fluff`

### 怎么问

```text
写 eval/eval_run.py：对 eval_set 每条调 grade API，输出 CSV：
id, |depth_human-depth_model|, fluff且depth_model>=3 的条数
不要改 scoring。README 写如何 python eval/eval_run.py
```

### 验收标准

- [ ] 改 contract 前后 **各跑一遍**，结果存 `docs/eval-v1.md`、`eval-v2.md`
- [ ] 你能说：**平均分差多少、空话被打高几条**

### 注意点

- 固定 **同一模型、temperature=0**；换模型要新 baseline。

---

## Step 7：演示 + 面试叙事（约 2～4 小时）

### 可选：Vue 或 `web-artifacts-builder`

```text
Vue3 单页：选题、textarea、展示四维分与高亮 quote、显示 followup。
只调 POST /grade，前端不算分。
```

### 自述验收

- [ ] 自己答一题实习/project，看 followup 是否打在 **最低维真实缺口**
- [ ] 60 秒稿能讲：**contract、虚答失败、改 contract、eval 对比**（不是 LangChain API）

---

## 提问模板速查

| 场景 | 模板 |
|------|------|
| 只要方案 | 「给出方案与里程碑，**不要写代码**」 |
| 按合同实现 | 「必须满足 contract 每条；做不到请指出，**不要删字段**」 |
| Debug | 「期望 X，实际 Y，相关文件 Z，**最小 diff**」 |
| 防膨胀 | 「删掉 Agent/RAG/memory/多轮，列出删了啥」 |
| 改 prompt | 「只改 contract **N 句**，附虚答 JSON，**先不改代码**」 |

---

## Cursor Plan / Agent 使用注意

1. **Plan ≠ 实现**：Plan 结束 → **新 Agent 对话** 写码。  
2. **一对话一里程碑**：M1 写完再 M2，减少 context 污染。  
3. **grill-me 与写码分离**：grill 对话里不要 `@codebase` 大改。  
4. **Skill 自动触发**：描述里含 mock interview / contract / eval 时会读 `ai-interviewer-build`。  
5. **`/goal`**：例 `/goal ai-interviewer M1：curl 虚答返回 JSON 且 failure-log 已记录`  
6. **密钥**：只 `.env`，不进 Git；Agent 提交前你看 `git status`。

---

## 交付物清单（面试前自检）

- [ ] `prompts/contract-v*.md`
- [ ] `docs/failure-log.md`（≥2 条 AI 犯错与改法）
- [ ] `docs/eval-v*.md` 或 CSV
- [ ] `eval/eval_set.json`（人工分）
- [ ] 能 live demo：`curl` 或 Vue
- [ ] 60 秒 + 3 分钟版本口述稿（自己写）

---

## 下一步（你现在就做）

1. **新开对话** → `/grill-me` + 上文 Step 0 粘贴块  
2. 结束后 **Plan** → Step 1 粘贴块  
3. 手写 Step 2 的 contract + 两答 + 人工分  
4. **新 Agent** → Step 3 粘贴块（或 `@docs/ai-interviewer-playbook.md 从 Step 3 开始`）
