import { useState, useEffect } from "react";
import {
  ArrowLeft,
  Download,
  Repeat2,
  Square,
  Trash2,
  FileText,
  ChevronRight,
} from "lucide-react";
import {
  api,
  active,
  date,
  percent,
  seconds,
  actions,
  statusLabel,
  strategies,
  type Run,
  type Detail,
  type Comparison,
} from "./data";
import { Status } from "./art";

type Props = {
  id: string;
  w: Run[];
  open: (id: string) => void;
  back: () => void;
  retry: (r: Run) => void;
  onChange: () => void;
  fail: (x: string) => void;
};
function Diff({
  id,
  others,
  fail,
}: {
  id: string;
  others: Run[];
  fail: Props["fail"];
}) {
  const [selected, pick] = useState("");
  const prior = others.find((x) => x.id === selected)?.id || others[0]?.id;
  const [diff, set] = useState<Comparison>();
  useEffect(() => {
    let stale = false;
    set(undefined);
    if (prior)
      api<Comparison>("runs/" + id + "/compare/" + prior)
        .then((x) => {
          if (!stale) set(x);
        })
        .catch((e) => fail(e.message));
    return () => {
      stale = true;
    };
  }, [id, prior, fail]);
  if (!others.length)
    return (
      <p className="muted">
        再运行一次同一任务，即可比较状态、耗时、操作与证据。
      </p>
    );
  const delta = (v: number, suffix = "") => (v > 0 ? "+" : "") + v + suffix;
  return (
    <>
      <label>
        基准运行
        <select value={prior} onChange={(e) => pick(e.target.value)}>
          {others.map((x) => (
            <option key={x.id} value={x.id}>
              {date(x.created)} · {x.persona_name} · {statusLabel[x.status]} ·{" "}
              {x.id.slice(0, 6)}
            </option>
          ))}
        </select>
      </label>
      {diff && (
        <>
          <p>
            {statusLabel[diff.from]} → {statusLabel[diff.to]} · 步数{" "}
            {delta(diff.delta.steps)} · 用时{" "}
            {delta(diff.delta.elapsed_ms, " ms")} · 错误{" "}
            {delta(diff.delta.errors)}
          </p>
          <p>新增观察 {diff.added.join(" / ") || "无"}</p>
          <p>消失观察 {diff.removed.join(" / ") || "无"}</p>
          <p>证据变化步骤 {diff.evidence_changed.join(", ") || "无"}</p>
          <p>
            当前画像与模式共 {diff.sample} 次可评估运行 · 成功率{" "}
            {percent(diff.success_rate)} · 结果一致率{" "}
            {percent(diff.consistency)}
          </p>
          <small>
            {!diff.same_configuration && "两次的画像或模式不同。"}
            一致率是最常见结果所占比例。运行环境和网络可能引发波动，无法单凭差异判断设计改进。
          </small>
        </>
      )}
    </>
  );
}
export function Session({ id, w, open, back, retry, onChange, fail }: Props) {
  const [r, set] = useState<Detail>();
  const url = "runs/" + id,
    base = "/api/" + url;
  async function load() {
    set(await api<Detail>(url));
  }
  useEffect(() => {
    let stop = false,
      handle: number;
    async function poll() {
      try {
        const result = await api<Detail>(url);
        if (stop) return;
        set(result);
        if (active(result)) handle = window.setTimeout(poll, 750);
        else onChange();
      } catch (e) {
        if (!stop) fail(String(e));
      }
    }
    poll();
    return () => {
      stop = true;
      clearTimeout(handle);
    };
  }, [url, fail, onChange]);
  if (!r) return <p role="status">正在读取运行记录…</p>;
  const row = w.find((x) => x.id === id),
    group = w.filter((x) => x.batch === r.batch);
  const cancel = () =>
    api(url + "/cancel", {})
      .then(load)
      .then(onChange)
      .catch((e) => fail(e.message));
  const purge = () => {
    if (
      confirm(
        "永久删除此运行 " +
          id.slice(0, 8) +
          " 的本地截图及 trace？步骤和 DOM 记录仍会保留。",
      )
    )
      api(url + "/evidence", undefined, "DELETE")
        .then(load)
        .catch((e) => fail(e.message));
  };
  return (
    <>
      <button className="text" onClick={back}>
        <ArrowLeft />
        返回运行记录
      </button>
      <div className="between wrap">
        <div>
          <h1>{r.task.title}</h1>
          <div className="row wrap">
            <Status value={r.status} />
            <span>{r.persona.name}</span>
            <small>
              {r.mode} · {date(r.created)} · {id.slice(0, 8)}
            </small>
          </div>
        </div>
        <div className="row wrap">
          {active(r) ? (
            <button
              className="danger"
              disabled={r.status === "cancelling"}
              onClick={cancel}
            >
              <Square />
              取消运行
            </button>
          ) : (
            <>
              {["HTML", "JSON", "PDF"].map((f) => (
                <a
                  key={f}
                  className="button"
                  href={base + "/report." + f.toLowerCase()}
                  download
                >
                  <Download />
                  {f}
                </a>
              ))}
              {row && (
                <button className="primary" onClick={() => retry(row)}>
                  <Repeat2 />
                  重新运行
                </button>
              )}
            </>
          )}
        </div>
      </div>
      {group.length > 1 && (
        <div className="row wrap batch">
          {group.map((x) => (
            <button
              className={id === x.id ? "chosen" : ""}
              onClick={() => open(x.id)}
              key={x.id}
            >
              {x.persona_name} · {x.id.slice(0, 4)} <Status value={x.status} />
            </button>
          ))}
        </div>
      )}
      {r.error && <p className="error">{r.error}</p>}
      <div className="metrics">
        {[
          ["记录步数", r.steps.length + " / " + r.task.max_steps],
          ["运行耗时", seconds(r.elapsed_ms)],
          [
            "错误 / 恢复",
            active(r) ? "—" : r.metrics.errors + " / " + r.metrics.recoveries,
          ],
          [
            "导航变化 / 无障碍提示",
            active(r)
              ? "—"
              : r.metrics.navigation_changes +
                " / " +
                r.metrics.accessibility_warnings,
          ],
        ].map(([a, b]) => (
          <div key={a} className="panel stat">
            <small>{a}</small>
            <strong>{b}</strong>
          </div>
        ))}
      </div>
      <div className="split">
        <div className="stack">
          <section className="panel">
            <h2>操作时间线</h2>
            <p className="muted">{r.task.url}</p>
            {!r.steps.length && (
              <p>
                {active(r)
                  ? "正在等待浏览器或页面响应…"
                  : "此运行未捕获页面步骤。"}
              </p>
            )}
            {r.steps.map((s) => (
              <article className="step" id={"step" + s.id} key={s.id}>
                <div className="row">
                  <span className="index">{s.id}</span>
                  <h3>
                    {actions[s.action]} {s.target}
                  </h3>
                  <small>{s.elapsed_ms} ms</small>
                </div>
                <p>
                  {s.reason} · {s.result} · {s.source}
                </p>
                {s.error && <p className="error">{s.error}</p>}
                {s.screenshot && (
                  <a
                    href={base + "/evidence/" + s.screenshot}
                    target="_blank"
                    rel="noreferrer"
                  >
                    <img
                      className="shot"
                      alt={"步骤 " + s.id + " 截图"}
                      src={base + "/evidence/" + s.screenshot}
                    />
                  </a>
                )}
                {s.dom && (
                  <details>
                    <summary>DOM 证据 · {s.dom.title}</summary>
                    <pre>{JSON.stringify(s.dom, null, 2)}</pre>
                  </details>
                )}
              </article>
            ))}
          </section>
        </div>
        <div className="stack">
          <section className="panel">
            <h2>测试配置</h2>
            <p>{r.task.description}</p>
            <p>
              成功条件 · {r.task.success?.kind} / {r.task.success?.value}
            </p>
            <p>
              {strategies[r.persona.strategy]} · {r.persona.assumptions}
            </p>
            <small>
              模型调用 {r.calls_used} / {r.calls} · 画像为测试假设
            </small>
            <details>
              <summary>完整配置快照</summary>
              <pre>
                {JSON.stringify({ persona: r.persona, task: r.task }, null, 2)}
              </pre>
            </details>
            {!active(r) && !r.expired && (
              <div className="row wrap">
                {r.trace && (
                  <a
                    className="button"
                    download
                    href={base + "/evidence/trace.zip"}
                  >
                    <FileText />
                    Trace
                  </a>
                )}
                {(r.trace || r.screenshots) && (
                  <button className="text red" onClick={purge}>
                    <Trash2 />
                    清除图像和 Trace
                  </button>
                )}
              </div>
            )}
          </section>
          {!active(r) && (
            <>
              <section className="panel">
                <h2>发现与建议</h2>
                {r.review_error && <p className="error">{r.review_error}</p>}
                {!r.issues.length && <p>这些自动检查未发现问题。</p>}
                {r.issues.map((x, i) => (
                  <article key={i} className="issue">
                    <small>
                      {x.severity} · {x.level}
                    </small>
                    <h3>{x.title}</h3>
                    <p>{x.recommendation}</p>
                    {x.steps.map((n) => (
                      <button
                        key={n}
                        className="text"
                        onClick={() =>
                          document.getElementById("step" + n)?.scrollIntoView()
                        }
                      >
                        步骤 {n}
                        <ChevronRight />
                      </button>
                    ))}
                  </article>
                ))}
                <small>自动检查无法认定完整的 WCAG 合规性。</small>
              </section>
              <section className="panel">
                <h2>回归对比</h2>
                <Diff
                  id={id}
                  others={w.filter(
                    (x) => x.id !== id && x.task_id === r.task_id && !active(x),
                  )}
                  fail={fail}
                />
              </section>
            </>
          )}
        </div>
      </div>
    </>
  );
}
