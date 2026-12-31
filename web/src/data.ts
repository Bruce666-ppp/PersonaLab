export type Project = {
  id: string;
  name: string;
  url: string;
  created: string;
};
export type Persona = {
  id: string;
  created: string;
  name: string;
  age_range: string;
  literacy: string;
  goals: string;
  constraints: string;
  accessibility: string;
  knowledge: string;
  language: string;
  strategy: string;
  assumptions: string;
};
export type Action = { kind: string; target: string; value: string };
export type Condition = { kind: string; value: string };
export type Task = {
  id: string;
  project_id: string;
  title: string;
  description: string;
  url: string;
  allowed_domain: string;
  steps: Action[];
  start: Condition | null;
  success: Condition | null;
  failure: Condition | null;
  expected: string;
  test_data: boolean;
  max_steps: number;
  duration: number;
};
export type Health = {
  status: string;
  version: string;
  demo: boolean;
  loopback: string;
  workers: number;
  retention: number;
  ollama: string;
  vision: boolean;
  external: boolean;
  budget: number;
};
export type Metrics = {
  success: boolean;
  steps: number;
  elapsed_ms: number;
  errors: number;
  recoveries: number;
  navigation_changes: number;
  accessibility_warnings: number;
};
export type Run = {
  condition?: string;
  id: string;
  batch: string;
  task_id: string;
  project_id: string;
  persona_id: string;
  created: string;
  started: string | null;
  status: string;
  title: string;
  persona_name: string;
  step_count: number;
  mode: string;
  elapsed_ms: number;
  error: string;
  metrics: Metrics;
  trace: boolean;
  screenshots: boolean;
  last_step: string;
  summary?: string;
};
export type Issue = {
  title: string;
  severity: string;
  level: string;
  steps: number[];
  recommendation: string;
};
export type Step = {
  checks?: Record<string, boolean>;
  candidates?: {
    label: string;
    score: number;
    relevance: number;
    strategy_bonus: number;
  }[];
  calls_used?: number;
  decision?: unknown;
  usage?: unknown;
  id: number;
  action: string;
  target: string;
  reason: string;
  timestamp: string;
  elapsed_ms: number;
  result: string;
  error: string;
  screenshot: string | null;
  source: string;
  dom: null | {
    url: string;
    text: string;
    title: string;
    nodes: string[][];
    warnings: string[];
  };
};
export type Detail = Omit<Run, "title" | "persona_name" | "step_count"> & {
  task: Task;
  persona: Persona;
  brief?: string[];
  route?: string[];
  issues: Issue[];
  feedback?: {
    step: number;
    expected: string;
    noticed: string;
    confused: string;
    choice: string;
    blocker: string;
  }[];
  model_name?: string;
  source?: string;
  observation?: string;
  persona_version?: string;
  review_error?: string;
  steps: Step[];
  limitations?: string[];
  expired?: boolean;
  calls_used: number;
  calls: number;
};
export type Comparison = {
  from: string;
  to: string;
  delta: Metrics;
  added: string[];
  removed: string[];
  evidence_changed: number[];
  same_configuration: boolean;
  sample: number;
  success_rate: number | null;
  consistency: number | null;
  note: string;
};
export type Workspace = {
  health: Health;
  projects: Project[];
  tasks: Task[];
  personas: Persona[];
  runs: Run[];
};
export const active = (r: { status: string }) =>
  ["queued", "running", "paused", "cancelling"].includes(r.status);
export const percent = (x: number | null) =>
  x === null ? "—" : Math.round(x * 100) + "%";
export function rate(runs: Run[]) {
  const done = runs.filter((x) =>
    ["success", "failed", "timeout"].includes(x.status),
  );
  return percent(
    done.length
      ? done.filter((x) => x.status === "success").length / done.length
      : null,
  );
}
export const seconds = (v: number) => (v / 1000).toFixed(1) + " s";
export const date = (x: string) =>
  new Date(x).toLocaleString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
export const statusLabel: Record<string, string> = {
  success: "成功",
  review: "待复核",
  blocked: "环境受限",
  partial: "部分完成",
  paused: "已暂停",
  failed: "失败",
  timeout: "超时",
  running: "执行中",
  queued: "排队中",
  cancelled: "已取消",
  cancelling: "取消中",
  interrupted: "已中断",
};
export const strategies: Record<string, string> = {
  direct: "按顺序执行",
  careful: "每步前停留 600 ms",
  keyboard: "先用 Tab 探测焦点",
  inspect: "先检查页面结构",
  quick: "时间减半 · 不重试",
};
export const actions: Record<string, string> = {
  visit: "访问页面",
  click: "点击",
  fill: "输入",
  key: "按键",
  wait: "等待路径",
  scroll: "向下滚动",
  inspect: "检查无障碍",
  check: "查找文本",
};
export const kinds = {
  text: "可见文本包含",
  path: "页面路径等于",
  visible: "元素可见",
  title: "页面标题包含",
};
export const atlas = {
  title: "查找 Atlas 徒步路线",
  description: "搜索 Atlas，打开路线详情并确认页面标题。",
  steps: [
    { kind: "fill", target: "#query", value: "Atlas" },
    { kind: "click", target: "Search", value: "" },
    { kind: "click", target: "Open Atlas", value: "" },
  ],
  success: { kind: "text", value: "Atlas trail" },
  start: { kind: "text", value: "Find a trail" },
  expected: "Atlas trail",
  test_data: true,
};
export async function api<T>(
  path: string,
  body?: unknown,
  method = body === undefined ? "GET" : "POST",
): Promise<T> {
  const res = await fetch("/api/" + path, {
    method,
    headers: { "Content-Type": "application/json", "X-PersonaLab": "1" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "服务不可用 · " + res.status);
  }
  return res.json();
}
export async function snapshot(): Promise<Workspace> {
  const [health, projects, tasks, personas, runs] = await Promise.all([
    api<Health>("health"),
    api<Project[]>("projects"),
    api<Task[]>("tasks"),
    api<Persona[]>("personas"),
    api<Run[]>("runs"),
  ]);
  return { health, projects, tasks, personas, runs };
}
