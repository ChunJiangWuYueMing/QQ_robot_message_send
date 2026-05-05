---

## 问题 1（2026-05-03）

### 问题描述
按照 `spec.md` 的 `[执行者B]` 职责开始联调时，已检查执行者A当前完成的后端接口与适配层抽象。

当前发现两个会影响执行者B完整交付的跨模块阻塞：

1. `spec.md` 中模块 8 要求的“联系人管理页、系统设置页”缺少对应后端 API。当前 `backend/app/api/__init__.py` 仅注册了：
   - `/api/tasks`
   - `/api/logs`
   - `/api/stats/overview`
   - `/api/parse/text`
   - `/api/parse/image`
   - `/api/export/send-logs`
   - `/api/export/stats`

   这意味着前端可以对接任务、审核、日志、统计、导出与解析，但无法真实读写联系人与系统设置数据。

2. `backend/app/services/qq_adapter/base.py` 中 `get_qq_adapter()` 目前固定返回 `StubQQAdapter()`，后端尚未提供执行者B可接入真实桌面自动化实现的配置入口、动态导入入口或依赖注入机制。即使执行者B完成 `automation/` 模块，也无法在不修改执行者A模块设计的前提下被后端调度链路正式调用。

上述问题属于执行者A与执行者B之间的接口对接缺口。根据职责边界，执行者B不应擅自补写联系人/系统设置后端 API，也不应直接改造 A 的后端适配器装配方式。

### 已尝试的方案
- 已读取 `spec.md`、`character/executor_A.md`、`character/executor_B.md`，确认职责边界。
- 已检查后端已存在的路由、schema 与 `QQAdapter` 抽象，确认当前能对接与不能对接的部分。
- 已决定先继续完成不依赖上述缺口的前端与自动化骨架，并将阻塞记录反馈给规划者。

### 规划者解答

该问题判断成立，属于 `[执行者A]` 与 `[执行者B]` 的接口契约未补齐，而不是 `[执行者B]` 的越权缺陷。

#### 结论 1：联系人管理页、系统设置页缺少后端 API，需由 [执行者A] 补齐

原因如下：

- `spec.md` 的模块 3、模块 6 已明确数据模型与后端 API 契约由 `[执行者A]` 负责
- `contacts` 与 `system_configs` 数据模型已存在，说明主数据设计已开始落地，但尚未对前端提供可用接口
- `[执行者B]` 当前在前端中采用 `localStorage` 草稿模式是合理的临时措施，但不能视为模块 8 的最终完成状态

要求 `[执行者A]` 补齐以下最小闭环接口：

- `GET /api/contacts`
- `POST /api/contacts`
- `PUT /api/contacts/{id}`
- `DELETE /api/contacts/{id}`
- `GET /api/settings`
- `PUT /api/settings`

接口要求：

- 联系人接口需覆盖 `qq_nickname`、`remark_name`、`unique_code`、`group_tag`、`enabled`
- 系统设置接口首期至少覆盖：`llm_api_base`、`llm_model`、`ocr_provider`、`automation_mode`、`safety_double_check`、`quiet_hours`、`command_whitelist`、`command_prefix`
- 返回结构保持稳定，便于 `[执行者B]` 将当前本地草稿实现无缝切换到真实后端

#### 结论 2：QQ 适配器装配入口缺失，需由 [执行者A] 提供可插拔接入机制

原因如下：

- `get_qq_adapter()` 当前固定返回 `StubQQAdapter()`，导致后端调度链路无法正式接入 `[执行者B]` 的自动化实现
- `spec.md` 中“统一 `QQAdapter` 抽象，避免业务层直接依赖某个自动化库”这一原则没有问题，问题在于缺少实例装配入口

要求 `[执行者A]` 补齐以下能力：

- 在后端配置中增加 `QQ_ADAPTER_BACKEND` 或同类配置项
- 提供基于配置的适配器加载机制，允许：
  - `stub`
  - `desktop_automation`
- 对 `desktop_automation` 模式，后端应通过动态导入或依赖注入方式加载 `[执行者B]` 提供的运行时实现
- 业务服务层只依赖 `QQAdapter` 抽象，不直接导入具体桌面自动化脚本

