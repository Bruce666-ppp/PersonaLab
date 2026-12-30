import { statusLabel } from "./data";
export function Brand() {
  return (
    <div className="brand">
      <svg width="34" height="34" viewBox="0 0 36 36" aria-hidden="true">
        <rect width="36" height="36" rx="11" fill="#101827" />
        <path
          d="M9 27V15a9 9 0 119 9h-3m0-5h3a4 4 0 10-4-4v13"
          stroke="#77E3CA"
          strokeWidth="3"
          fill="none"
          strokeLinecap="round"
        />
      </svg>
      PersonaLab
    </div>
  );
}
export function Status({ value }: { value: string }) {
  return (
    <span className={"status " + value}>
      <i />
      {statusLabel[value] || value}
    </span>
  );
}
export function Avatar({ name, size = 36 }: { name: string; size?: number }) {
  const i = [
    "Older Beginner",
    "Digital Native",
    "Time-Constrained User",
    "Accessibility-Oriented User",
    "Domain Expert",
  ].indexOf(name);
  const n = i < 0 ? name.length % 5 : i;
  const hair = ["#e0edf3", "#30345d", "#713931", "#442c40", "#304351"][n];
  const skin = ["#f9cba2", "#ebb492", "#ffd2aa", "#c5875b", "#f1bc8d"][n];
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      className="avatar"
      aria-hidden="true"
    >
      <circle
        cx="24"
        cy="24"
        r="24"
        fill={["#cbd9ff", "#b1eedf", "#ffdac6", "#f6d2e7", "#f3e1b4"][n]}
      />
      {n === 3 && <circle cx="24" cy="19" r="16" fill={hair} />}
      <path
        d="M4 49Q7 32 24 32Q41 32 44 49Z"
        fill={["#3c5092", "#155854", "#bd5032", "#864471", "#2e5366"][n]}
      />
      <rect x="19" y="25" width="10" height="12" rx="5" fill={skin} />
      <rect x="13" y="10" width="22" height="23" rx="10" fill={skin} />
      <path
        d={
          [
            "M11 24Q6 4 23 6Q40 4 37 23L32 14Q23 19 16 14Z",
            "M12 23L9 12Q9 5 19 5L31 5Q43 6 35 22L31 14Q22 17 15 14Z",
            "M11 22Q7 10 14 9Q19 0 28 6Q42 8 36 23L30 13Q25 18 15 16Z",
            "M11 22Q8 4 24 6Q41 5 37 25Q31 22 29 13Q22 19 11 19Z",
            "M12 23L10 13Q9 6 23 4L35 6L37 22L32 14L16 14Z",
          ][n]
        }
        fill={hair}
      />
      <g fill="#302235">
        <circle cx="19.5" cy="22" r="1.1" />
        <circle cx="28.5" cy="22" r="1.1" />
      </g>
      <path
        d="M21 27q3 2.5 6 0"
        fill="none"
        stroke="#733a38"
        strokeWidth="1.2"
        strokeLinecap="round"
      />
      {(n === 0 || n === 4) && (
        <g stroke="#324155" strokeWidth="1.25" fill="none">
          <circle cx="19" cy="22" r="4" />
          <circle cx="29" cy="22" r="4" />
          <path d="M23 22h2" />
        </g>
      )}
    </svg>
  );
}
export function Orbits() {
  return (
    <div className="orbits" aria-hidden="true">
      <svg viewBox="0 0 450 245" width="100%" height="100%">
        <defs>
          <pattern
            id="mesh"
            width="18"
            height="18"
            patternUnits="userSpaceOnUse"
          >
            <circle cx="1" cy="1" r=".9" fill="#97e1d0" opacity=".22" />
          </pattern>
        </defs>
        <rect width="450" height="245" fill="url(#mesh)" />
        {[58, 93, 132, 177, 220].map((r) => (
          <circle
            key={r}
            cx="242"
            cy="126"
            r={r}
            stroke="#a6f6da"
            opacity=".24"
            fill="none"
            strokeDasharray={r === 93 ? "4 5" : ""}
          />
        ))}
        <path
          d="M62 180Q162 166 243 124T393 63"
          stroke="#89edd4"
          fill="none"
          strokeDasharray="4 5"
          strokeWidth="2"
        />
        {[
          [141, 41],
          [196, 90],
          [333, 199],
          [78, 124],
          [388, 160],
        ].map(([x, y]) => (
          <circle key={x} cx={x} cy={y} r="4" fill="#77e3ca" />
        ))}
      </svg>
      <div className="face one">
        <Avatar name="Digital Native" size={68} />
      </div>
      <div className="face two">
        <Avatar name="Time-Constrained User" size={47} />
      </div>
      <div className="face three">
        <Avatar name="Older Beginner" size={50} />
      </div>
    </div>
  );
}
