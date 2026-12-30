import { useState } from "react";
import type { Props } from "./Research";
import { api } from "./data";
import { Avatar } from "./art";
type Draft = Record<string, string>;
const keys =
  "name age_range literacy knowledge language accessibility attention pressure risk exploration interaction familiarity motivation goals constraints assumptions reading tolerance decision".split(
    " ",
  );
function payload(p: Draft) {
  return Object.fromEntries([...keys, "strategy"].map((k) => [k, p[k]]));
}
export default function Library({ w, t, perform, busy }: Omit<Props, "open">) {
  const [d, D] = useState<Draft>(),
    [desc, S] = useState("");
  const labels = t(
    "Name,Age range,Digital literacy,Domain knowledge,Language,Accessibility,Attention,Time pressure,Risk tolerance,Exploration,Interaction,Familiarity,Motivation,Goals,Constraints,Assumptions,Reading preference,Error tolerance,Decision preference",
    "名称,年龄,数字素养,领域知识,语言,无障碍,注意力,时间压力,风险承受,探索偏好,交互偏好,熟悉度,动机,目标,限制,假设,阅读偏好,容错,决策偏好",
    "名稱,年齡,數位素養,領域知識,語言,無障礙,注意力,時間壓力,風險承受,探索偏好,互動偏好,熟悉度,動機,目標,限制,假設,閱讀偏好,容錯,決策偏好",
  ).split(",");
  if (d)
    return (
      <form
        className="panel"
        onSubmit={(e) => {
          e.preventDefault();
          perform(async () => {
            await api(
              d.id ? "personas/" + d.id : "personas",
              payload(d),
              d.id ? "PUT" : "POST",
            );
            D(undefined);
          });
        }}
      >
        <div className="cols">
          {keys.map((k, i) => (
            <label key={k}>
              {labels[i]}
              <input
                required={["name", "language"].includes(k)}
                value={d[k] || ""}
                onChange={(e) => D({ ...d, [k]: e.target.value })}
              />
            </label>
          ))}
        </div>
        <label>
          {t("Strategy", "策略", "策略")}
          <select
            value={d.strategy}
            onChange={(e) => D({ ...d, strategy: e.target.value })}
          >
            {["direct", "quick", "keyboard", "inspect", "careful"].map((a) => (
              <option key={a}>{a}</option>
            ))}
          </select>
        </label>
        <button className="primary" disabled={busy}>
          {t("Save persona", "保存画像", "儲存人物")}
        </button>
        <button type="button" onClick={() => D(undefined)}>
          {t("Cancel", "取消", "取消")}
        </button>
      </form>
    );
  return (
    <>
      <p>
        {t(
          "Simulated personas are hypotheses. They do not represent population statistics.",
          "模拟画像仅为假设，不代表人群统计。",
          "模擬人物僅為假設，不代表人群統計。",
        )}
      </p>
      <div className="panel card">
        <label>
          {t(
            "Describe a strategy to draft a profile using keywords",
            "用关键词描述策略生成草稿",
            "以關鍵字描述策略產生草稿",
          )}
          <input
            value={desc}
            onChange={(e) => S(e.target.value)}
            placeholder="Keyboard, quick, careful or expert"
          />
        </label>
        <button
          onClick={() =>
            D({
              name: desc.slice(0, 42),
              assumptions: desc,
              language: "en-US",
              strategy: /keyboard|键盘|鍵盤/i.test(desc)
                ? "keyboard"
                : /fast|quick|urgent|快/i.test(desc)
                  ? "quick"
                  : /expert|details|专家|專家/i.test(desc)
                    ? "inspect"
                    : /careful|slow|慢|谨慎|謹慎/i.test(desc)
                      ? "careful"
                      : "direct",
            })
          }
        >
          {t(
            "New persona · Rule draft",
            "新建画像 · 规则草稿",
            "新增人物 · 規則草稿",
          )}
        </button>
        <label>
          {t("Import JSON", "导入 JSON", "匯入 JSON")}
          <input
            type="file"
            accept=".json"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f)
                perform(async () => {
                  if (f.size > 65536) throw Error("64 KB");
                  await api("personas", JSON.parse(await f.text()));
                });
            }}
          />
        </label>
      </div>
      <div className="cards">
        {w.personas.map((p) => (
          <div className="panel card" key={p.id}>
            <Avatar name={p.name} />
            <h2>{p.name}</h2>
            <p>{p.assumptions}</p>
            <div className="flex">
              <button onClick={() => D(p)}>{t("Edit", "编辑", "編輯")}</button>
              <button
                onClick={() =>
                  perform(async () => {
                    await api("personas/" + p.id + "/copy", {});
                  })
                }
              >
                {t("Copy", "复制", "複製")}
              </button>
              <a
                className="button"
                download="persona.json"
                href={
                  "data:application/json;charset=utf-8," +
                  encodeURIComponent(JSON.stringify(payload(p)))
                }
              >
                JSON
              </a>
              <button
                onClick={() => {
                  if (
                    confirm(
                      t("Delete persona?", "删除画像？", "刪除人物？") + p.name,
                    )
                  )
                    perform(async () => {
                      await api("personas/" + p.id, undefined, "DELETE");
                    });
                }}
              >
                {t("Delete", "删除", "刪除")}
              </button>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}