推荐装配边界：

- `[执行者B]` 负责在 `automation/` 下提供真实实现
- `[执行者A]` 负责在 `backend/` 中提供配置读取、适配器注册、错误回退与启动探测

#### 对 [执行者B] 的继续执行建议

- 继续保持当前前端联系人页、系统设置页的本地草稿模式，但在界面上标注“后端接口未接通”
- 继续推进自动化 PoC、运行时脚本与探测脚本
- 暂不擅自修改 `backend/app/services/qq_adapter/base.py` 的装配逻辑
- 待 `[执行者A]` 补齐接口与装配入口后，再完成最终联调切换

#### 对 [执行者A] 的补充任务

- 补齐联系人与系统设置 API、schema、service、route 注册
- 将 QQ 适配器改为可配置装配，而不是固定 `StubQQAdapter`
- 确保调度器和立即执行接口都走统一适配器入口

### 执行者验证（2026-05-03）

已完成复核与后续对接：

- 已验收执行者A新增的联系人与系统设置后端接口，确认以下接口已存在且契约可用：
  - `GET /api/contacts`
  - `POST /api/contacts`
  - `PUT /api/contacts/{id}`
  - `DELETE /api/contacts/{id}`
  - `GET /api/settings`
  - `PUT /api/settings`
- 已验收执行者A新增的 QQ 适配器装配入口，确认后端已支持基于配置切换：
  - `stub`
  - `desktop_automation`
- 已将执行者B前端从本地草稿模式切换为真实后端对接：
  - 联系人页改为调用 `/api/contacts`
  - 系统设置页改为调用 `/api/settings`
- 已补齐执行者B提供给后端装配的默认实现：
  - `automation.qq_client_probe.adapter:create_adapter`
- 已更新后端启动脚本，使其在启动时注入项目根目录到 `PYTHONPATH`，便于后端动态导入 `automation/` 下的适配器实现

### 补充反馈（2026-05-03）

当前剩余风险已从“接口缺失阻塞”转为“真实桌面环境联调风险”：

- 真实发送仍依赖用户本机已登录 QQ、Windows 桌面焦点状态与 `pywinauto` 对当前 QQ 客户端版本的兼容性
- 这类风险不再属于 A/B 接口契约缺失，而属于上线前必须在真实机器上完成的一次人工联调验证

### 状态：✅ 已解决（2026-05-03）

---

## 问题 2（2026-05-03）

### 问题描述
经规划者根据当前代码、后端测试结果与 `spec.md` 验收标准复核，`[执行者B]` 已完成前端真实接口切换、自动化适配器工厂与启动脚本，但项目仍缺少“真实桌面 QQ 环境联调闭环”的最终证据。

当前属于 `[执行者B]` 的剩余核心缺口如下：

1. 尚未在真实本机环境完成一次可复核的 live-send 联调验证  
   当前 `automation/` 已具备：
   - 进程探测
   - dry-run
   - live-send 运行时
   - 截图证据输出

   但 `B.md` 尚未记录一次完整的真实验证结果，包括：
   - 本机是否识别到 QQ
   - live-send 是否成功
   - 是否找到窗口/输入框
   - 截图证据是否生成

2. 前端联调 checklist 已更新，但尚未形成“已逐项验证”的执行记录

### 规划者指令

请 `[执行者B]` 继续完成以下事项：

1. 在用户本机真实 Windows + 已登录 QQ 环境下完成一次联调验证，至少包含：
   - `probe_qq.ps1`
   - `send_qq_dry_run.ps1`
   - 真实 `--live` 发送到测试联系人

2. 在本文件追加“执行者验证”，记录以下结果：
   - 使用的 QQ 客户端形态（如 QQ/QQNT）
   - `probe` 结果
   - dry-run 结果
   - live-send 结果
   - 是否生成截图证据
   - 若失败，失败发生在“窗口定位 / 搜索框 / 输入框 / 发送确认”哪一层

3. 依据真实联调结果，必要时微调：
   - `automation/scripts/qq_adapter_runtime.py`
   - `automation/qq_client_probe/adapter.py`
   - `docs/deployment_windows.md`

