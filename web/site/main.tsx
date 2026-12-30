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
function Sandbox() {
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
      <span className="tag">INTERACTIVE DEMO · SIMULATED DATA</span>
      <h2>Try a sample session.</h2>
      <p>
        This simulation never visits your site or calls AI. The outcome is a
        scripted example for each persona.
      </p>
      <div className="grid">
        <form
          onChange={() => step(0)}
          onSubmit={(e) => {
            e.preventDefault();
            step(n === 3 ? 1 : n + 1);
          }}
        >
          <label>
            Example website
            <input
              required
              type="url"
              value={url}
              onChange={(e) => setURL(e.target.value)}
            />
          </label>
          <label>
            Test objective
            <input
              required
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
            />
          </label>
          <label>
            Persona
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
              ? "Start simulation"
              : n === 3
                ? "Replay simulation"
                : "Next step"}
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
  useEffect(() => {
    document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, []);
  return (
    <>
      <header>
        <div className="wrap line">
          <Brand />
          <nav>
            <a href="#how">How it works</a>
            <a href="#privacy">Privacy</a>
            <a href="#install">Run locally</a>
          </nav>
          <a className="repo" href={repo}>
            View on GitHub <ArrowUpRight size={16} />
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
                <a className="cta" href="#demo">
                  <Terminal size={18} />
                  Try Interactive Demo
                </a>
                <a href="#install">
                  Launch Workspace <ArrowRight size={17} />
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
        <Sandbox />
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
            <h2>Launch Workspace</h2>
            <p>
              Windows · Install Python 3.12 and Node.js 24. Clone the
              development branch and run Setup-PersonaLab.bat once. Double-click
              Start-PersonaLab.bat each day.
            </p>
            <p>
              A public web page cannot launch a program on your computer. Once
              the service is ready,{" "}
              <a href="http://127.0.0.1:8000/">open your local workspace</a> and
              choose New Test.
            </p>
            <a href={repo + "/tree/feature/persona-lab-v2#quick-start"}>
              Setup guide
            </a>
          </div>
          <pre>
            <code>
              {"git clone -b feature/persona-lab-v2 " +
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
            Source code <ArrowUpRight size={16} />
          </a>
        </div>
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<Site />);
