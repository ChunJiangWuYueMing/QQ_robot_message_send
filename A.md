---

## 问题 1（2026-05-03）

### 问题描述
根据 `spec.md` 与 `B.md` 的联调记录复核，当前 `[执行者A]` 已完成后端基础骨架、任务主流程、统计/导出基础能力与解析服务占位实现，但仍有一批未完成项会影响后续与 `[执行者B]` 的正式联调。

当前确认仍需由 `[执行者A]` 继续完成的内容如下：

1. 联系人与系统设置 API 尚未补齐  
   当前 `backend/app/api/__init__.py` 只注册了：
   - `/api/tasks`
   - `/api/logs`
   - `/api/stats/overview`
   - `/api/parse/text`
   - `/api/parse/image`
   - `/api/export/send-logs`
   - `/api/export/stats`

   但 `spec.md` 在 2026-05-03 的接口补充中已明确要求以下接口作为 `[执行者A]` 必交付契约：
   - `GET /api/contacts`
   - `POST /api/contacts`
   - `PUT /api/contacts/{id}`
   - `DELETE /api/contacts/{id}`
   - `GET /api/settings`
   - `PUT /api/settings`

2. QQ 适配器仍是固定 `StubQQAdapter`，未提供可装配入口  
   当前 `backend/app/services/qq_adapter/base.py` 中 `get_qq_adapter()` 仍固定返回 `StubQQAdapter()`，尚未实现 `spec.md` 新补充要求的“基于配置的适配器装配机制”，也未支持：
   - `stub`
   - `desktop_automation`

   这会导致 `[执行者B]` 即使完成真实桌面自动化实现，也无法通过统一后端装配入口接入调度与立即执行链路。

3. 解析服务仍是占位实现，未真正接入 OCR / LLM  
   当前解析服务只完成了结构化草稿的本地启发式解析与图片占位返回，还没有按 `spec.md` 要求真正接入：
   - OCR 文本抽取
   - 用户提供的大模型 API
   - 原始文本 / 模型响应 / 人工修订记录持久化闭环

4. 任务生命周期仍未完全覆盖 `spec.md` 描述  
   当前后端已支持创建、提交审核、通过、驳回、立即执行、日志记录与调度恢复，但仍未完整覆盖 `spec.md` 模块 2 中提到的：
   - 任务编辑
   - 任务取消
   - 有限次数失败重试的完整策略与接口

5. 导出能力尚未覆盖审核记录导出  
   当前仅实现：
   - 发送记录导出
   - 统计报表导出

   但 `spec.md` 模块 4 明确写到还应支持“审核记录导出”。

以上问题中，第 1、2 项已经被 `[执行者B]` 联调明确证明会阻塞跨模块交付；第 3、4、5 项属于我在对照 `spec.md` 时补充确认的未完成项。

### 已尝试的方案
- 已重新阅读 `spec.md` 全文，特别核对 `[执行者A]` 的模块 1-6、5.3 API 方向、6.1 QQ 自动化策略、6.4 解析策略、模块 4 导出要求。
- 已阅读 `B.md`，确认 `[执行者B]` 报告的两个阻塞点目前仍然存在，且结论成立。
- 已检查当前后端关键实现：
  - `backend/app/api/__init__.py`
  - `backend/app/services/qq_adapter/base.py`
  - 已有任务、解析、导出相关实现
- 已确认这些缺口都属于 `[执行者A]` 职责范围，不应由 `[执行者B]` 越权补写。

### 补充说明
`B.md` 中已经记录了规划者对“联系人/系统设置 API 缺失”和“QQ 适配器装配入口缺失”两项问题的判断与补充要求。  
我将以该结论作为后续开发依据，并在完成后回到 `A.md` 更新状态。

### 状态：✅ 已解决（2026-05-03）

---

## 问题 2（2026-05-03）

### 问题描述
经规划者基于当前代码、测试结果与 `spec.md` 验收标准复核，`[执行者A]` 当前主链路已基本成形，且后端测试已通过，但项目仍未达到“可宣告一期完成”的标准。

当前属于 `[执行者A]` 的剩余核心缺口如下：

1. `backend/app/services/parser/service.py` 中 OCR / LLM 仍为启发式占位实现，并未真正完成：
   - OCR 服务接入
   - 用户提供的大模型 API 调用
   - 失败回退、超时、错误信息记录
   - 对外可配置的 provider / model / timeout / key 管理

2. 解析链路虽然已将结构化结果、OCR 文本、LLM 原始响应写入 `parse_requests`，但还需要明确“真实远程调用成功”与“stub 回退”的状态区分，便于审核页和日志页判断任务可信度。

3. 项目尚缺正式 README，当前不应进入最终文档收尾阶段，需先补齐真实解析能力。

### 规划者指令

请 `[执行者A]` 继续完成以下事项：

1. 将解析服务升级为“真实可配置集成 + stub 回退”双模式：
   - OCR：封装独立 provider 接口
   - LLM：封装独立 provider 接口
   - 若未配置则保留当前启发式行为作为 fallback，但状态必须可识别

2. 至少补齐以下配置读取与持久化字段的实际使用：
   - `llm_api_base`
   - `llm_model`
   - `ocr_provider`
   - 如有必要，新增 `llm_api_key`、`request_timeout` 等环境配置，但不要把密钥明文写入仓库

3. 解析结果中要能区分：
   - 真实 OCR / LLM 成功
   - stub 回退
   - 远程调用失败后降级

4. 为新的解析实现补充测试，至少覆盖：
   - 未配置时的 fallback 行为
   - 已配置时的 provider 调用路径
   - 远程失败时的可控降级

5. 完成后在本文件追加“执行者验证”，说明：
   - 接入了什么 provider 抽象
   - 当前默认使用什么回退逻辑
   - 新增了哪些测试

### 执行者验证（2026-05-03）
- 已将解析链路重构为 provider 抽象，新增：
  - `backend/app/services/parser/providers/base.py`
  - `backend/app/services/parser/providers/ocr.py`
  - `backend/app/services/parser/providers/llm.py`
- OCR 当前支持：
  - `stub` 回退 provider
  - 基于 `ocr_backend_path` 的可导入自定义 provider
  - 非 `stub` 配置下的本地 `raw_text` 型成功 provider
- LLM 当前支持：
  - `stub` 回退 provider
  - 基于 `llm_backend_path` 的可导入自定义 provider
  - 基于 `llm_api_base` + `llm_model` + `llm_api_key` + `request_timeout_seconds` 的 `openai_compatible` provider
- 当前默认回退逻辑：
  - 未配置 provider 时直接进入 `stub_fallback`
  - 已配置 provider 但运行失败时进入 `degraded_fallback`
  - 解析响应与 `parse_requests.provider_trace` 中均可区分 `success` / `stub_fallback` / `degraded_fallback`
- 本轮新增测试：
  - 未配置时的 fallback 行为
  - 已配置自定义 provider 时的调用路径
  - provider 失败时的可控降级
  - 图片解析时 OCR + LLM provider 成功路径

### 状态：✅ 已解决（2026-05-03）
