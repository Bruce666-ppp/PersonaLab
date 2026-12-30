import { useState, useRef, useEffect, type ReactNode } from "react";
import { Plus, X, ArrowUp, Trash2, Play, LockKeyhole } from "lucide-react";
import {
  api,
  actions,
  kinds,
  strategies,
  atlas,
  type Project,
  type Task,
  type Persona,
  type Action,
  type Condition,
  type Workspace,
  type Run,
} from "./data";
import { Avatar } from "./art";

type Save = (fn: () => Promise<void>) => void;
export function Modal({
  title,
  close,
  children,
  notice,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
  notice: string;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dlg = ref.current!;
    dlg.showModal();
    return () => dlg.close();
  }, []);
  return (
    <dialog ref={ref} aria-label={title} onCancel={close}>
      <div className="between dialogHead">
        <h2>{title}</h2>
        <button aria-label="关闭" className="icon" onClick={close}>
          <X />
        </button>
      </div>
      {notice && (
        <p role="alert" className="error">
          {notice}
        </p>
      )}
      {children}
    </dialog>
  );
}
export function ProjectForm({
  project,
  save,
  done,
}: {
  project?: Project;
  save: Save;
  done: (p: Project) => void;
}) {
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const data = Object.fromEntries(new FormData(e.currentTarget));
        save(async () =>
          done(
            await api<Project>(
              project ? "projects/" + project.id : "projects",
              data,
              project ? "PUT" : "POST",
            ),
          ),
        );
      }}
    >
      <label>
        项目名称
        <input
          required
          maxLength={120}
          autoFocus
          name="name"
          placeholder="例如，帮助中心"
          defaultValue={project?.name}
        />
      </label>
      <label>
        目标网址
        <input
          required
          type="url"
          name="url"
          placeholder="https://example.com/"
          defaultValue={project?.url}
        />
      </label>
      <p className="note">
        <LockKeyhole />
        只测试获授权的公开页面或指定的本地开发地址。请使用最终网址，省略凭据、令牌和个人信息。项目的站点来源创建后固定。
      </p>
      <button className="primary">{project ? "保存项目" : "创建项目"}</button>
    </form>
  );
}
const fields = {
  name: "画像名称",
  age_range: "年龄范围",
  literacy: "数字素养",
  goals: "目标",
  constraints: "约束",
  accessibility: "无障碍需求",
  knowledge: "领域知识",
  language: "语言标签",
  assumptions: "预期行为假设",
};
export function PersonaForm({
  person,
  save,
  done,
}: {
  person?: Persona;
  save: Save;
  done: () => void;
}) {
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const data = Object.fromEntries(new FormData(e.currentTarget));
        save(async () => {
          await api(
            person ? "personas/" + person.id : "personas",
            data,
            person ? "PUT" : "POST",
          );
          done();
        });
      }}
    >
      <p className="muted">画像是可编辑的研究假设。年龄不会影响执行策略。</p>
      <div className="cols">
        {Object.entries(fields).map(([key, label]) => (
          <label key={key} className={key === "assumptions" ? "full" : ""}>
            {label}
            <input
              name={key}
              maxLength={["name", "language"].includes(key) ? 120 : 600}
              required={["name", "language"].includes(key)}
              defaultValue={
                person?.[key as keyof Persona] ??
                (key === "language" ? "en-US" : "")
              }
            />
          </label>
        ))}
      </div>
      <label>
        任务策略
        <select name="strategy" defaultValue={person?.strategy}>
          {options(strategies)}
        </select>
      </label>
      {person && <small>ID · {person.id}</small>}
      <button className="primary">保存画像</button>
    </form>
  );
}
const options = (obj: Record<string, string>) =>
  Object.entries(obj).map(([k, v]) => (
    <option key={k} value={k}>
      {v}
    </option>
  ));
