import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowRight,
  ArrowUpRight,
  Check,
  ChevronRight,
  FolderCheck,
  GitBranch,
  Monitor,
  MousePointer2,
  ShieldCheck,
  Terminal,
  Users,
} from "lucide-react";
import { Brand, Avatar } from "../src/art";
import "./site.css";

const repo = "https://github.com/Bruce666-ppp/PersonaLab";
const scenarios = [
  {
    name: "Digital Native",
    label: "Direct path",
    time: "2.4 s",
    note: "Follow the three configured actions after the first visit.",
  },
  {
    name: "Domain Expert",
    label: "Inspect first",
    time: "3.1 s",
    note: "Inspect available controls before starting the search.",
  },
  {
    name: "Time-Constrained User",
    label: "Short deadline",
    time: "2.0 s",
    note: "Stop at the shorter time limit while waiting for a result.",
  },
];
const instructions = [
  [
    "01",
    "Define a task",
    "Enter an authorized URL and set a visible success condition. Choose the actions a browser is allowed to take.",
    MousePointer2,
  ],
  [
    "02",
    "Select personas",
    "Edit assumptions about strategy and constraints. Run isolated sessions in parallel or repeat one path.",
    Users,
  ],
  [
    "03",
    "Review the evidence",
    "Inspect step timelines, masked screenshots and DOM checks. Compare outcomes and export HTML, PDF or JSON.",
    FolderCheck,
  ],
] as const;
function Demo({ zh }: { zh: boolean }) {
  const t = (en: string, cn: string) => zh ? cn : en;
  const [i, select] = useState(0);
  const selected = scenarios[i];
  const path = [
    "Visit trail guide",
    ...(i === 1 ? ["Inspect controls"] : []),
    "Enter “Atlas”",
    "Click Search",
    i === 2 ? "Waiting for results" : "Open Atlas trail",
  ];
  return (
    <section className="preview" aria-label="Interactive sample report">
      <div className="top">
        <div className="row">
          <span className="lights">
            <i />
            <i />
            <i />
          </span>{" "}
          {t("Session report", "会话报告")}
        </div>
        <strong>{t("Sample data", "示例数据")}</strong>
      </div>
      <div className="inner">
        <div className="line">
          <h2>{t("Find a trail", "寻找徒步路线")}</h2>
          <span className={i === 2 ? "paused" : "success"}>
            {i === 2 ? t("Timed out", "超时") : t("Verified", "已验证")}
          </span>
        </div>
        <div
          className="select"
          role="group"
          aria-label="Choose sample strategy"
        >
          {scenarios.map((item, n) => (
            <button
              key={item.name}
              aria-label={item.name}
              title={item.name}
              aria-pressed={i === n}
              onClick={() => select(n)}
            >
              <Avatar name={item.name} size={30} />
              {n === i && item.label}
            </button>
          ))}
          <span>
            {selected.time} · {path.length} steps
          </span>
        </div>
        <div className="steps">
          {path.map((s, j) => (
            <div className="step" key={s}>
              <span className={i === 2 && j === path.length - 1 ? "delay" : ""}>
                {i === 2 && j === path.length - 1 ? "!" : <Check size={13} />}
              </span>
              {s}
              <code>{"0" + (j + 1)}</code>
            </div>
          ))}
        </div>
        <div className="explain">
          <b>{selected.name}</b>
          <p>{selected.note}</p>
        </div>
      </div>
      <div className="foot">
        {t("Demonstration only · Select a portrait to change the sample.", "仅供演示 · 点击头像切换示例。")}
      </div>
    </section>
  );
}
function Sandbox({ zh }: { zh: boolean }) {
  const t = (en: string, cn: string) => zh ? cn : en;
  const [i, choose] = useState(0),
    [n, step] = useState(0);
  const [url, setURL] = useState("https://example.org"),
    [goal, setGoal] = useState("Find a walking trail");
  const sample = scenarios[i],
    actions = [
      "Open the example page",
      i === 1 ? "Inspect navigation labels" : "Look for a search field",
      i === 2 ? "Reach the time limit" : "Review an example result",
    ];
  return (
    <section id="demo" className="wrap section">
      <span className="tag">{t("INTERACTIVE DEMO · SIMULATED DATA", "交互演示 · 模拟数据")}</span>
      <h2>{t("Try a sample session.", "体验示例会话。")}</h2>
      <p>
        {t("This simulation never visits your site or calls AI. The outcome is a scripted example for each persona.", "此模拟不会访问你的网站或调用 AI。每个虚拟用户的结果均为预设示例。")}
      </p>
      <article className="note">
        <h3>{t("First time? Try these three steps", "新手入门：三步体验")}</h3>
        <ol><li>{t("Keep the example URL and objective, and select a persona.", "保留示例网址和测试目标，选择一个虚拟用户。")}</li><li>{t("Click Start simulation, then Next step until 3/3.", "点击开始模拟，再点击下一步，直到 3/3。")}</li><li>{t("Read the sample report, then choose another persona to compare.", "阅读示例报告，再切换虚拟用户进行对比。")}</li></ol>
        <a href="#quick-start">{t("Full quick start / real testing", "完整入门指南 / 真实测试")}</a>
      </article>
      <div className="grid">
        <form
          onChange={() => step(0)}
          onSubmit={(e) => {
            e.preventDefault();
            step(n === 3 ? 1 : n + 1);
          }}
        >
          <label>
            {t("Example website", "示例网站")}
            <input
              required
              type="url"
              value={url}
              onChange={(e) => setURL(e.target.value)}
            />
          </label>
          <label>
            {t("Test objective", "测试目标")}
            <input
              required
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
            />
          </label>
          <label>
            {t("Persona", "虚拟用户")}
            <select value={i} onChange={(e) => choose(+e.target.value)}>
              {scenarios.map((s, j) => (
                <option key={j} value={j}>
                  {s.name}
                </option>
              ))}
            </select>
          </label>
          <button className="cta">
            {!n
              ? t("Start simulation", "开始模拟")
              : n === 3
                ? t("Replay simulation", "重新模拟")
                : t("Next step", "下一步")}
          </button>
        </form>
        <article aria-live="polite">
          <b>
            {sample.name} · Simulated timeline · {n}/3
          </b>
          <ol>
            {actions.slice(0, n).map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ol>
          {n === 3 && (
            <>
              <h3>Sample report · {i === 2 ? "Timeout" : "Completed"}</h3>
              <p>
                {goal} · {url}
              </p>
              <p>
                {sample.note} Simulated time {sample.time}
              </p>
            </>
          )}
        </article>
      </div>
    </section>
  );
}
function Site() {
  const [zh, setZh] = useState(() => new URLSearchParams(location.search).get("lang") === "zh-CN");
  const t = (en: string, cn: string) => zh ? cn : en;
  useEffect(() => { document.documentElement.lang = zh ? "zh-CN" : "en"; }, [zh]);
  useEffect(() => {
    document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, []);
  return (
    <>
      <header>
        <div className="wrap line">
          <Brand />
          <nav>
            <a href="#quick-start">{t("Quick Start", "快速入门")}</a>
            <a href="#how">{t("How it works", "工作原理")}</a>
            <a href="#privacy">{t("Privacy", "隐私")}</a>
            <a href="#install">{t("Run locally", "本地运行")}</a>
          </nav>
          <button type="button" className="repo" onClick={() => { const next = !zh; setZh(next); const u = new URL(location.href); u.searchParams.set("lang", next ? "zh-CN" : "en"); history.replaceState(null, "", u); }} aria-label="Switch language">{zh ? "English" : "简体中文"}</button>
          <a className="repo" href={repo}>
            {t("View on GitHub", "查看 GitHub")} <ArrowUpRight size={16} />
          </a>
        </div>
      </header>
      <main>
        <div className="hero">
          <div className="wrap grid">
            <div className="lead">
              <span className="tag">
                <i /> OPEN SOURCE / AI UX TESTING AGENT
              </span>
              <h1>
                {t("Different minds.", "不同思维。")}
                <br />
                <em>{t("Better experiences.", "更好的体验。")}</em>
              </h1>
              <p>
                {t("Test a website with real browser actions. Compare how different strategies reach the same goal, one screenshot and one decision at a time.", "通过真实浏览器操作测试网站，逐步比较不同策略如何达成相同目标，并记录截图与决策。")}
              </p>
              <div className="buttons">
                <a className="cta" href="#quick-start">{t("New here? Quick Start", "第一次使用？新手入门")} <ArrowRight size={17} /></a>
                <a href="#demo">
                  <Terminal size={18} />
                  {t("Try Interactive Demo", "体验交互演示")}
                </a>
                <a href="#install">
                  {t("Launch Workspace", "启动工作台")} <ArrowRight size={17} />
                </a>
              </div>
              <small>
                <ShieldCheck size={16} /> No API key required · No telemetry ·
                MIT
              </small>
            </div>
            <div className="visual">
              <Demo zh={zh} />
            </div>
          </div>
        </div>
        <section id="quick-start" className="wrap section">
          <span className="tag">{t("QUICK START", "快速入门")}</span>
          <h2>{t("Choose your first experience", "第一次使用？从这里开始")}</h2>
          <div className="features">
            <article><h3>{t("1. Try the online demo", "1. 体验在线演示")}</h3><p>{t("No installation. Select a persona, keep the example URL and objective, then click Start simulation and Next step until the sample report appears. This is scripted data, not a real website test.", "无需安装。选择虚拟用户，保留示例网址和目标，点击开始模拟，再逐步点击下一步，直到出现示例报告。演示使用预设数据，不会真实访问网站。")}</p><a href="#demo">{t("Open demo", "打开演示")}</a></article>
            <article><h3>{t("2. Run a real browser test locally", "2. 在本地运行真实浏览器测试")}</h3><p>{t("Install Python 3.12 and Node.js 24, clone the V2.1 branch, run Setup-PersonaLab.bat once and Start-PersonaLab.bat. Open the local workspace. GitHub Pages cannot run the backend.", "安装 Python 3.12 和 Node.js 24，克隆 V2.1 分支，首次运行 Setup-PersonaLab.bat，之后运行 Start-PersonaLab.bat。打开本地工作台。GitHub Pages 无法运行后端。")}</p><a href="#install">{t("Installation steps", "安装步骤")}</a></article>
            <article><h3>{t("3. Complete your first test", "3. 完成第一次测试")}</h3><p>{t("New Test → Load offline example → Allow fictional input (Atlas). Keep Autonomous Testing and Rule-based selected, choose personas and click Start test. Inspect Live Session, then export evidence from Reports.", "新建测试 → 加载离线示例 → 允许虚构输入（Atlas）。保留自主测试和规则模式，选择虚拟用户并开始测试。在实时会话中查看证据，再从报告页面导出。")}</p><a href="http://127.0.0.1:8000/">{t("Open local workspace (after startup)", "打开本地工作台（启动后）")}</a></article>
          </div>
          <p className="note">{t("Use only authorized targets. Rule-based testing needs no API key. Local Ollama inference is optional and real AI/vision remain unverified. Simulated personas do not replace human research.", "仅测试获得授权的网站。规则模式无需 API 密钥。本地 Ollama 推理为可选功能，真实 AI 与视觉能力尚未验证。虚拟用户不能替代真人研究。")}</p>
          <a href={repo + "/blob/feature/persona-lab-v2-1/USER_GUIDE.md"}>{t("Full user guide", "完整使用指南")}</a>
        </section>
        <Sandbox zh={zh} />
        <section id="how" className="wrap section">
          <span className="tag">{t("THE WORKFLOW", "工作流程")}</span>
          <h2>{t("From a question to a replayable test.", "从问题到可重放的测试。")}</h2>
          <div className="features">
            {instructions.map(([n, title, body, Icon]) => (
              <article key={n}>
                <div className="line">
                  <Icon />
                  <code>{n}</code>
                </div>
                <h3>{title}</h3>
                <p>{body}</p>
              </article>
            ))}
          </div>
          <p className="note">
            {t("Persona strategies are editable hypotheses. Test with people before drawing conclusions about real users. Automated accessibility checks cover a small set of DOM signals.", "虚拟用户策略是可编辑的假设。对真实用户下结论前应开展真人测试。自动无障碍检查仅覆盖少量 DOM 信号。")}
          </p>
        </section>
        <div className="dark" id="privacy">
          <div className="wrap section">
            <span className="tag">{t("ARCHITECTURE & PRIVACY", "架构与隐私")}</span>
            <h2>{t("The browser runs on your machine.", "浏览器在你的设备上运行。")}</h2>
            <div className="chain">
              <span>
                <Monitor />
                React workspace
              </span>
              <ChevronRight />
              <span>
                <GitBranch />
                FastAPI queue
              </span>
              <ChevronRight />
              <span>Playwright + Chromium</span>
              <ChevronRight />
              <span>SQLite + local evidence</span>
            </div>
            <div className="features">
              <article>
                <h3>{t("Deterministic", "规则模式")}</h3>
                <p>
                  {t("Run explicit steps on a CPU. No paid services or model downloads. Success depends on a browser check.", "在 CPU 上执行明确步骤，无需付费服务或下载模型。成功取决于浏览器验证。")}
                </p>
              </article>
              <article>
                <h3>{t("Local AI", "本地 AI")}</h3>
                <p>
                  {t("Optionally use a local Ollama model to choose from allowed steps. Vision requires an explicit setting and model support.", "可选用本地 Ollama 模型选择允许的步骤。视觉能力需要明确授权及模型支持。")}
                </p>
              </article>
              <article>
                <h3>{t("External AI", "外部 AI")}</h3>
                <p>
                  {t("Blocked in V2.1. No external inference, paid fallback or automatic model downloads.", "V2.1 禁止外部推理、付费回退和自动模型下载。")}
                </p>
              </article>
            </div>
          </div>
        </div>
        <section className="wrap section install" id="install">
          <div>
            <span className="tag">{t("QUICK START", "快速入门")}</span>
            <h2>{t("Launch Workspace", "启动工作台")}</h2>
            <p>
              {t("Windows · Install Python 3.12 and Node.js 24. Clone the development branch and run Setup-PersonaLab.bat once. Double-click Start-PersonaLab.bat each day.", "Windows：安装 Python 3.12 和 Node.js 24，克隆开发分支，首次运行 Setup-PersonaLab.bat，日常双击 Start-PersonaLab.bat。")}
            </p>
            <p>
              A public web page cannot launch a program on your computer. Once
              the service is ready,{" "}
              <a href="http://127.0.0.1:8000/">{t("open your local workspace", "打开本地工作台")}</a> and
              choose New Test.
            </p>
            <a href={repo + "/tree/feature/persona-lab-v2-1#quick-start"}>
              {t("Setup guide", "安装指南")}
            </a>
          </div>
          <pre>
            <code>
              {"git clone -b feature/persona-lab-v2-1 " +
                repo +
                ".git\ncd PersonaLab\nSetup-PersonaLab.bat\nStart-PersonaLab.bat"}
            </code>
          </pre>
        </section>
      </main>
      <footer>
        <div className="wrap line">
          <Brand />
          <a href={repo}>
            {t("Source code", "源代码")} <ArrowUpRight size={16} />
          </a>
        </div>
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<Site />);
