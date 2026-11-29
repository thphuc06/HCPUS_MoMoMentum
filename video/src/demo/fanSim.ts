// Bộ sinh của biểu đồ quạt minh họa (FanChart.tsx); tách ra .ts để scripts/check-fan.mjs chạy được bằng node.
import type { FanSpec } from "./scenes";

/** PRNG có seed: cùng hình ở mọi lần render. */
const mulberry32 = (seed: number) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

/**
 * Minh họa phương pháp (không phải dữ liệu tool): mỗi đường là một chuỗi chi tiêu ngày có thể xảy ra, mức trung bình theo
 * ngày trong tuần lấy từ `spec.dailyMean`. Bộ sinh được chọn sao cho đường trung vị cạn đúng ngày app báo (`spec.dryDay`);
 * hàm `simulate` trả cả ngày cạn của trung vị để kiểm trong test hình (xem scripts/check-fan.mjs).
 */
export function simulate(spec: FanSpec) {
  const rnd = mulberry32(spec.seed);
  const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd());
  const days = spec.days;
  const sigma = 0.55;
  const paths: number[][] = [];
  for (let p = 0; p < spec.paths; p++) {
    const row = [spec.balance];
    let b = spec.balance;
    for (let d = 0; d < days; d++) {
      const mean = spec.dailyMean[d % spec.dailyMean.length];
      const spend = rnd() < 0.08 ? 0 : mean * Math.exp(sigma * gauss() - (sigma * sigma) / 2);
      b -= spend;
      row.push(b);
    }
    paths.push(row);
  }
  const q = (d: number, k: number) => {
    const col = paths.map((r) => r[d]).sort((a, b) => a - b);
    return col[Math.min(col.length - 1, Math.max(0, Math.round(k * (col.length - 1))))];
  };
  const p10 = Array.from({ length: days + 1 }, (_, d) => q(d, 0.1));
  const p50 = Array.from({ length: days + 1 }, (_, d) => q(d, 0.5));
  const p90 = Array.from({ length: days + 1 }, (_, d) => q(d, 0.9));
  // Điểm trung vị cắt 0 (nội suy tuyến tính giữa hai mốc cuối ngày).
  let cross = days;
  for (let d = 1; d <= days; d++) {
    if (p50[d] <= 0 && p50[d - 1] > 0) {
      cross = d - 1 + p50[d - 1] / (p50[d - 1] - p50[d]);
      break;
    }
  }
  return { paths, p10, p50, p90, cross };
}

