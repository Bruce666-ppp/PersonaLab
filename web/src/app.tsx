import { useCallback, useEffect, useState, type ReactNode } from "react";
import {
  LayoutDashboard,
  FolderKanban,
  Users,
  ClipboardList,
  Radio,
  FileBarChart2,
  Settings,
  Sun,
  Moon,
  Plus,
  ChevronRight,
  ArrowRight,
  Repeat2,
  Play,
  Copy,
  Pencil,
  Trash2,
  ShieldCheck,
  Menu,
  X,
  Globe,
  Layers,
  Activity,
  CheckCircle2,
  Clock3,
  Search,
  FlaskConical,
  Monitor,
} from "lucide-react";
import {
  api,
  snapshot,
  active,
  date,
  seconds,
  rate,
  strategies,
  atlas,
  type Workspace,
  type Project,
  type Task,
  type Persona,
  type Run,
} from "./data";
import { Brand, Avatar, Status, Orbits } from "./art";
import { Modal, ProjectForm, PersonaForm, TaskForm, LaunchForm } from "./forms";
import { Session } from "./session";
import "./style.css";
const nav = [
  ["工作概览", LayoutDashboard],
  ["测试项目", FolderKanban],
  ["用户画像", Users],
  ["测试任务", ClipboardList],
  ["实时会话", Radio],
  ["测试报告", FileBarChart2],
  ["工作区设置", Settings],
] as const;
const subtitles = [
  "管理你的可用性研究，追踪每一次浏览器测试。",
  "以网站为单位管理测试任务与运行记录。",
  "配置可验证的行为假设，画像无法替代真实用户研究。",
  "定义操作步骤，用页面上可以观察到的事实验证成功。",
  "查看队列与运行进度，可随时取消任务。",
  "查看步骤、证据和回归对比，导出 HTML、JSON 或 PDF。",
  "数据保留在本机。服务器配置变更需重启后生效。",
];
type Dialog = {
  kind: "project" | "persona" | "task" | "launch";
  person?: Persona;
  project?: Project;
  task?: Task;
  prior?: Run;
};
function Empty({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="empty">
      <div className="emptyIcon">
        <Layers />
      </div>
      <h3>{title}</h3>
      {children}
    </div>
  );
}
export default function App() {
  const [w, setW] = useState<Workspace>(),
    [page, setPage] = useState(0),
    [projectId, choose] = useState(""),
    [rid, inspect] = useState("");
  const [dialog, show] = useState<Dialog>(),
    [error, fail] = useState(""),
    [busy, lock] = useState(false),
    [mobile, toggle] = useState(false);
  const [query, search] = useState(""),
    [dark, theme] = useState(localStorage.getItem("theme") === "dark");
  const [shots, take] = useState(localStorage.getItem("shots") !== "off");
  const refresh = useCallback(
    () =>
      snapshot()
        .then(setW)
        .catch((e) => fail(e.message)),
    [],
  );
  const hasJobs = w?.runs.some(active);
  useEffect(() => {
    refresh();
  }, [refresh]);
  useEffect(() => {
    if (hasJobs) {
      const h = setInterval(refresh, 1100);
      return () => clearInterval(h);
    }
  }, [hasJobs, refresh]);
  useEffect(() => {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);
  function go(n: number, p = "", id = "") {
    setPage(n);
    choose(p);
    inspect(id);
    show(undefined);
    fail("");
    search("");
    toggle(false);
    window.scrollTo(0, 0);
  }
  function modal(x: Dialog) {
    fail("");
    show(x);
  }
  async function save(fn: () => Promise<void>) {
    if (busy) return;
    lock(true);
    fail("");
    try {
      await fn();
      await refresh();
    } catch (e) {
      fail(e instanceof Error ? e.message : String(e));
      document.querySelector("dialog")?.scrollTo(0, 0);
    } finally {
      lock(false);
    }
  }
  if (!w)
    return (
      <div className="loading">
        <Brand />
        {error || "正在连接本地工作区…"}
        {error && <button onClick={refresh}>重新连接</button>}
      </div>
    );
  const { health: h, projects, personas, tasks, runs } = w,
    p = projects.find((x) => x.id === projectId),
    ongoing = runs.filter(active),
    done = runs.filter((x) => !active(x));
  const title = rid ? "运行详情" : p ? p.name : nav[page][0];
  const open = (id: string) => go(5, "", id);
  const create = () => modal({ kind: "project" });
  const addTask = (project = p || projects[0], task?: Task) =>
    project ? modal({ kind: "task", project, task }) : create();
  function start(task: Task, prior?: Run) {
    modal({ kind: "launch", task, prior });
  }
  const retry = (r: Run) => {
    const task = tasks.find((x) => x.id === r.task_id);
    if (task) start(task, r);
  };
  const demo = () =>
    save(async () => {
      let pr = projects.find((x) => x.url === h.loopback);
      if (!pr)
        pr = await api<Project>("projects", {
          name: "Northline · 本地示例",
          url: h.loopback,
        });
      const task =
        tasks.find((x) => x.project_id === pr.id && x.title === atlas.title) ??
        (await api<Task>("tasks", {
          ...atlas,
          project_id: pr.id,
          url: pr.url,
          allowed_domain: new URL(pr.url).host,
        }));
      start(task);
    });
  const button = (
    <button className="primary" onClick={create}>
      <Plus />
      新建项目
    </button>
  );
  const newTask = (
    <button className="primary" onClick={() => addTask()}>
      <Plus />
      {projects.length ? "新建任务" : "先创建项目"}
    </button>
  );
  function history(items: Run[]) {
    return items.length ? (
      <div className="runList">
        {items.map((r) => (
          <div className="run" key={r.id}>
            <button className="runLink" onClick={() => open(r.id)}>
              <Avatar name={r.persona_name} size={37} />
              <span className="grow">
                <b>{r.title}</b>
                <small>
                  {r.persona_name} · {date(r.created)}
                </small>
              </span>
              <span className="runTime">
                <b>{r.step_count} 步</b>
                <small>{seconds(r.elapsed_ms)}</small>
              </span>
              <Status value={r.status} />
              <ChevronRight className="arrow" />
            </button>
            {!active(r) && (
              <button
                className="icon"
                title="重新运行"
                aria-label="重新运行"
                onClick={() => retry(r)}
              >
                <Repeat2 />
              </button>
            )}
          </div>
        ))}
      </div>
    ) : (
      <Empty title={page === 4 ? "当前没有运行中的任务" : "尚无运行记录"}>
        <small>
          {page === 4
            ? "启动测试后，这里会显示实时进度。"
            : "完成一次测试后，在这里查看结果和操作证据。"}
        </small>
        <button onClick={() => go(projects.length ? 3 : 1)}>
          {projects.length ? "前往任务" : "查看项目"}
          <ArrowRight />
        </button>
      </Empty>
    );
  }
  function taskCards(list: Task[]) {
    return (
      <div className="cards">
        {list.map((t) => (
          <article className="panel card" key={t.id}>
            <div className="between">
              <span className="chip">
                <ClipboardList />
                {t.steps.length + 1} 步
              </span>
              <button
                className="icon"
                aria-label="复制并编辑任务"
                title="复制并编辑任务"
                onClick={() =>
                  addTask(
                    projects.find((x) => x.id === t.project_id),
                    t,
                  )
                }
              >
                <Copy />
              </button>
            </div>
            <h3>{t.title}</h3>
            <small>{t.url}</small>
            <p>{t.description || "访问页面并验证成功条件"}</p>
            <div className="well">
              目标 · {t.success?.kind} / {t.success?.value}
            </div>
            <button className="primary" onClick={() => start(t)}>
              <Play />
              运行任务
            </button>
          </article>
        ))}
        {!list.length && (
          <section className="panel full">
            <Empty title="创建第一个测试任务">
              <small>添加浏览器操作，并设置成功条件。</small>
              {newTask}
            </Empty>
          </section>
        )}
      </div>
    );
  }
  const filtered = runs.filter((x) =>
    (x.title + x.persona_name + x.status + x.mode)
      .toLowerCase()
      .includes(query.toLowerCase()),
  );
  const finished = done.filter((x) =>
    ["success", "failed", "timeout"].includes(x.status),
  );
  const daily = Array.from({ length: 7 }, (_, n) => {
    const d = new Date();
    d.setDate(d.getDate() - 6 + n);
    const list = finished.filter(
      (r) => new Date(r.created).toDateString() === d.toDateString(),
    );
    return {
      day: d.getMonth() + 1 + "/" + d.getDate(),
      count: list.length,
      success: list.filter((x) => x.status === "success").length,
    };
  });
  const max = Math.max(1, ...daily.map((x) => x.count));
  return (
    <>
      <div className={"shell " + (mobile ? "mobile" : "")}>
        {mobile && (
          <button
            className="shade"
            aria-label="收起导航"
            onClick={() => toggle(false)}
          />
        )}
        <aside>
          <Brand />
          <div className="navGroup">WORKSPACE</div>
          {nav.map(([label, Icon], i) => (
            <button
              key={label}
              aria-current={page === i ? "page" : undefined}
              className={
                "nav " +
                (page === i ? "selected" : "") +
                (i === 6 ? " bottom" : "")
              }
              onClick={() => go(i)}
            >
              <Icon />
              {label}
              {i === 4 && ongoing.length > 0 && (
                <b className="count">{ongoing.length}</b>
              )}
            </button>
          ))}
          <div className="local">
            <div className="row">
              <div className="localIcon">
                <Monitor />
              </div>
              <div>
                <b>本地工作区</b>
                <small>
                  <i />
                  服务在线
                </small>
              </div>
            </div>
          </div>
        </aside>
        <main>
          <header>
            <div className="row">
              <button
                className="icon menu"
                aria-label="打开导航"
                onClick={() => toggle(true)}
              >
                <Menu />
              </button>
              <span className="muted desktop">Workspace</span>
              <ChevronRight className="desktop" />
              <b>{nav[page][0]}</b>
            </div>
            <div className="row">
              <span className="private">
                <ShieldCheck />
                本地存储
              </span>
              <button
                className="icon"
                aria-label="切换主题"
                onClick={() => theme(!dark)}
              >
                {dark ? <Sun /> : <Moon />}
              </button>
              <div className="me">PL</div>
            </div>
          </header>
          <div className="content" aria-busy={busy}>
            {error && !dialog && (
              <div className="error between" role="alert">
                {error}
                <button className="icon" onClick={() => fail("")}>
                  <X />
                </button>
              </div>
            )}
            {rid ? (
              <Session
                key={rid}
                id={rid}
                w={runs}
                open={open}
                back={() => go(5)}
                retry={retry}
                onChange={refresh}
                fail={fail}
              />
            ) : (
              <>
                {p && (
                  <button className="text" onClick={() => go(1)}>
                    ← 全部项目
                  </button>
                )}
                <div className="between wrap heading">
                  <div>
                    <h1>{title}</h1>
                    <p className="muted">{p ? p.url : subtitles[page]}</p>
                  </div>
                  {p ? (
                    <div className="row">
                      <button
                        onClick={() => modal({ kind: "project", project: p })}
                      >
                        <Pencil />
                        编辑
                      </button>
                      {newTask}
                    </div>
                  ) : page <= 1 ? (
                    button
                  ) : page === 2 ? (
                    <button
                      className="primary"
                      onClick={() => modal({ kind: "persona" })}
                    >
                      <Plus />
                      新建画像
                    </button>
                  ) : page === 3 ? (
                    newTask
                  ) : null}
                </div>
                {page === 0 && (
                  <>
                    <section className="hero">
                      <Orbits />
                      <div className="heroText">
                        <span className="eyebrow">
                          <i />
                          PERSONALAB / AI UX TESTING
                        </span>
                        <h2>
                          {runs.length
                            ? "从操作证据，读懂测试结果。"
                            : "从第一次浏览器测试开始。"}
                        </h2>
                        <p>
                          {runs.length
                            ? "查看操作轨迹、页面截图和不同画像的测试差异。"
                            : "定义目标，选择画像，让真实浏览器验证任务路径。"}
                        </p>
                        <div className="row wrap">
                          {h.demo && (
                            <button
                              className="mint"
                              disabled={busy}
                              onClick={demo}
                            >
                              <FlaskConical />
                              运行本地示例
                            </button>
                          )}
                          <button
                            className={h.demo ? "ghost" : "mint"}
                            onClick={() => (tasks.length ? go(3) : addTask())}
                          >
                            {tasks.length
                              ? "查看测试任务"
                              : projects.length
                                ? "配置测试任务"
                                : "创建测试项目"}
                            <ArrowRight />
                          </button>
                        </div>
                      </div>
                    </section>
                    <div className="metrics">
                      {(
                        [
                          ["测试项目", projects.length, FolderKanban, 1],
                          ["用户画像", personas.length, Users, 2],
                          ["累计运行", runs.length, Activity, 5],
                          ["任务成功率", rate(runs), CheckCircle2, 5],
                        ] as const
                      ).map(([label, value, Icon, n], i) => (
                        <button
                          className={"panel stat stat" + i}
                          key={label}
                          onClick={() => go(n)}
                        >
                          <div className="between">
                            <span>{label}</span>
                            <div className="symbol">
                              <Icon />
                            </div>
                          </div>
                          <strong>{value}</strong>
                        </button>
                      ))}
                    </div>
                    <div className="split">
                      <section className="panel">
                        <div className="between">
                          <h2>最近运行</h2>
                          <button className="text" onClick={() => go(5)}>
                            全部记录
                            <ArrowRight />
                          </button>
                        </div>
                        {history(runs.slice(0, 5))}
                      </section>
                      <section className="panel">
                        <div className="between">
                          <h2>用户画像</h2>
                          <button className="text" onClick={() => go(2)}>
                            管理
                            <ArrowRight />
                          </button>
                        </div>
                        {personas.slice(0, 5).map((x) => (
                          <button
                            className="personLink"
                            onClick={() =>
                              modal({ kind: "persona", person: x })
                            }
                            key={x.id}
                          >
                            <Avatar name={x.name} />
                            <span className="grow">
                              <b>{x.name}</b>
                              <small>{strategies[x.strategy]}</small>
                            </span>
                            <ChevronRight />
                          </button>
                        ))}
                      </section>
                    </div>
                  </>
                )}
                {page === 1 && !p && (
                  <div className="cards">
                    {projects.map((x) => (
                      <button
                        className="panel card project"
                        key={x.id}
                        onClick={() => go(1, x.id)}
                      >
                        <div className="between">
                          <div className="symbol">
                            <Globe />
                          </div>
                          <ChevronRight />
                        </div>
                        <h3>{x.name}</h3>
                        <p>{x.url}</p>
                        <span>
                          {tasks.filter((t) => t.project_id === x.id).length}{" "}
                          个任务 ·{" "}
                          {runs.filter((r) => r.project_id === x.id).length}{" "}
                          次运行
                        </span>
                      </button>
                    ))}
                    {!projects.length && (
                      <section className="panel full">
                        <Empty title="为网站创建独立项目">
                          <small>以项目网址为边界管理任务和测试历史。</small>
                          {button}
                        </Empty>
                      </section>
                    )}
                  </div>
                )}
                {p && (
                  <>
                    <h2>项目任务</h2>
                    {taskCards(tasks.filter((x) => x.project_id === p.id))}
                    <section className="panel">
                      <h2>项目历史</h2>
                      {history(runs.filter((x) => x.project_id === p.id))}
                    </section>
                  </>
                )}
                {page === 2 && (
                  <div className="cards">
                    {personas.map((x) => (
                      <section className="panel card" key={x.id}>
                        <div className="between">
                          <Avatar name={x.name} size={54} />
                          <div className="row">
                            <button
                              className="icon"
                              title="编辑画像"
                              aria-label="编辑画像"
                              onClick={() =>
                                modal({ kind: "persona", person: x })
                              }
                            >
                              <Pencil />
                            </button>
                            <button
                              className="icon"
                              title="复制画像"
                              aria-label="复制画像"
                              onClick={() =>
                                save(async () => {
                                  await api("personas/" + x.id + "/copy", {});
                                })
                              }
                            >
                              <Copy />
                            </button>
                            <button
                              className="icon red"
                              title="删除画像"
                              aria-label="删除画像"
                              onClick={() => {
                                if (
                                  confirm(
                                    "永久删除画像「" +
                                      x.name +
                                      "」？已有报告中的快照会保留。",
                                  )
                                )
                                  save(async () => {
                                    await api(
                                      "personas/" + x.id,
                                      undefined,
                                      "DELETE",
                                    );
                                  });
                              }}
                            >
                              <Trash2 />
                            </button>
                          </div>
                        </div>
                        <h3>{x.name}</h3>
                        <small>
                          {x.language} · {x.literacy || "未指定数字素养"}
                        </small>
                        <p>{x.assumptions || x.goals || "未填写行为假设"}</p>
                        <span className="chip">{strategies[x.strategy]}</span>
                      </section>
                    ))}
                  </div>
                )}
                {page === 3 && taskCards(tasks)}
                {page === 4 && (
                  <section className="panel">
                    <div className="between">
                      <h2>运行队列 · {ongoing.length}</h2>
                      <small>并发上限 {h.workers}</small>
                    </div>
                    {history(ongoing)}
                  </section>
                )}
                {page === 5 && (
                  <>
                    <section className="panel">
                      <div className="between wrap">
                        <h2>近七天运行趋势</h2>
                        <small>
                          绿色为成功 · 灰色为失败与超时 · 按本地日期
                        </small>
                      </div>
                      <div className="chart">
                        {daily.map((d) => (
                          <div key={d.day}>
                            <b>{d.count}</b>
                            <div
                              className="bar"
                              style={{
                                height: (d.count / max) * 88 + 2 + "px",
                              }}
                            >
                              <div
                                style={{
                                  height:
                                    (d.success / (d.count || 1)) * 100 + "%",
                                }}
                              />
                            </div>
                            <small>{d.day}</small>
                          </div>
                        ))}
                      </div>
                    </section>
                    <section className="panel">
                      <div className="between wrap">
                        <h2>运行记录 · {filtered.length}</h2>
                        <label className="search">
                          <Search />
                          <input
                            aria-label="筛选记录"
                            placeholder="搜索任务、画像或模式"
                            value={query}
                            onChange={(e) => search(e.target.value)}
                          />
                        </label>
                      </div>
                      {query && !filtered.length ? (
                        <p>没有匹配记录。</p>
                      ) : (
                        history(filtered)
                      )}
                    </section>
                  </>
                )}
                {page === 6 && (
                  <div className="split">
                    <div className="stack">
                      <section className="panel">
                        <h2>
                          <ShieldCheck />
                          隐私与证据
                        </h2>
                        <p>
                          会话使用独立浏览器环境，不复用登录状态。仅允许指定来源的
                          GET 请求。请只测试无敏感数据的页面。
                        </p>
                        <label className="row">
                          <input
                            type="checkbox"
                            checked={shots}
                            onChange={() => {
                              localStorage.setItem(
                                "shots",
                                shots ? "off" : "on",
                              );
                              take(!shots);
                            }}
                          />
                          默认保存截图到本机
                        </label>
                        <p>
                          图像与 Trace 保留期限 ·{" "}
                          {h.retention
                            ? h.retention + " 天，启动时清理"
                            : "手动清理"}
                        </p>
                        <small>
                          可在报告详情清除单次运行的媒体。数据库保留步骤和
                          DOM。通过 LAB_RETENTION_DAYS 配置自动清理。
                        </small>
                      </section>
                      <section className="panel">
                        <h2>
                          <Clock3 />
                          资源限制
                        </h2>
                        <p>
                          {h.workers} 个工作进程槽位 · 每批最多 5 个画像 × 5
                          次运行 · 每次最多 30 步、180 秒。
                        </p>
                        <small>
                          本地例外 · {h.loopback || "未启用"} 版本 · {h.version}
                        </small>
                      </section>
                    </div>
                    <section className="panel">
                      <h2>执行模式</h2>
                      <h3>DETERMINISTIC</h3>
                      <p>免费 · 规则执行，无需模型或 GPU。</p>
                      <h3>LOCAL_AI</h3>
                      <p>
                        {h.ollama
                          ? h.ollama + " · 连接在运行时校验"
                          : "未配置 · 设置 LAB_OLLAMA_MODEL"}
                      </p>
                      <small>
                        {h.vision
                          ? "运行前验证视觉模型能力"
                          : "仅文本规划，不分析截图"}
                      </small>
                      <h3>EXTERNAL_AI</h3>
                      <p>
                        {h.external
                          ? "需逐次授权 · 每日 " + h.budget + " 次调用"
                          : "默认关闭 · 无外部调用"}
                      </p>
                      <small>
                        服务端配置 LAB_API_ENDPOINT、LAB_API_MODEL、LAB_API_KEY
                        和
                        LAB_API_CALLS。不在此处显示或保存密钥。预算以调用次数计，价格由供应商决定。
                      </small>
                    </section>
                  </div>
                )}
              </>
            )}
          </div>
        </main>
      </div>
      {dialog && (
        <Modal
          title={
            {
              persona: dialog.person ? "编辑画像" : "新建画像",
              project: dialog.project ? "编辑项目" : "新建项目",
              task: "新建任务",
              launch: "运行设置",
            }[dialog.kind]
          }
          notice={error}
          close={() => {
            show(undefined);
            fail("");
          }}
        >
          {dialog.kind === "persona" && (
            <PersonaForm
              person={dialog.person}
              save={save}
              done={() => go(2)}
            />
          )}
          {dialog.kind === "project" && (
            <ProjectForm
              project={dialog.project}
              save={save}
              done={(x) => go(1, x.id)}
            />
          )}
          {dialog.kind === "task" && dialog.project && (
            <TaskForm
              project={dialog.project}
              projects={projects}
              source={dialog.task}
              demo={h.demo}
              save={save}
              done={(x) => go(1, x.id)}
            />
          )}
          {dialog.kind === "launch" && dialog.task && (
            <LaunchForm
              task={dialog.task}
              w={w}
              prior={dialog.prior}
              save={save}
              done={(r) => open(r.id)}
            />
          )}
        </Modal>
      )}
    </>
  );
}
