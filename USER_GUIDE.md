# PersonaLab V2 使用指南

## Windows

1. 新电脑安装 Python 3.12、Node.js 24 和 Git。在命令行运行 `git clone -b feature/persona-lab-v2-1 https://github.com/Bruce666-ppp/PersonaLab.git`，打开克隆目录。已有完整工作区可直接使用。
2. 首次双击 `Setup-PersonaLab.bat`。等待 Ready。安装需要联网，虚拟环境与浏览器位于项目的 .venv。更新前端后重新运行安装脚本。
3. 日常双击 `Start-PersonaLab.bat`，打开 [工作台](http://127.0.0.1:8000/)。重复启动会复用已有实例。仅自带测试站获准使用回环端口 8765。结束时双击 `Stop-PersonaLab.bat`，保留数据库与证据。
4. 若端口被占用，请检查 8000 和 8765 的占用程序。脚本不会结束其他程序。若浏览器没有打开，请手动访问上面的地址。启动错误见 .lab/desktop.log。公开官网无法代替本机服务。

## 第一次真实测试

打开 New Test，点击 Load offline example，保留 Autonomous Testing 和 Rule-based。勾选 Allow fictional input (Atlas)，授权本次使用虚构输入。保留 Digital Native，可加选 Older Beginner。点击 Start test。无需 API Key。

工作台在隔离的 Chromium 中访问 Northline，识别搜索框，输入 Atlas，搜索并进入详情。只有观察到 Atlas trail 才应显示 Verified。Live Session 显示已结束步骤的截图。Pause 在动作之间生效，时间预算继续计时。Stop 仅取消当前画像。可用画像按钮切换。

Reports 中打开任一记录。整组完成后点击 HTML、PDF、JSON 或 CSV。HTML 内嵌可用的真实截图。JSON 保存引用。CSV 提供比较数据。Run again 重跑当前画像。Advanced editor 打开中文经典工作台，可设置详细条件、重复次数、轨迹与截图策略，查看历史差异。

## 自己的网站

输入有权访问的公开最终 URL、名称和目标。自主模式无需步骤。验证文字应该只在完成后出现。留空时只收集探索证据，不会声称已完成。Guided Testing 使用可编辑 JSON 步骤。需要本机开发站时按 README 使用 LAB_LOOPBACK 精确授权并关闭 --demo。不要输入真实表单数据。

Persona Library 可按策略关键词生成草稿并编辑，支持单个 JSON 文件导入和导出。画像代表研究假设。右上角可切换界面语言。测试语言控制自主浏览器区域、模型反馈请求与导出报告标题。原始证据不翻译。

## AI

Settings 自动查询本机 Ollama 的前 12 个模型。选择已安装的本地模型后应用并测试连接。只有 /api/show 宣告支持视觉时才可使用已启用的本地图片输入。结构化响应通过一次实际请求检查。不开启自动下载。

V2.1 禁止外部推理。以下仅为 V2 历史说明。云端填写可信 HTTPS Base URL（通常以 /v1 结尾）、模型、密钥与每日调用上限。应用设置将替换进程内配置，重启后失效。连接测试会消耗一次调用。外部运行仍需单独授权文本分享。清除凭证后请同时检查环境变量，防止重启时恢复。请勿在共享电脑上配置密钥。

## Screenshots

真实运行的本机截图位于 docs/screenshots/，公开仓库排除所有运行时截图。01 至 08 分别记录官网、模拟演示、概览、新建测试、画像库、执行、报告及模型设置。04-mobile 额外记录窄屏。

重新生成工作台截图时先构建前端并安装 requirements-dev.txt 与 Chromium。在 PowerShell 设置 `$env:LAB_V2_PREVIEWS='docs/screenshots'`，执行 `python -m pytest tests/test_ui.py -k research`。官网截图可用浏览器访问官网和 #demo，完成一次模拟后分别截取。分享前人工检查隐私。
