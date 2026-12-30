import Providers from "./Providers";
import Library from "./Library";
import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  Plus,
  Users,
  Radio,
  FileText,
  Settings,
  Moon,
  ArrowUpRight,
  FlaskConical,
  ShieldCheck,
} from "lucide-react";
import { Brand, Avatar } from "./art";
import {
  api,
  snapshot,
  active,
  seconds,
  atlas,
  type Workspace,
  type Project,
  type Run,
  type Detail,
  type Task,
} from "./data";
import "./research.css";
export type Translate = (en: string, zh: string, tw: string) => string;
const languages = ["English", "简体中文", "繁體中文"];
const codes = ["en", "zh-CN", "zh-TW"];
const icons = [
  LayoutDashboard,
  Plus,
  Users,
  Radio,
  FileText,
  Settings,
  FlaskConical,
];
const classic = "/?classic";
export default function Research() {
  const [lang, L] = useState(Number(localStorage.labLang) || 0),
    [page, P] = useState(0),
    [engine, F] = useState(""),
    [person, H] = useState(""),
    [w, W] = useState<Workspace>(),
    [id, I] = useState(""),
    [r, R] = useState<Detail>(),
    [error, E] = useState(""),
    [busy, B] = useState(false);
  const t: Translate = (...a) => a[lang];
  const nav = [
    t("Overview", "概览", "概覽"),
    t("New Test", "新建测试", "新增測試"),
    t("Persona Library", "画像库", "人物誌庫"),
    t("Live Session", "实时会话", "即時工作階段"),
    t("Reports", "报告", "報告"),
    t("Settings", "设置", "設定"),
    t("Experiment Lab", "实验室", "實驗室"),
  ];
  const status = (v: string) =>
    ({
      review: t("Needs review", "待复核", "待複核"),
      success: t("Verified", "已验证", "已驗證"),
      failed: t("Failed", "失败", "失敗"),
      timeout: t("Timed out", "超时", "逾時"),
      running: t("Running", "执行中", "執行中"),
      queued: t("Queued", "排队", "等候"),
      paused: t("Paused", "暂停", "暫停"),
      cancelled: t("Stopped", "已停止", "已停止"),
      interrupted: t("Interrupted", "中断", "中斷"),
      cancelling: t("Stopping", "停止中", "停止中"),
    })[v] || v;
  function open(i: number, key = "") {
    P(i);
    I(key);
    E("");
    window.scrollTo(0, 0);
  }
  useEffect(() => {
    document.documentElement.lang = codes[lang];
    localStorage.labLang = lang;
  }, [lang]);
  useEffect(() => {
    let alive = true,
      timer: number;
    async function refresh() {
      try {
        const data = await snapshot();
        const row = id ? await api<Detail>("runs/" + id) : undefined;
        if (alive) {
          W(data);
          E((old) => (old.startsWith("Connection lost") ? "" : old));
          R(row);
        }
      } catch {
        if (alive) E("Connection lost · 连接中断 · 連線中斷");
      }
      if (alive) timer = window.setTimeout(refresh, page === 3 ? 700 : 3500);
    }
    refresh();
    return () => {
      alive = false;
      clearTimeout(timer);
    };
  }, [id, page, busy]);
  async function perform(fn: () => Promise<void>) {
    B(true);
    E("");
    try {
      await fn();
    } catch (e) {
      E(
        t("Check settings and input", "请检查设置和输入", "請檢查設定與輸入") +
          " · " +
          String(e),
      );
    } finally {
      B(false);
    }
  }
  function history(items: Run[]) {
    return (
      <div className="records">
        {!items.length && (
          <p>{t("No sessions here yet.", "暂无会话", "暫無工作階段")}</p>
        )}
        {items.map((x) => (
          <button key={x.id} onClick={() => open(active(x) ? 3 : 4, x.id)}>
            <Avatar name={x.persona_name} />
            <span>
              <b>{x.title}</b>
              <small>
                {x.persona_name} · {x.mode}
              </small>
            </span>
            <small>
              {new Date(x.created).toLocaleString(codes[lang])} ·{" "}
              {seconds(x.elapsed_ms)}
            </small>
            <span className={"status " + x.status}>{status(x.status)}</span>
            <ArrowUpRight />
          </button>
        ))}
      </div>
    );
  }
  const latest = w?.runs.find(active);
  const row = r?.id === id ? r : undefined;
  return (
    <div className="research">
      <div className="rail">
        <Brand />
        <div className="tabs">
          {nav.map((s, i) => {
            const Icon = icons[i];
            return (
              <button
                key={s}
                aria-current={page === i ? "page" : undefined}
                onClick={() => open(i, i === 3 ? latest?.id : undefined)}
              >
                <Icon />
                {s}
              </button>
            );
          })}
        </div>
        <a href={classic}>
          {t("Advanced editor", "高级编辑器", "進階編輯器")} ↗
        </a>
      </div>
      <div className="desk">
        <div className="between tools">
          <span className="row">
            <ShieldCheck />
            {t("Local workspace", "本地工作台", "本機工作台")}
          </span>
          <div className="row">
            <button
              aria-label={t("Theme", "主题", "主題")}
              onClick={() => {
                const d = document.documentElement.dataset;
                d.theme = d.theme === "dark" ? "light" : "dark";
              }}
            >
              <Moon />
            </button>
            <select
              aria-label="Language"
              value={lang}
              onChange={(e) => L(+e.target.value)}
            >
              {languages.map((a, i) => (
                <option key={a} value={i}>
                  {a}
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="canvas">
          <div className="between">
            <h1>{nav[page]}</h1>
            {page !== 1 && (
              <button className="primary" onClick={() => open(1)}>
                <Plus />
                {nav[1]}
              </button>
            )}
          </div>
          {error && <p role="alert">{error}</p>}
          {!w && !error && <p>{t("Connecting…", "连接中…", "連線中…")}</p>}
          {w && (
            <>
              {page === 0 && (
                <>
                  <div className="brief">
                    <FlaskConical />
                    <h2>
                      {t(
                        "Explore a real website",
                        "探索真实网站",
                        "探索真實網站",
                      )}
                    </h2>
                    <p>
                      {t(
                        "Set a goal. Compare simulated personas in isolated Chromium sessions. Verify each outcome against browser evidence.",
                        "设定目标，在独立浏览器中比较模拟画像，逐项查看证据。",
                        "設定目標，在獨立瀏覽器中比較模擬人物，逐項查看證據。",
                      )}
                    </p>
                    <button onClick={() => open(1)}>
                      {t("Design a test", "设计测试", "設計測試")} →
                    </button>
                  </div>
                  {latest && (
                    <button onClick={() => open(3, latest.id)}>
                      <Radio />
                      {latest.title} · {status(latest.status)}
                    </button>
                  )}
                  <h2>{t("Recent sessions", "最近会话", "最近工作階段")}</h2>
                  {history(w.runs.slice(0, 6))}
                  <h2>{nav[2]}</h2>
                  <div className="flex">
                    {w.personas.slice(0, 5).map((p) => (
                      <button key={p.id} onClick={() => open(2)}>
                        <Avatar name={p.name} />
                        {p.name}
                      </button>
                    ))}
                  </div>
                </>
              )}
              {page === 6 && (
                <p>
                  {t(
                    "Freeze persona snapshots at launch. Compare conditions in Reports.",
                    "启动时冻结画像版本，可在报告对比条件。",
                    "啟動時凍結人物版本，可在報告比較條件。",
                  )}
                </p>
              )}
              {(page === 6 || page === 1) && (
                <Builder {...{ w, t, lang, busy, perform, open }} />
              )}
              {page === 2 && <Library {...{ w, t, busy, perform }} />}
              {(page === 3 || page === 4) &&
                (!id ? (
                  <>
                    <div className="cols">
                      <label>
                        {t("Decision engine", "决策引擎", "決策引擎")}
                        <select
                          value={engine}
                          onChange={(e) => F(e.target.value)}
                        >
                          <option value="">—</option>
                          <option>DETERMINISTIC</option>
                          <option>LOCAL_AI</option>
                        </select>
                      </label>
                      <label>
                        {t("Persona", "画像", "人物")}
                        <select
                          value={person}
                          onChange={(e) => H(e.target.value)}
                        >
                          <option value="">—</option>
                          {w.personas.map((p) => (
                            <option key={p.id} value={p.id}>
                              {p.name}
                            </option>
                          ))}
                        </select>
                      </label>
                    </div>
                    {history(
                      w.runs.filter(
                        (x) =>
                          (!engine || x.mode === engine) &&
                          (!person || x.persona_id === person) &&
                          active(x) === (page === 3),
                      ),
                    )}
                  </>
                ) : (
                  row && (
                    <>
                      <div className="flex">
                        {w.runs
                          .filter((x) => x.batch === row.batch)
                          .map((x) => (
                            <button
                              key={x.id}
                              aria-pressed={id === x.id}
                              onClick={() => open(page, x.id)}
                            >
                              <Avatar name={x.persona_name} />
                              {x.persona_name} · {status(x.status)}
                            </button>
                          ))}
                      </div>
                      <Study
                        key={row.id}
                        {...{ r: row, t, status, perform, busy, open, w }}
                      />
                    </>
                  )
                ))}
              {page === 5 && <Providers {...{ t, perform, busy }} />}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
export type Props = {
  w: Workspace;
  t: Translate;
  busy: boolean;
  perform: (f: () => Promise<void>) => void;
  open: (i: number, id?: string) => void;
};
function Builder({
  w,
  t,
  lang,
  busy,
  perform,
  open,
}: Props & { lang: number }) {
  const [ids, S] = useState(
      w.personas
        .filter((p) => p.strategy === "direct")
        .slice(0, 1)
        .map((p) => p.id),
    ),
    [guided, G] = useState(false),
    [mode, M] = useState("DETERMINISTIC"),
    [sample, A] = useState(0),
    [calls, C] = useState(3),
    [repeat, T] = useState(1),
    [vision, V] = useState(false);
  const ai = mode === "LOCAL_AI",
    ceiling = ai ? ids.length * calls * repeat : 0;
  return (
    <form
      className="panel"
      key={sample}
      onSubmit={(e) => {
        e.preventDefault();
        if (
          ai &&
          !confirm(
            t(
              "Authorize local inference up to",
              "授权本地推理最多",
              "授權本機推理最多",
            ) +
              " " +
              ceiling +
              "?",
          )
        )
          return;
        const d = new FormData(e.currentTarget);
        const v = (k: string) => String(d.get(k) || "").trim();
        perform(async () => {
          const u = new URL(v("url"));
          const url = u.href;
          const project =
            w.projects.find((p) => p.url === url) ||
            (await api<Project>("projects", { name: u.host, url }));
          const task = await api<Task>("tasks", {
            project_id: project.id,
            url,
            title: v("title"),
            description: v("goal"),
            allowed_domain: u.host,
            milestone: v("milestone")
              ? { kind: "text", value: v("milestone") }
              : null,
            allowed_actions: d.getAll("allowed"),
            max_steps: +v("steps"),
            duration: +v("duration"),
            viewport: v("viewport"),
            language: v("lang"),
            exploration: guided ? "guided" : "autonomous",
            steps: guided ? JSON.parse(v("path")) : [],
            test_data: d.has("authorize"),
            success: v("text") ? { kind: "text", value: v("text") } : null,
          });
          const runs = await api<Run[]>("runs", {
            task_id: task.id,
            persona_ids: ids,
            mode,
            repeats: repeat,
            calls,
            authorized_calls: ceiling,
            observation: ai && vision ? "vision" : "text",
            vision_consent: ai && vision,
          });
          open(3, runs[0].id);
        });
      }}
    >
      {w.health.demo && (
        <button type="button" onClick={() => A(sample + 1)}>
          {t("Load offline example", "载入离线示例", "載入離線範例")} ·
          Northline
        </button>
      )}
      <div className="cols">
        <label>
          {t("Website URL", "网站网址", "網站網址")}
          <input
            type="url"
            name="url"
            required
            defaultValue={sample ? w.health.loopback + "/" : ""}
            placeholder="https://example.org/"
          />
        </label>
        <label>
          {t("Test Name", "测试名称", "測試名稱")}
          <input
            name="title"
            required
            maxLength={120}
            defaultValue={sample ? "Northline · Atlas" : ""}
          />
        </label>
      </div>
      <label>
        {t("Task Objective", "任务目标", "任務目標")}
        <textarea
          name="goal"
          required
          maxLength={600}
          defaultValue={sample ? "Find and open the Atlas trail" : ""}
        />
      </label>
      <div className="cols">
        <label>
          {t("Exploration Mode", "探索模式", "探索模式")}
          <select value={+guided} onChange={(e) => G(!!+e.target.value)}>
            <option value="0">
              {t("Autonomous Testing", "自主探索", "自主探索")}
            </option>
            <option value="1">
              {t("Guided Testing", "引导测试", "引導測試")}
            </option>
          </select>
        </label>
        <label>
          {t("AI Provider", "模型服务", "模型服務")}
          <select value={mode} onChange={(e) => M(e.target.value)}>
            <option value="DETERMINISTIC">
              {t("Rule-based · No AI", "规则执行 · 无 AI", "規則執行 · 無 AI")}
            </option>
            <option value="LOCAL_AI">Ollama</option>
            <option disabled value="EXTERNAL_AI">
              OpenAI-compatible · {t("Blocked", "禁用", "停用")}
            </option>
          </select>
        </label>
      </div>
      {mode === "EXTERNAL_AI" && (
        <label className="row">
          <input type="checkbox" name="share" required />
          {t(
            "Authorize paid calls and sharing goals, persona and page text",
            "授权付费调用并分享目标、画像和页面文本",
            "授權付費呼叫並分享目標、人物與頁面文字",
          )}
        </label>
      )}
      {guided && (
        <label>
          {t(
            "Steps as JSON or use Advanced editor",
            "步骤 JSON 或用高级编辑器",
            "步驟 JSON 或用進階編輯器",
          )}
          <textarea
            name="path"
            rows={6}
            defaultValue={JSON.stringify(atlas.steps, null, 2)}
          />
        </label>
      )}
      <label>
        {t("Verify visible text", "验证可见文字", "驗證可見文字")}
        <input
          name="text"
          maxLength={120}
          required={guided}
          defaultValue={sample ? "Atlas trail" : ""}
        />
        <small>
          {t(
            "Leave blank for exploratory evidence only. Completion will need review.",
            "留空仅收集证据，完成状态需复核。",
            "留空僅收集證據，完成狀態需複核。",
          )}
        </small>
      </label>
      <label className="row">
        <input type="checkbox" name="authorize" />
        {t(
          "Allow fictional input (Atlas)",
          "授权虚构输入 (Atlas)",
          "授權虛構輸入 (Atlas)",
        )}
      </label>
      <b>
        {t("Selected Personas", "已选画像", "已選人物")} · {ids.length}/5
      </b>
      <div className="flex">
        {w.personas.map((p) => (
          <button
            key={p.id}
            type="button"
            aria-pressed={ids.includes(p.id)}
            disabled={ids.length >= 5 && !ids.includes(p.id)}
            onClick={() =>
              S(
                ids.includes(p.id)
                  ? ids.filter((a) => a !== p.id)
                  : [...ids, p.id],
              )
            }
          >
            <Avatar name={p.name} size={28} />
            {p.name}
          </button>
        ))}
      </div>
      <div className="cols">
        <label>
          {t("Maximum Steps", "最多步骤", "最多步驟")}
          <input
            name="steps"
            type="number"
            required
            min={1}
            max={30}
            defaultValue={12}
          />
        </label>
        <label>
          {t("Time Budget (s)", "时间限制（秒）", "時間限制（秒）")}
          <input
            name="duration"
            type="number"
            required
            min={2}
            max={180}
            defaultValue={60}
          />
        </label>
        <label>
          {t("Browser Viewport", "浏览器视口", "瀏覽器視窗")}
          <select name="viewport">
            <option>1280x800</option>
            <option>390x844</option>
            <option>1440x900</option>
          </select>
        </label>
        <label>
          {t("Test & report language", "测试与报告语言", "測試與報告語言")}
          <select name="lang" defaultValue={codes[lang]}>
            {languages.map((s, i) => (
              <option value={codes[i]} key={s}>
                {s}
              </option>
            ))}
          </select>
        </label>
      </div>
      <label>
        {t(
          "Optional milestone text",
          "部分完成标志文字（可选）",
          "部分完成標誌文字（選填）",
        )}
        <input name="milestone" maxLength={120} />
      </label>
      <details>
        <summary>{t("Allowed actions", "允许动作", "允許動作")}</summary>
        <div className="flex">
          {"click navigate scroll select fill wait key back inspect check finish blocker"
            .split(" ")
            .map((a, i) => (
              <label className="row" key={a}>
                <input
                  name="allowed"
                  type="checkbox"
                  defaultChecked
                  value={a}
                />
                {
                  t(
                    "Click Navigate Scroll Select Fill Wait Key Back Inspect Check Finish Abort",
                    "点击 导航 滚动 选择 输入 等待 按键 后退 检查 验证 结束 中止",
                    "點擊 導覽 捲動 選擇 輸入 等待 按鍵 後退 檢查 驗證 結束 中止",
                  ).split(" ")[i]
                }
              </label>
            ))}
        </div>
      </details>
      <div className="cols">
        <label>
          {t("Repetitions", "重复次数", "重複次數")}
          <input
            type="number"
            min={1}
            max={5}
            value={repeat}
            onChange={(e) => T(+e.target.value)}
          />
        </label>
        {ai && (
          <label>
            {t("Calls per session", "每次会话调用上限", "每次工作階段呼叫上限")}
            <input
              type="number"
              min={1}
              max={24}
              value={calls}
              onChange={(e) => C(+e.target.value)}
            />
          </label>
        )}
      </div>
      {ai && (
        <>
          <p>
            Ollama ·{" "}
            {w.health.ollama ||
              t(
                "Validate a model in Settings",
                "请先在设置验证模型",
                "請先在設定驗證模型",
              )}
          </p>
          <label className="row">
            <input
              type="checkbox"
              checked={vision}
              onChange={(e) => V(e.target.checked)}
            />
            {t(
              "Vision · authorize masked local screenshots",
              "视觉 · 授权本地模型查看遮罩截图",
              "視覺 · 授權本機模型查看遮罩截圖",
            )}
          </label>
        </>
      )}
      <b>
        {t("Maximum model requests", "模型请求上限", "模型請求上限")} ·{" "}
        {ceiling}
      </b>
      <button className="primary" disabled={!ids.length || busy}>
        {t("Start test", "开始测试", "開始測試")}
      </button>
    </form>
  );
}
function Study({
  r,
  t,
  status,
  perform,
  busy,
  open,
  w,
}: Props & { r: Detail; status: (s: string) => string }) {
  const [pair, setPair] = useState("");
  const base = "runs/" + r.id + "/",
    last = r.steps.at(-1);
  return (
    <>
      <div className="between">
        <h2>
          {r.task.title} · {r.persona.name}
        </h2>
        <b>{status(r.status)}</b>
      </div>
      <p>
        {r.mode} · {r.model_name} · {r.steps.length}/{r.task.max_steps} ·{" "}
        {seconds(r.elapsed_ms)} · {last?.dom?.url || r.task.url}
      </p>
      {active(r) ? (
        <div className="flex">
          {["running", "paused"].includes(r.status) && (
            <button
              disabled={busy}
              onClick={() =>
                perform(async () => {
                  await api(
                    base + (r.status === "paused" ? "resume" : "pause"),
                    {},
                  );
                })
              }
            >
              {r.status === "paused"
                ? t("Resume", "继续", "繼續")
                : t("Pause", "暂停", "暫停")}
            </button>
          )}
          <button
            disabled={busy}
            onClick={() =>
              perform(async () => {
                await api(base + "cancel", {});
              })
            }
          >
            {t("Stop", "停止", "停止")}
          </button>
        </div>
      ) : (
        <div className="flex">
          {w.runs.some((x) => x.batch === r.batch && active(x))
            ? t("Waiting for batch", "等待其他画像", "等待其他人物")
            : ["html", "json", "csv", "pdf"].map((f) => (
                <a
                  className="button"
                  key={f}
                  href={"/api/" + base + "study." + f}
                >
                  {f.toUpperCase()}
                </a>
              ))}
          <button
            disabled={
              busy ||
              !w.personas.some((p) => p.id === r.persona_id) ||
              r.mode !== "DETERMINISTIC"
            }
            onClick={() =>
              perform(async () => {
                const a = await api<Run[]>("runs", {
                  task_id: r.task_id,
                  persona_ids: [r.persona_id],
                  mode: r.mode,
                });
                open(3, a[0].id);
              })
            }
          >
            {t("Run again", "重跑", "重跑")}
          </button>
        </div>
      )}
      <p>{r.task.description}</p>
      <p>
        {t("Recorded conditions and path", "实验条件与路径", "實驗條件與路徑")}{" "}
        · {r.source} · {r.observation} · {r.persona_version} · {r.calls_used}/
        {r.calls}
      </p>
      {!active(r) && r.condition && (
        <label>
          {t(
            "Compare sessions · raw descriptive statistics",
            "对比会话 · 描述统计原始值",
            "比較工作階段 · 描述統計原始值",
          )}
          <select
            defaultValue=""
            onChange={(e) => {
              const other = e.target.value;
              setPair("");
              if (other)
                perform(async () =>
                  setPair(
                    JSON.stringify(await api(base + "research/" + other)),
                  ),
                );
            }}
          >
            <option value="">—</option>
            {w.runs
              .filter(
                (x) =>
                  !active(x) && x.condition === r.condition && x.id !== r.id,
              )
              .map((x) => (
                <option key={x.id} value={x.id}>
                  {x.persona_name} · {x.mode} · {x.created}
                </option>
              ))}
          </select>
          {pair && <p>{pair}</p>}
        </label>
      )}
      <p>{r.steps.map((s) => s.action).join(" → ")}</p>
      {r.error && (
        <p role="alert">
          {t("Session stopped", "会话停止", "工作階段已停止")} · {r.error}
        </p>
      )}
      {r.feedback?.map((f) => (
        <p key={f.step}>
          {t("Simulated feedback", "模拟反馈", "模擬回饋")} #{f.step} ·{" "}
          {[f.expected, f.noticed, f.confused, f.choice, f.blocker]
            .filter(Boolean)
            .join(" · ")}
        </p>
      ))}
      {!active(r) && (
        <div className="panel card">
          <h2>{t("Persona comparison", "画像对比", "人物比較")}</h2>
          {w.runs
            .filter((x) => x.batch === r.batch)
            .map((x) => (
              <div key={x.id} className="flex">
                <b>{x.persona_name}</b>
                <span>
                  {status(x.status)} · {seconds(x.elapsed_ms)} · {x.step_count}{" "}
                  {t("steps", "步", "步")} · {x.metrics.errors ?? "—"}{" "}
                  {t("errors", "错误", "錯誤")}
                </span>
              </div>
            ))}
          <small>
            AI-generated personas and simulated behavior are not substitutes for
            empirical human-subject usability research.
          </small>
        </div>
      )}
      <div className="study">
        <div>
          <h2>{t("Step captures", "步骤截图", "步驟截圖")}</h2>
          {[...r.steps].reverse().map((s) => (
            <details key={s.id} open={last === s}>
              <summary>
                {s.id} · {s.action} · {s.target}
              </summary>
              <p>
                {s.reason} · {s.result} {s.error}
              </p>
              {!!s.calls_used && (
                <p>
                  {t(
                    "Model log · requests, proposal, usage",
                    "模型日志 · 调用、建议、用量",
                    "模型記錄 · 呼叫、建議、用量",
                  )}{" "}
                  · {s.calls_used} · {JSON.stringify(s.decision)} ·{" "}
                  {JSON.stringify(s.usage)}
                </p>
              )}
              {s.screenshot && (
                <img
                  src={"/api/" + base + "evidence/" + s.screenshot}
                  alt={s.action}
                />
              )}
            </details>
          ))}
        </div>
        <div>
          <h2>{t("Findings", "发现", "發現")}</h2>
          {active(r)
            ? last?.dom?.warnings.map((a) => <p key={a}>{a}</p>)
            : r.issues.map((a, i) => (
                <div key={i} className="issue">
                  <small>
                    {a.severity} · {a.level} · #{a.steps.join(", ")}
                  </small>
                  <b>{a.title}</b>
                  <p>{a.recommendation}</p>
                </div>
              ))}
        </div>
      </div>
    </>
  );
}
