# PersonaLab 2.1.0-alpha.1 验收

[工作台](http://127.0.0.1:8000/) · [操作指南](USER_GUIDE.md) · [开发分支](https://github.com/Bruce666-ppp/PersonaLab/tree/feature/persona-lab-v2-1)

| Phase | Status | Evidence | Limitations |
|---|---|---|---|
|00|Completed|PHASE_00_BASELINE.md，原版 52+2 通过|本机环境|
|01|Completed|MODEL_CAPABILITY_REPORT.md，诊断页面实测|没有可用推理服务|
|02|Partially Completed|统一菜单与结构化校验、单次调用策略|云端禁用|
|03|Partially Completed|真实 Chromium 动态菜单和模拟决策测试|真实推理 Blocked|
|04|Completed|画像快照、版本摘要、三项新偏好|行为假设|
|05|Partially Completed|文本、元素位置、授权与视觉能力门控|真实视觉 Not Run|
|06|Completed|实验室页面、上限、重复和权限验证|没有授权真实批量调用|
|07|Partially Completed|BENCHMARK_RESULTS.md，9 次规则会话|72 个计划条件未运行|
|08|Completed|BEHAVIORAL_ANALYSIS.md，配对描述统计|不可推断因果|
|09|Partially Completed|报告筛选、路径、会话比较、证据与诊断页面|比较值为原始技术字段，旧界面部分文本未翻译|
|10|Completed|HTML、PDF、JSON、CSV 与原始记录|图片仅存本机，结构化文件保留引用|
|11|Completed|SECURITY_VALIDATION.md|仍需授权的只读目标|
|12|Completed|Python 60，Vitest 2，失败 0；两套构建、类型、ESLint、Ruff 通过|模拟测试不证明真实模型可用|
|13|Completed|本目录研究文档|未撰写推理效果论文|
|14|Completed|独立分支，版本提交见 git rev-parse HEAD|不合并、不发布站点|
|15|Completed|Windows 启停复开、HTTP 200、Chromium 工作台核验|工作台需要本机运行|

对比 265d30e 共 42 个变更文件。9 次正式规则实验，模拟模型实验 0，真实 AI 实验 0，真实视觉实验 0。模拟传输仅用于自动化测试，未计入实验。真实推理请求 0，新增费用 0。桌面服务版本 2.1.0-alpha.1。精确提交及推送核验另存本机 reports/V21-delivery.md。详见 [限制](LIMITATIONS.md)。