const empty: Condition = { kind: "text", value: "" };
function Check({
  label,
  required = false,
  cond,
  set,
}: {
  label: string;
  required?: boolean;
  cond: Condition;
  set: (c: Condition) => void;
}) {
  return (
    <div>
      <label>{label}</label>
      <div className="checkLine">
        <select
          aria-label={label + "类型"}
          value={cond.kind}
          onChange={(e) => set({ ...cond, kind: e.target.value })}
        >
          {options(kinds)}
        </select>
        <input
          aria-label={label}
          required={required}
          maxLength={120}
          placeholder={required ? "例如，Atlas trail" : "选填"}
          value={cond.value}
          onChange={(e) => set({ ...cond, value: e.target.value })}
        />
      </div>
    </div>
  );
}
export function TaskForm({
  projects,
  project,
  source,
  save,
  done,
  demo,
}: {
  projects: Project[];
  project: Project;
  source?: Task;
  save: Save;
  done: (p: Project) => void;
  demo: boolean;
}) {
  const [pid, setPid] = useState(project.id),
    [url, setUrl] = useState(source?.url || project.url);
  const [steps, setSteps] = useState<Action[]>(source?.steps || []);
  const [start, setStart] = useState(source?.start || empty),
    [failure, setFailure] = useState(source?.failure || empty),
    [success, setSuccess] = useState(source?.success || empty);
  const [allowed, setAllowed] = useState(source?.test_data || false);
  const [title, setTitle] = useState(source?.title || ""),
    [desc, setDesc] = useState(source?.description || "");
  const p = projects.find((x) => x.id === pid)!;
  const patch = (i: number, a: Partial<Action>) =>
    setSteps(steps.map((s, n) => (n === i ? { ...s, ...a } : s)));
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const x = Object.fromEntries(new FormData(e.currentTarget));
        save(async () => {
          await api("tasks", {
            project_id: pid,
            title,
            description: desc,
            url,
            allowed_domain: new URL(p.url).host,
            expected: x.expected,
            steps,
            test_data: allowed,
            start: start.value ? start : null,
            success,
            failure: failure.value ? failure : null,
            max_steps: Number(x.max_steps),
            duration: Number(x.duration),
          });
          done(p);
        });
      }}
    >
      <label>
        所属项目
        <select
          value={pid}
          onChange={(e) => {
            setPid(e.target.value);
            setUrl(projects.find((x) => x.id === e.target.value)!.url);
          }}
        >
          {projects.map((x) => (
            <option key={x.id} value={x.id}>
              {x.name}
            </option>
          ))}
        </select>
      </label>
      {demo && new URL(p.url).origin === "http://127.0.0.1:8765" && (
        <button
          type="button"
          onClick={() => {
            setTitle(atlas.title);
            setDesc(atlas.description);
            setStart(atlas.start);
            setSuccess(atlas.success);
            setSteps(atlas.steps);
            setUrl(p.url);
            setAllowed(false);
          }}
        >
          填入本地示例步骤
        </button>
      )}
      <label>
        任务名称
        <input
          required
          maxLength={120}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
      </label>
      <label>
        任务描述
        <textarea
          placeholder="描述用户目标。规则模式按下方步骤执行。"
          maxLength={600}
          value={desc}
          onChange={(e) => setDesc(e.target.value)}
        />
      </label>
      <label>
        起始网址
        <input
          required
          type="url"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
      </label>
      <small>允许访问 {new URL(p.url).origin} · 自动访问占用 1 步</small>
      <div className="between">
        <h3>操作步骤</h3>
        <button
          type="button"
          disabled={steps.length >= 24}
          onClick={() =>
            setSteps([...steps, { kind: "click", target: "", value: "" }])
          }
        >
          <Plus />
          添加步骤
        </button>
      </div>
      <small>
        点击支持精确文本、#id 或 .class。等待路径以 /
        开头。输入只使用内置虚构数据。
      </small>
      {steps.map((s, i) => (
        <div className="action" key={i}>
          <b>{i + 1}</b>
          <select
            aria-label={"操作 " + (i + 1)}
            value={s.kind}
            onChange={(e) =>
              patch(i, {
                kind: e.target.value,
                target: "",
                value:
                  e.target.value === "fill"
                    ? "Atlas"
                    : e.target.value === "key"
                      ? "Tab"
                      : "",
              })
            }
          >
            {options(
              Object.fromEntries(
                Object.entries(actions).filter(([k]) => k !== "visit"),
              ),
            )}
          </select>
          {["fill", "click", "wait", "check"].includes(s.kind) && (
            <input
              required
              aria-label={"目标 " + (i + 1)}
              placeholder={s.kind === "wait" ? "/atlas" : "目标"}
              value={s.target}
              onChange={(e) => patch(i, { target: e.target.value })}
            />
          )}
          {["fill", "key"].includes(s.kind) && (
            <select
              aria-label={"值 " + (i + 1)}
              value={s.value}
              onChange={(e) => patch(i, { value: e.target.value })}
            >
              {(s.kind === "fill"
                ? ["Atlas", "PersonaLab Test", "demo@example.invalid"]
                : ["Tab", "Escape", "ArrowUp", "ArrowDown"]
              ).map((v) => (
                <option key={v}>{v}</option>
              ))}
            </select>
          )}
          <button
            type="button"
            disabled={!i}
            className="icon"
            aria-label="上移步骤"
            onClick={() => {
              const next = [...steps];
              [next[i], next[i - 1]] = [next[i - 1], next[i]];
              setSteps(next);
            }}
          >
            <ArrowUp />
          </button>
          <button
            className="icon"
            type="button"
            aria-label="移除步骤"
            onClick={() => setSteps(steps.filter((_, n) => n !== i))}
          >
            <Trash2 />
          </button>
        </div>
      ))}
      {steps.some((s) => s.kind === "fill") && (
        <label className="row">
          <input
            type="checkbox"
            required
            checked={allowed}
            onChange={(e) => setAllowed(e.target.checked)}
          />
          我授权在此站点填入所选虚构数据
        </label>
      )}
      <Check label="成功条件" required cond={success} set={setSuccess} />
      <Check label="开始条件" cond={start} set={setStart} />
      <Check label="失败条件" cond={failure} set={setFailure} />
      <label>
        预期页面状态
        <input
          name="expected"
          maxLength={600}
          defaultValue={source?.expected}
        />
      </label>
      <div className="cols">
        <label>
          最大步数
          <input
            type="number"
            name="max_steps"
            min={steps.length + 1}
            max={30}
            required
            defaultValue={source?.max_steps || 12}
          />
        </label>
        <label>
          时限（秒）
          <input
            type="number"
            name="duration"
            min="2"
            max="180"
            required
            defaultValue={source?.duration || 45}
          />
        </label>
      </div>
      <button className="primary">保存任务</button>
    </form>
  );
}
export function LaunchForm({
  task,
  w,
  prior,
  save,
  done,
}: {
  task: Task;
  w: Workspace;
  prior?: Run;
  save: Save;
  done: (r: Run) => void;
}) {
  const { personas, health: h } = w;
  const [ids, setIds] = useState<string[]>(
    [
      personas.find((p) => p.id === prior?.persona_id)?.id ||
        personas.find((p) => p.strategy === "direct")?.id ||
        personas[0]?.id,
    ].filter(Boolean),
  );
  const [mode, setMode] = useState(prior?.mode || "DETERMINISTIC");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const x = Object.fromEntries(new FormData(e.currentTarget));
        save(async () => {
          const runs = await api<Run[]>("runs", {
            task_id: task.id,
            persona_ids: ids,
            mode,
            repeats: Number(x.repeats),
            screenshots: !!x.screenshots,
            trace: !!x.trace,
            explain: mode === "LOCAL_AI" && !!x.explain,
            calls: Number(x.calls || 6),
            transmit: !!x.transmit,
          });
          done(runs[0]);
        });
      }}
    >
      <div className="well">
        <h3>{task.title}</h3>
        <small>{task.url}</small>
        <p>
          {kinds[task.success?.kind as keyof typeof kinds]}「{task.success?.value}
          」 · 最多 {task.max_steps} 步 · {task.duration} 秒
        </p>
        <details>
          <summary>查看执行步骤</summary>
          {task.steps.map((s, i) => (
            <p key={i}>
              {actions[s.kind]} {s.target} {s.value}
            </p>
          ))}
        </details>
      </div>
      <h3>选择画像 · {ids.length} / 5</h3>
      {personas.map((p) => (
        <label className="row personCheck" key={p.id}>
          <input
            type="checkbox"
            checked={ids.includes(p.id)}
            disabled={ids.length >= 5 && !ids.includes(p.id)}
            onChange={() =>
              setIds(
                ids.includes(p.id)
                  ? ids.filter((x) => x !== p.id)
                  : [...ids, p.id],
              )
            }
          />
          <Avatar name={p.name} />
          <span>
            {p.name}
            <small>{strategies[p.strategy]}</small>
          </span>
        </label>
      ))}
      {!personas.length && <p>请先创建画像。</p>}
      <label>
        执行模式
        <select value={mode} onChange={(e) => setMode(e.target.value)}>
          <option value="DETERMINISTIC">
            DETERMINISTIC · 规则模式（免费）
          </option>
          <option value="LOCAL_AI" disabled={!h.ollama}>
            LOCAL_AI · Ollama {h.ollama || "未配置"}
          </option>
          <option value="EXTERNAL_AI" disabled={!h.external}>
            EXTERNAL_AI · {h.external ? "外部文本规划" : "未启用"}
          </option>
        </select>
      </label>
      <small>
        {mode === "DETERMINISTIC"
          ? "按指定步骤执行，无模型推理。"
          : mode === "LOCAL_AI"
            ? "仅访问本机 Ollama，" +
              (h.vision ? "验证视觉能力后使用截图。" : "只使用控件文本。")
            : "外部服务可能收费。每日上限 " + h.budget + " 次调用。"}
      </small>
      {mode === "LOCAL_AI" && (
        <label className="row">
          <input type="checkbox" name="explain" />
          额外使用一次预算，让本地模型根据步骤与无障碍提示提出研究假设
        </label>
      )}
      {mode === "EXTERNAL_AI" && (
        <label className="row">
          <input required type="checkbox" name="transmit" />
          允许将任务、策略、行为假设、步骤和部分控件文本发送至已配置的外部
          API。不会发送截图。
        </label>
      )}
      <div className="cols">
        <label>
          每个画像重复次数
          <input
            type="number"
            name="repeats"
            min="1"
            max="5"
            required
            defaultValue="1"
          />
        </label>
        {mode !== "DETERMINISTIC" && (
          <label>
            每次运行调用上限
            <input
              type="number"
              name="calls"
              min="1"
              max="24"
              required
              defaultValue="6"
            />
          </label>
        )}
      </div>
      <label className="row">
        <input
          type="checkbox"
          name="screenshots"
          defaultChecked={
            prior?.screenshots ?? localStorage.getItem("shots") !== "off"
          }
        />
        保存本地截图
      </label>
      <label className="row">
        <input type="checkbox" name="trace" />
        保存本地 Playwright trace，可能包含页面内容
      </label>
      <button className="primary" disabled={!ids.length}>
        <Play />
        开始测试
      </button>
    </form>
  );
}