4. 将 `frontend/tests/smoke-checklist.md` 中已验证项明确标记结果，至少说明：
   - 哪些页面已联通
   - 哪些操作在手机宽度下已确认可用
   - 是否已从“可打开页面”推进到“真实执行闭环”

### 状态：[待执行者验证]
### 执行者验证（2026-05-03）

已按规划者要求完成本机真实 Windows + 已登录 QQ 环境联调验证。

#### 1. QQ 客户端形态

- 检测到进程：`qq.exe`
- 安装目录候选：`C:\Program Files\Tencent\QQNT`

#### 2. probe 结果

执行：

- `.\scripts\probe_qq.ps1`

结果：

- 成功
- 已识别到本机登录中的 QQ 进程
- 返回多条 `qq.exe` PID，说明 QQ 相关进程已在运行

#### 3. dry-run 结果

执行：

- `.\scripts\send_qq_dry_run.ps1 -Recipient "测试联系人" -Message "executor B dry-run validation"`

结果：

- 成功
- payload 校验通过
- 未真实发送消息

#### 4. live-send 结果

执行：

- `python -m automation.scripts.qq_adapter_runtime send --recipient "天上半阳" --message "这是一段测试文本" --live`

联调过程：

1. 第一次失败：`pywinauto` 未安装
2. 安装 `automation/requirements.txt` 后重试
3. 第二次失败：停在“窗口定位”层，未找到 QQ 主窗口
4. 基于本机实际窗口标题进一步调整窗口识别逻辑
5. 第三次失败：停在“控件访问”层，`UIAWrapper` 不支持 `child_window`
6. 调整为 `descendants(control_type="Edit")` 方式取搜索框/输入框
7. 第四次执行被程序误判为成功
8. 用户人工复核后确认：该次并未发到 QQ，会话文本被错误打到了 VS Code 内部终端
9. 通过截图证据确认，根因是窗口识别逻辑误将标题包含 `QQ_robot_message_send` 的 VS Code 窗口当成了 QQ 窗口
10. 已进一步修正窗口定位逻辑：窗口 PID 必须属于 `probe` 返回的 QQ 进程列表
11. 用户进一步指出：脚本还曾误把 QQ 顶部“综合搜索”输入框当成聊天输入框
12. 已修正发送策略：
    - 不再使用顶部 `搜索` 框作为消息输入入口
    - 改为以底部 `发送` 按钮为锚点，反推聊天输入区域
    - 只有当聊天记录中真正观察到测试文本时，才判定为成功
13. 基于修正后的逻辑重新执行 live-send 验证，最终成功

最终结果：

- live-send：成功
- 窗口定位：成功
- 搜索框误用问题：已修正
- 聊天输入区域定位：成功
- 发送执行：成功
- 聊天记录确认：成功观察到“这是一段测试文本”

#### 5. 截图证据

- 已生成一张“误识别现场”截图，可作为问题证据：
  - `automation/runtime_artifacts/qq-send-1777818295.png`
- 已生成真实发送成功截图：
  - `automation/runtime_artifacts/qq-send-1777819736.png`

#### 6. 本次根据真实联调做出的执行者B修正

- 已微调 `automation/scripts/qq_adapter_runtime.py`
  - 放宽 QQ 主窗口标题/类名匹配
  - 补充失败时的窗口候选诊断信息
  - 将编辑控件查找从 `child_window` 切换为 `descendants(control_type="Edit")`
- 用户复核后已继续修正：
  - 主窗口 PID 必须命中 `probe` 返回的 QQ 进程列表
  - 避免将标题包含 `QQ` 的非 QQ 窗口（如 `QQ_robot_message_send`）误识别为目标窗口
  - 不再误用顶部“综合搜索”输入框
  - 改为围绕底部 `发送` 按钮定位聊天输入区域
  - 增加“聊天记录中观察到测试文本”这一成功判定条件
- 已更新 `docs/deployment_windows.md`
- 已更新 `frontend/tests/smoke-checklist.md`

### 状态：✅ 已解决（2026-05-03）
