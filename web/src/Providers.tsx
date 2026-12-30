import { useState, useEffect } from "react";
import type { Props } from "./Research";
import { api } from "./data";
type Info = {
  online: boolean;
  installed: boolean;
  validated: boolean;
  last_test: string | null;
  hardware: Record<string, string | number>;
  models: { name: string; text: boolean; vision: boolean }[];
  tokens: number;
  temperature: number;
  timeout: number;
  budget: number;
  ollama: string;
  vision: boolean;
  external: boolean;
  model: string;
};
export default function Providers({
  t,
  perform,
  busy,
}: Pick<Props, "t" | "perform" | "busy">) {
  const [a, A] = useState<Info>(),
    [msg, M] = useState("");
  const reload = async () => A(await api<Info>("providers"));
  useEffect(() => {
    reload().catch(() => M("Connection error"));
  }, []);
  const test = (mode: string) =>
    perform(async () => {
      M("");
      try {
        await api("providers/test/" + mode, {});
      } finally {
        await reload();
      }
      M(t("Structured response verified", "结构化响应通过", "結構化回應通過"));
    });
  return (
    <>
      <p role="status">{msg}</p>
      {a && (
        <>
          <section className="panel card">
            <h2>{t("Model Diagnostics", "模型诊断", "模型診斷")}</h2>
            <p>
              Ollama ·{" "}
              {a.installed
                ? t("Detected", "已检测", "已偵測")
                : t("Not detected", "未检测到", "未偵測到")}{" "}
              ·{" "}
              {a.online
                ? t("Available", "在线", "可用")
                : t("Blocked", "受阻", "受阻")}
            </p>
            {a.models.map((m) => (
              <p key={m.name}>
                {m.name} ·{" "}
                {m.text
                  ? t("Text declared", "声明文本", "宣告文字")
                  : t("Text unknown", "文本未知", "文字未知")}{" "}
                ·{" "}
                {m.vision
                  ? t("Vision declared", "声明视觉", "宣告視覺")
                  : t("Vision undeclared", "未声明视觉", "未宣告視覺")}
              </p>
            ))}
            <p>
              {t("Configured model", "已配置模型", "已設定模型")} ·{" "}
              {a.ollama || "—"} ·{" "}
              {t("Structured output", "结构化输出", "結構化輸出")} ·{" "}
              {a.validated
                ? t("Verified", "已验证", "已驗證")
                : t("Unverified", "未验证", "未驗證")}
            </p>
            <p>
              {t("Last validation attempt", "最近验证尝试", "最近驗證嘗試")} ·{" "}
              {a.last_test || t("Not tested", "未测试", "未測試")}
            </p>
            <p>
              {t(
                "Zero cost · Cloud blocked · Approve each local run",
                "零费用 · 云端禁用 · 本地逐次授权",
                "零費用 · 雲端停用 · 本機逐次授權",
              )}
            </p>
            <small>
              {t("Device readings", "设备读数", "裝置讀數")} ·{" "}
              {JSON.stringify(a.hardware)}
            </small>
          </section>
          <form
            className="panel"
            autoComplete="off"
            onSubmit={(e) => {
              e.preventDefault();
              const form = e.currentTarget;
              const d = new FormData(form);
              perform(async () => {
                M("");
                await api(
                  "providers",
                  {
                    ...Object.fromEntries(d),
                    vision: d.has("vision"),
                    budget: Number(d.get("budget")),
                    temperature: Number(d.get("temperature")),
                    timeout: Number(d.get("timeout")),
                    tokens: Number(d.get("tokens")),
                  },
                  "PUT",
                );
                form
                  .querySelector("input[type=password]")!
                  .setAttribute("value", "");
                (form.elements.namedItem("key") as HTMLInputElement).value = "";
                await reload();
                M(t("Applied in memory", "已在内存生效", "已在記憶體生效"));
              });
            }}
          >
            <h2>
              Ollama ·{" "}
              {a.online
                ? t("Online", "在线", "線上")
                : t("Unavailable", "不可用", "無法使用")}
            </h2>
            <label>
              {t("Local model", "本地模型", "本機模型")}
              <select name="ollama" defaultValue={a.ollama}>
                <option value="">—</option>
                {a.models.map((m) => (
                  <option value={m.name} key={m.name}>
                    {m.name}
                    {m.vision ? " · Vision" : ""}
                  </option>
                ))}
              </select>
            </label>
            <label className="row">
              <input name="vision" type="checkbox" defaultChecked={a.vision} />
              {t(
                "Send masked images to local vision model only",
                "仅向本地视觉模型提供遮罩截图",
                "僅向本機視覺模型提供遮罩截圖",
              )}
            </label>
            <h2>
              OpenAI-compatible ·{" "}
              {a.external
                ? t("Enabled", "启用", "啟用")
                : t("Disabled", "禁用", "停用")}
            </h2>
            <p>
              {t(
                "Each save replaces credentials in memory. Zero disables cloud. Connection tests use one request and may cost money.",
                "保存会替换内存凭证。零关闭云端。连接测试使用一次请求，可能付费。",
                "儲存會替換記憶體憑證。零停用雲端。連線測試會使用一次請求，可能付費。",
              )}
            </p>
            <div className="cols">
              <label>
                Base URL
                <input name="base" type="url" placeholder="https://…/v1" />
              </label>
              <label>
                API Key
                <input type="password" name="key" autoComplete="off" />
              </label>
              <label>
                {t("Model name", "模型名", "模型名稱")}
                <input name="model" defaultValue={a.model} />
              </label>
              {(["budget", "timeout", "tokens", "temperature"] as const).map(
                (k, i) => (
                  <label key={k}>
                    {
                      t(
                        "Daily API requests,Timeout (s),Max tokens,Temperature",
                        "每日云请求,超时（秒）,最大令牌,温度",
                        "每日雲端請求,逾時（秒）,最大權杖,溫度",
                      ).split(",")[i]
                    }
                    <input
                      type="number"
                      required
                      name={k}
                      step={i === 3 ? 0.1 : 1}
                      defaultValue={a[k]}
                    />
                  </label>
                ),
              )}
            </div>
            <button className="primary" disabled={busy}>
              {t("Apply settings", "应用设置", "套用設定")}
            </button>
          </form>
          <div className="flex">
            <button
              disabled={busy || !a.ollama}
              onClick={() =>
                confirm(
                  t(
                    "Authorize one local request?",
                    "授权一次本地调用？",
                    "授權一次本機呼叫？",
                  ),
                ) && test("LOCAL_AI")
              }
            >
              {t("Test connection", "测试连接", "測試連線")} · Ollama
            </button>
            <button
              disabled
              onClick={() =>
                confirm(
                  t(
                    "Spend one API call?",
                    "使用一次付费请求？",
                    "使用一次付費請求？",
                  ),
                ) && test("EXTERNAL_AI")
              }
            >
              {t("Test connection", "测试连接", "測試連線")} · API
            </button>
            <button
              disabled={busy}
              onClick={() =>
                perform(async () => {
                  await api("providers", undefined, "DELETE");
                  await reload();
                  M(t("Credentials cleared", "凭证已清除", "憑證已清除"));
                })
              }
            >
              {t("Clear credentials", "清除凭证", "清除憑證")}
            </button>
          </div>
        </>
      )}
    </>
  );
}
