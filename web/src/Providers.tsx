import { useState, useEffect } from "react";
import type { Props } from "./Research";
import { api } from "./data";
type Info = {
  online: boolean;
  models: { name: string; vision: boolean }[];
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
      await api("providers/test/" + mode, {});
      M(t("Structured response verified", "结构化响应通过", "結構化回應通過"));
    });
  return (
    <>
      <p role="status">{msg}</p>
      {a && (
        <>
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
              onClick={() => test("LOCAL_AI")}
            >
              {t("Test connection", "测试连接", "測試連線")} · Ollama
            </button>
            <button
              disabled={busy || !a.external}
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
