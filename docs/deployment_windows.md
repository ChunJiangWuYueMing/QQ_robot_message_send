# Windows 启动与联调手册

适用于在 Windows 本机启动本项目，并完成一次最小可用联调。本文档覆盖后端、前端、QQ 自动化探测、dry-run、真实发送验证与常见注意事项。

## 1. 适用前提

- 操作系统：Windows 10/11
- 本机已安装并登录桌面 QQ
- 已安装 Python 3.11+
- 已安装 Node.js 18+

## 2. 目录说明

- `frontend/`
  - Vue 3 + Vite + Element Plus 管理端
  - 已对接任务、审核、日志、统计、解析、联系人、系统设置、导出 API
- `automation/`
  - `qq_client_probe/`：本机 QQ 进程探测
  - `scripts/qq_adapter_runtime.py`：QQ 自动化运行时，支持 `probe` / `send`
- `scripts/`
  - `start_backend.ps1`：启动 FastAPI
  - `start_frontend.ps1`：启动前端 Vite
  - `probe_qq.ps1`：探测本机 QQ 客户端
  - `send_qq_dry_run.ps1`：执行一次 dry-run 消息发送

## 3. 依赖安装

### 3.1 后端依赖

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

### 3.2 前端依赖

```powershell
cd frontend
npm install
cd ..
```

### 3.3 自动化依赖

```powershell
pip install -r automation\requirements.txt
```

## 4. 后端启动

在项目根目录执行：

```powershell
.\scripts\start_backend.ps1
```

默认行为：

- 工作目录切换到 `backend/`
- 端口使用 `8000`
- API 前缀为 `/api`
- 默认 Basic Auth 为 `admin / admin`

健康检查地址：

```text
http://127.0.0.1:8000/health
```

如需修改配置，可在 `backend/` 下放置 `.env`，或设置 `QQ_SCHEDULER_` 前缀环境变量，例如：

- `QQ_SCHEDULER_DATABASE_URL`
- `QQ_SCHEDULER_ACCESS_USERNAME`
- `QQ_SCHEDULER_ACCESS_PASSWORD`
- `QQ_SCHEDULER_QQ_ADAPTER_BACKEND`
- `QQ_SCHEDULER_QQ_ADAPTER_IMPORT_PATH`
- `QQ_SCHEDULER_LLM_API_BASE`
- `QQ_SCHEDULER_LLM_API_KEY`
- `QQ_SCHEDULER_LLM_MODEL`

## 5. 前端启动

在项目根目录执行：

```powershell
.\scripts\start_frontend.ps1
```

默认前端地址：

```text
http://127.0.0.1:5173
```

前端“系统设置”页中可修改：

- 后端地址
- API 前缀
- Basic Auth 用户名与密码

首次登录建议先进入“系统设置”页，确认：

- 后端地址
- 鉴权账号密码
- 自动化模式
- 适配器导入路径
- 静默时段

## 6. QQ 自动化准备

### 6.1 探测 QQ 客户端

```powershell
.\scripts\probe_qq.ps1
```

输出会包含：

- 是否检测到 `qq.exe` 或 `qqnt.exe`
- 进程 PID
- 可能的 QQ 安装目录

### 6.2 dry-run 发送验证

```powershell
.\scripts\send_qq_dry_run.ps1 -Recipient "测试联系人" -Message "这是一条联调测试消息"
```

说明：

- dry-run 不会实际发送消息
- 仅校验 QQ 进程是否存在、参数是否完整

### 6.3 真实发送验证

真实发送入口位于：

```powershell
python -m automation.scripts.qq_adapter_runtime send --recipient "测试联系人" --message "测试消息" --live
```

当前实现特征：

- 仅面向 Windows 桌面 QQ
- 通过 `pywinauto` 定位 QQ 主窗口和聊天输入区域
- 成功执行后会在 `automation/runtime_artifacts/` 输出截图证据

