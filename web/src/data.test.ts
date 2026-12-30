import { it, expect } from "vitest";
import { rate, active, seconds, percent, type Run } from "./data";
it("uses only evaluable outcomes in the denominator", () => {
  const rows = [
    "success",
    "timeout",
    "failed",
    "queued",
    "cancelled",
    "interrupted",
  ].map((status) => ({ status }) as Run);
  expect(rate(rows)).toBe("33%");
  expect(rate([])).toBe("—");
  expect(percent(null)).toBe("—");
  expect(seconds(1490)).toBe("1.5 s");
});
it("keeps sessions live until cancellation finishes", () => {
  for (const status of ["queued", "running", "cancelling"])
    expect(active({ status })).toBe(true);
  expect(active({ status: "cancelled" })).toBe(false);
});
