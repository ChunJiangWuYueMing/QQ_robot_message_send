# QQ 定时消息调度与审核系统

一个运行在 Windows 本机上的 QQ 消息调度系统。它连接本机已登录的桌面 QQ，支持定时发送、人工审核、发送日志、统计导出，以及通过文本/图片解析生成待审核任务。

## 当前状态

截至 2026-05-05，项目一期 MVP 已基本闭环：

- 后端测试通过：`11 passed`
- A 侧已完成任务、审核、统计、导出、联系人、系统设置、解析 provider 抽象与 QQ 适配器装配
- B 侧已完成前端管理端、QQ 自动化运行时、本机真实 QQ 联调与截图证据留存

当前仍需注意的边界：

- QQ 自动化依赖 Windows 本机桌面环境、已登录 QQ，以及当前 QQ 客户端控件结构
- OCR / LLM 虽已支持真实 provider 接入与降级回退，但默认仍可在未配置时回退到 `stub`

## 核心功能

- 定时向指定联系人发送指定消息
- 人工审核自动生成的发送任务
- 发送日志查询与按时间维度统计
- Excel 导出发送记录、统计报表、审核记录
- 文本解析生成任务草稿
- 图片 OCR + LLM 解析生成任务草稿
- 手机浏览器可操作的 Web 管理端
- 可配置的 QQ 自动化装配模式：`stub` / `desktop_automation`

## 项目结构

```text
QQ_robot_message_send/
├─ backend/                # FastAPI + SQLAlchemy + APScheduler
├─ frontend/               # Vue 3 + Vite + Element Plus
├─ automation/             # Windows QQ 自动化与探测脚本
├─ scripts/                # 一键启动和联调脚本
├─ docs/                   # 部署/启动文档
├─ spec.md                 # 项目规划文档
├─ A.md                    # 执行者A记录
└─ B.md                    # 执行者B记录
```

## 技术栈

- 后端：Python、FastAPI、SQLAlchemy、APScheduler
- 前端：Vue 3、Vite、Element Plus、Pinia
- 自动化：pywinauto、psutil
- 存储：SQLite 默认可跑通，生产建议切 MySQL
- 导出：openpyxl

## 运行要求

- Windows 10/11
- 本机已安装并登录桌面 QQ
- Python 3.11+
- Node.js 18+

## 快速开始

### 1. 安装后端依赖

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

### 2. 安装前端依赖

```powershell
cd frontend
npm install
cd ..
```

### 3. 安装 QQ 自动化依赖

```powershell
pip install -r automation\requirements.txt
```

### 4. 启动后端

```powershell
Copy-Item backend\.env.example backend\.env
.\scripts\start_backend.ps1
```

- 默认地址：`http://127.0.0.1:8000`
- 健康检查：`http://127.0.0.1:8000/health`
- 默认 Basic Auth：`admin / admin`

### 5. 启动前端

```powershell
.\scripts\start_frontend.ps1
```

- 默认地址：`http://127.0.0.1:5173`

### 6. QQ 环境探测

```powershell
.\scripts\probe_qq.ps1
```

### 7. dry-run 验证

```powershell
.\scripts\send_qq_dry_run.ps1 -Recipient "测试联系人" -Message "这是一条联调测试消息"
```

## 关键配置

后端使用 `.env` 和 `QQ_SCHEDULER_` 前缀环境变量读取配置，核心项包括：

- `QQ_SCHEDULER_DATABASE_URL`
- `QQ_SCHEDULER_ACCESS_USERNAME`
- `QQ_SCHEDULER_ACCESS_PASSWORD`
- `QQ_SCHEDULER_QQ_ADAPTER_BACKEND`
- `QQ_SCHEDULER_QQ_ADAPTER_IMPORT_PATH`
- `QQ_SCHEDULER_LLM_API_BASE`
- `QQ_SCHEDULER_LLM_API_KEY`
- `QQ_SCHEDULER_LLM_MODEL`
- `QQ_SCHEDULER_OCR_PROVIDER`
- `QQ_SCHEDULER_LLM_BACKEND_PATH`
- `QQ_SCHEDULER_OCR_BACKEND_PATH`
- `QQ_SCHEDULER_REQUEST_TIMEOUT_SECONDS`

默认情况下：

- 数据库使用 `sqlite+pysqlite:///./backend/app.db`
- QQ 适配器模式为 `stub`
- QQ 自动化导入路径为 `automation.qq_client_probe.adapter:create_adapter`

## 验证情况

截至 2026-05-05，已确认：

- 后端测试通过：`pytest backend/tests -q`
- 文本/图片解析链路支持 provider 抽象、真实 provider 接入与 fallback
- 前端已对接任务、审核、日志、统计、联系人、系统设置、导出接口
- 执行者B已在真实 Windows + 已登录 QQ 环境完成：
  - `probe_qq.ps1`
  - `send_qq_dry_run.ps1`
  - live-send 实发验证

## 已知限制

- QQ 桌面自动化强依赖当前客户端版本和控件树，升级 QQ 后可能需要重新校准定位逻辑
- 手机端当前是响应式 Web 管理端，不是原生 App
- QQ 聊天指令控制属于预留扩展，不是一期主入口

## 相关文档

- 启动手册：[docs/deployment_windows.md](/d:/study%20space/QQ_robot_message_send/docs/deployment_windows.md)
- 规划文档：[spec.md](/d:/study%20space/QQ_robot_message_send/spec.md)
- A 侧执行记录：[A.md](/d:/study%20space/QQ_robot_message_send/A.md)
- B 侧执行记录：[B.md](/d:/study%20space/QQ_robot_message_send/B.md)
