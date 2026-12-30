# 首次实验
双击 Start-PersonaLab.bat，打开 [工作台](http://127.0.0.1:8000/)。新电脑先运行 Setup-PersonaLab.bat。右上角可选简体或繁体中文。

1. 点击 Experiment Lab，再选 Load offline example。保持规则模式，授权虚构输入 Atlas，选一个或多个画像。点击 Start test。
2. 查看逐步截图，按需暂停、恢复或停止。Reports 可按引擎和画像过滤，点击记录和步骤查看证据。相同任务条件可选择对照会话。JSON 提供原始记录与配对指标，HTML 嵌入可用截图。
3. 在 Persona Library 调整行为假设。启动时自动冻结快照。配置成功文字和可选里程碑，未定义条件时请人工复核。
4. Settings 中查看 Model Diagnostics。检测不发推理请求。仅在已有可信本地模型时应用配置，再授权一次本地连接测试。通过后在实验室选择 Ollama，先用单画像、单次、小预算。视觉需要设置和会话双重授权。请勿把设备检测或模拟结果视为真实 AI 验证。
5. 使用 Stop-PersonaLab.bat 停止。V2.1 不允许云端推理。
