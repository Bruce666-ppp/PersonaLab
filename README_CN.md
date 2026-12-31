# PersonaLab — AI UX Testing Agent

**Different minds. Better experiences.**

PersonaLab 用真实 Chromium 验证网页上的任务路径。你可以编写行为假设、比较不同策略、查看过程截图，再决定哪些问题值得找真实用户验证。当前版本为 **2.2.0-alpha.1 预览版**。本地应用默认英文，可切换简繁中文，独立产品站提供英文介绍及标注为 Sample data 的交互示例。

[English](README.md) · [架构图](docs/02-architecture.md) · [验收记录](docs/05-verification.md) · [安全边界](SECURITY.md)

[官网](https://bruce666-ppp.github.io/PersonaLab/) · [模拟演示](https://bruce666-ppp.github.io/PersonaLab/#demo) · [Windows 操作指南](USER_GUIDE.md)

[V2.2 快速上手](docs/V2.2_QUICK_START.md) · [验收记录](docs/V2.2_VALIDATION_REPORT.md) · [限制](docs/V2.2_KNOWN_LIMITATIONS.md)

在新建测试中选择 KneeUp · Research Lab，查看实际点击、路径、标题和截图。首页已有文字不能单独通过导航验证。已有 V2.1 用户无需新增依赖。

## 免费启动

首次运行 Setup-PersonaLab.bat，日常使用 Start-PersonaLab.bat。下方为手动安装方式。

准备 Python 3.12、Node.js 24 或兼容的新版本、npm 和 Git。首次安装需要联网获取依赖和无头浏览器。之后可用内置站点离线测试。无需 API Key、GPU、模型服务、云服务器或付费数据库。

在已有项目目录里可以跳过克隆和切换目录。以下命令适用于 Windows PowerShell。

```powershell
git clone --branch feature/persona-lab-v2-1 https://github.com/Bruce666-ppp/PersonaLab.git
Set-Location PersonaLab
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install --only-shell chromium
npm.cmd ci --prefix web --ignore-scripts --no-audit --no-fund
npm.cmd --prefix web run build
.\.venv\Scripts\python.exe -m lab --demo
```

macOS 或 Linux 请按[英文安装说明](README.md#quick-start)激活虚拟环境。Linux 还需满足 Playwright 的系统依赖。启动后打开 [本地工作区](http://127.0.0.1:8000)，按 Ctrl+C 停止服务。请只启动一个实例。

### 第一次运行

点击 New Test → Load offline example，勾选允许输入虚构 Atlas 的选项。保持规则模式，点击 Start test。完成后到 Reports 查看证据。真实模型尚未实测。

### 中文经典工作台

点击 Advanced editor 后可使用以下引导流程。

1. 点击 **运行本地示例**。它会创建 Northline 项目和可编辑副本的 Atlas 查询任务。示例只使用虚构测试值。
2. 保留规则模式与 Digital Native。可再选 Domain Expert，并把每个画像的重复次数设为 2。点击 **开始测试**。
3. 浏览器会打开搜索页面，输入 Atlas，点击 Search，再点击 Open Atlas。出现可见文本 Atlas trail 时任务通过。Domain Expert 会增加一次结构检查。它们的差异来自你能查看和修改的策略。
4. 在 **实时会话** 中查看队列。打开运行详情可以取消、查看截图和 DOM。打开 **测试报告** 可按任务搜索、重跑、选择同一任务的基准运行，或下载 HTML、JSON、PDF。
5. 在 **用户画像** 中创建、编辑或复制画像。删除时需要确认。已运行的任务保留当时的画像快照。

### 测试自己的网站

使用不带 `--demo` 的 `python -m lab` 启动时，默认阻止本地和内网目标。仅在测试已获授权的本机应用时，将环境变量 LAB_LOOPBACK 设为指定源，例如 `http://127.0.0.1:5173`。地址必须使用 127.0.0.1 和端口。请勿指向管理端口或含私人信息的服务。内置演示显式允许 127.0.0.1 的 8765 端口。

- 点击 **新建项目**，填写最终网址。每个项目只允许同一协议、主机和端口。更换站点时新建项目。
- 进入项目，点击 **新建任务**。写下用户目标，配置有序操作和成功条件。点击支持精确文本、简单的 #id 或 .class。等待导航使用 / 开头的站内路径。输入前必须勾选授权并使用内置虚构值。
- 成功条件可检查可见文本、元素可见性、网页路径或标题。开始条件只在访问后检查。失败条件优先。首次观察到成功就结束，因此请选能唯一表明任务完成的条件。只有自然语言描述时，系统不会自行授权额外操作。
- 可复制已有任务再修改。选择重跑时请核对当前画像配置。比较结果时检查网络、环境、页面版本等变化，避免把时间差直接归因于设计。

## 模型与预算

V2.1 仅允许本地验证，云端推理禁用。参阅 [实验说明](docs/v2.1/USER_GUIDE.md)。下列外部配置仅供旧版本参考。

|模式|能力及限制|
|---|---|
|DETERMINISTIC|按配置的策略和步骤执行，无模型调用或视觉推理。普通 CPU 可用。|
|LOCAL_AI|配置 LAB_OLLAMA_MODEL 为本机已安装的离线模型。通过 127.0.0.1 的 11434 端口调用 Ollama。LAB_VISION=1 时先验证模型声明的视觉能力。解释选项会额外使用一次预算，结果只列为假设。|
|EXTERNAL_AI|默认关闭。仅在配置完整 HTTPS 对话接口、模型、密钥、每日次数上限，并针对当次运行同意传输后才启用。外部接口不会收到图片。|

参考 [.env.example](.env.example)，在启动服务的进程环境里设置变量。Python 入口不会自动加载 .env。不要把真实密钥写进项目、界面或截图。外部推理会收到目标描述、成功条件、策略和假设、候选动作及最多 24 个控件标签。即使隐去了输入值，标签也可能包含个人信息。请只对非敏感测试页面启用。

LAB_API_CALLS 按同一数据库的 UTC 日期累计，默认 0，最高 100 次。每次运行还有独立调用限制。重试也占用预算。调用次数无法保证金额，请另设供应商侧费用上限。模型只能选择已授权的剩余动作，任务成败由浏览器核验。模型服务不可用时，请改用规则模式重新运行，系统不会静默切换模式。

## 安全与本地存储

- 仅供单用户本机测试。浏览器使用独立上下文和受限的同源 GET 传输。会拦截重定向、第三方资源、下载、真实表单提交和高风险控件。复杂单页应用、登录流程、跨站 CDN 或依赖 Cookie 的站点可能无法正常加载。即使 GET 也可能产生副作用，请优先使用可丢弃的预发布环境。
- 默认并发 2，可通过 LAB_WORKERS 调到 1–4。最多 32 个待处理会话。每批最多 5 个画像，各 5 次。每次上限 30 步、180 秒、120 个请求、16 MB 响应正文。单个响应最多 2 MB，单张截图最多 600 KB。浏览器清理可能额外耗时。
- 默认数据位于 .lab 目录。可在工作区设置中关闭默认截图，运行前也能单独调整。Trace 需手动开启，可能包含页面内容。报告详情允许确认后清除单次运行的图像和 Trace，仍会保留 DOM、指标及步骤。LAB_RETENTION_DAYS 默认为 0，表示手动清理。设为 1–365 后，在启动时清理到期媒体。独立导出的报告需要自行保管。
- 画像描述的是假设，年龄不自动决定操作能力。DOM 警告仅反映部分结构特征。自动检查不能证明 WCAG 合规。报告不生成未经校准的 UX 总分。

## 部署与排查

- 常规 Compose 使用 `docker compose up --build`。带内置示例时使用 `docker compose --profile demo up --build demo`。两种入口共用卷与端口，不能并行启动。以 `docker compose --profile demo stop` 停止。容器使用非 root 用户和 Chromium 沙箱，宿主必须支持用户命名空间。若浏览器被宿主限制，请使用原生安装。
- 本机没有 Docker 时直接使用前述原生启动。页面返回 404 时，先确认 web/dist 已构建，再重启服务。已有 Chrome 可设置 LAB_BROWSER=chrome。浏览器启动失败时检查安装环境和沙箱支持。
- 静态产品站通过 `npm --prefix web run build:pages` 构建到 web/pages-dist，路径前缀为 /PersonaLab/。当前由独立 gh-pages 分支提供静态文件。静态页面不会运行 Python、数据库或真实测试代理。
- 开发、测试和截图方法见 [CONTRIBUTING](CONTRIBUTING.md)。项目保留原有 [MIT 许可证](LICENSE)。
