import { useState } from "react";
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
function Demo() {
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
          Session report
        </div>
        <strong>Sample data</strong>
      </div>
      <div className="inner">
        <div className="line">
          <h2>Find a trail</h2>
          <span className={i === 2 ? "paused" : "success"}>
            {i === 2 ? "Timed out" : "Verified"}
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
        Demonstration only · Select a portrait to change the sample.
      </div>
    </section>
  );
}
function Site() {
  return (
    <>
      <header>
        <div className="wrap line">
          <Brand />
          <nav>
            <a href="#how">How it works</a>
            <a href="#privacy">Privacy</a>
            <a href="#install">Install</a>
          </nav>
          <a className="repo" href={repo}>
            GitHub <ArrowUpRight size={16} />
          </a>
        </div>
      </header>
      <main>
        <div className="hero">
          <div className="wrap grid">
            <div className="lead">
              <span className="tag">
                <i /> OPEN SOURCE  /  AI UX TESTING AGENT
              </span>
              <h1>
                Different minds.
                <br />
                <em>Better experiences.</em>
              </h1>
              <p>
                Test a website with real browser actions. Compare how different
                strategies reach the same goal, one screenshot and one decision
                at a time.
              </p>
              <div className="buttons">
                <a className="cta" href="#install">
                  <Terminal size={18} />
                  Run locally
                </a>
                <a href="#how">
                  Explore the workflow <ArrowRight size={17} />
                </a>
              </div>
              <small>
                <ShieldCheck size={16} /> No API key required · No telemetry ·
                MIT
              </small>
            </div>
            <div className="visual">
              <Demo />
            </div>
          </div>
        </div>
        <section id="how" className="wrap section">
          <span className="tag">THE WORKFLOW</span>
          <h2>From a question to a replayable test.</h2>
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
            Persona strategies are editable hypotheses. Test with people before
            drawing conclusions about real users. Automated accessibility checks
            cover a small set of DOM signals.
          </p>
        </section>
        <div className="dark" id="privacy">
          <div className="wrap section">
            <span className="tag">ARCHITECTURE & PRIVACY</span>
            <h2>The browser runs on your machine.</h2>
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
                <h3>Deterministic</h3>
                <p>
                  Run explicit steps on a CPU. No paid services or model
                  downloads. Success depends on a browser check.
                </p>
              </article>
              <article>
                <h3>Local AI</h3>
                <p>
                  Optionally use a local Ollama model to choose from allowed
                  steps. Vision requires an explicit setting and model support.
                </p>
              </article>
              <article>
                <h3>External AI</h3>
                <p>
                  Off by default. Opt in to share limited text with a provider
                  you configure. Calls may cost money. Screenshots stay local.
                </p>
              </article>
            </div>
          </div>
        </div>
        <section className="wrap section install" id="install">
          <div>
            <span className="tag">QUICK START</span>
            <h2>Try the offline trail guide.</h2>
            <p>
              With Git and Docker Compose installed, run these commands and open{" "}
              <code>http://127.0.0.1:8000</code>. Choose <b>运行本地示例</b> and
              then <b>开始测试</b>. The local workspace is in Chinese.
            </p>
            <p>
              This site only shows sample data. The example starts a separate
              local fixture and authorizes that exact loopback origin.
            </p>
            <a href={repo + "#quick-start"}>
              Native Python setup and troubleshooting <ArrowUpRight size={16} />
            </a>
          </div>
          <pre>
            <code>
              {"git clone " +
                repo +
                ".git\ncd PersonaLab\ndocker compose --profile demo up --build demo"}
            </code>
          </pre>
        </section>
      </main>
      <footer>
        <div className="wrap line">
          <Brand />
          <a href={repo}>
            Source code <ArrowUpRight size={16} />
          </a>
        </div>
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<Site />);