注意：

- 真实发送属于高风险动作，建议先在测试联系人上验证
- 若要让后端调度链路调用真实桌面自动化，请先在“系统设置”页将 `automation_mode` 设为 `desktop_automation`

## 7. 当前已联通能力

前端已对接以下后端接口：

- `POST /api/tasks`
- `GET /api/tasks`
- `POST /api/tasks/{id}/submit-audit`
- `POST /api/tasks/{id}/approve`
- `POST /api/tasks/{id}/reject`
- `POST /api/tasks/{id}/execute-now`
- `GET /api/logs`
- `GET /api/stats/overview`
- `POST /api/parse/text`
- `POST /api/parse/image`
- `GET /api/contacts`
- `POST /api/contacts`
- `PUT /api/contacts/{id}`
- `DELETE /api/contacts/{id}`
- `GET /api/settings`
- `PUT /api/settings`
- `GET /api/export/send-logs`
- `GET /api/export/stats`

## 8. QQ 适配器装配说明

后端支持以下装配配置：

- `qq_adapter_backend`
- `qq_adapter_import_path`

默认真实实现导入目标：

- `automation.qq_client_probe.adapter:create_adapter`

前端“系统设置”页可直接编辑：

- 自动化模式：`stub` / `desktop_automation`
- 适配器导入路径

若要让后端调度链路调用执行者B的桌面自动化实现：

1. 启动后端时使用 `.\scripts\start_backend.ps1`
2. 该脚本会自动将项目根目录写入 `PYTHONPATH`
3. 在“系统设置”页将 `automation_mode` 设为 `desktop_automation`
4. 确认本机已安装 `automation/requirements.txt` 中依赖，并已登录桌面 QQ

## 9. 已完成的联调验证

已完成一次真实本机联调验证，记录来源见根目录 `B.md`：

- QQ 客户端形态：`qq.exe`
- `probe_qq.ps1`：成功
- `send_qq_dry_run.ps1`：成功
- `python -m automation.scripts.qq_adapter_runtime send --recipient "<测试联系人>" --message "<测试文本>" --live`：成功
- 成功截图证据：`automation/runtime_artifacts/qq-send-1777819736.png`

联调过程中已完成以下修正：

- 主窗口 PID 必须命中 QQ 进程列表
- 避免误命中标题包含 `QQ` 的非 QQ 窗口
- 不再将顶部“综合搜索”输入框误当作聊天输入框
- 改为以底部 `发送` 按钮为锚点定位聊天输入区域
- 增加“聊天记录中实际出现测试文本”这一成功判定条件

## 10. 常见注意事项

- QQ 自动化强依赖当前客户端版本和窗口结构，QQ 更新后可能需要重新联调
- 首次实发请只对测试联系人进行
- 若后端一直使用 `stub`，说明系统设置中的 `automation_mode` 未切到 `desktop_automation`
- 若后端无法导入真实适配器，优先检查：
  - `PYTHONPATH` 是否由 `start_backend.ps1` 正确注入项目根目录
  - `qq_adapter_import_path` 是否仍为 `automation.qq_client_probe.adapter:create_adapter`
  - 自动化依赖是否已安装
- 若图片/文本解析没有调用真实 provider，优先检查：
  - `llm_api_base`
  - `llm_api_key`
  - `llm_model`
  - `ocr_provider`
  - `llm_backend_path` / `ocr_backend_path`

## 11. 建议验收顺序

1. 启动后端并访问 `/health`
2. 启动前端并登录管理端
3. 在“系统设置”页确认后端地址、鉴权和自动化模式
4. 运行 `.\scripts\probe_qq.ps1`
5. 运行 `.\scripts\send_qq_dry_run.ps1`
6. 在前端创建一个测试任务并走完审核流
7. 使用测试联系人执行一次 live-send
8. 在“发送记录”与“统计总览”页确认结果，并导出 Excel
