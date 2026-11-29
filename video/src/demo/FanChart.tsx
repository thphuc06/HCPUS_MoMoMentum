import React, { useMemo } from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { c, vnd } from "../theme";
import type { FanSpec } from "./scenes";
import { simulate } from "./fanSim";
import { srcToOut, type ScenePlan } from "./timeline";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const out = Easing.bezier(0.16, 1, 0.3, 1);

const W = 1000;
const H = 220;
const PAD_L = 0;
const PAD_R = 20;

export const FanChart: React.FC<{ spec: FanSpec; plan: ScenePlan; left: number; top: number }> = ({ spec, plan, left, top }) => {
  const fr = useCurrentFrame();
  const { fps } = useVideoConfig();
  const segs = plan.clip?.segments ?? null;
  const a = srcToOut(segs, spec.at);
  const b = srcToOut(segs, spec.dryAt);
  const e = srcToOut(segs, spec.until);
  const sim = useMemo(() => simulate(spec), [spec]);
  if (fr < a - 2 || fr > e + 14) return null;

  const all = sim.paths.flat();
  const lo = Math.min(...sim.p10) * 1.05;
  // Chừa khoảng trên vạch 0 cho nhãn "Dry …" và để thấy rõ số dư ban đầu.
  const hi = spec.balance * 2.2;
  const yMin = Math.max(Math.min(...all), lo);
  const x = (d: number) => PAD_L + (d / spec.days) * (W - PAD_L - PAD_R);
  const y = (v: number) => interpolate(v, [yMin, hi], [H, 0]);
  const line = (row: number[]) => row.map((v, d) => `${d ? "L" : "M"}${x(d).toFixed(1)},${y(Math.max(v, yMin)).toFixed(1)}`).join("");

  const show = interpolate(fr, [a, a + 10, e, e + 12], [0, 1, 1, 0], clamp);
  const drySpring = spring({ frame: fr - b, fps, config: { damping: 14 } });
  const dry = interpolate(fr, [b, b + 12], [0, 1], clamp);
  const band = interpolate(fr, [b + 6, b + 30], [0, 1], { ...clamp, easing: out });
  const days = Math.round(interpolate(fr, [b, b + 22], [0, spec.emptyDays], { ...clamp, easing: out }));
  const counted = Math.round(interpolate(fr, [a, a + 60], [0, spec.paths], clamp));
  const zeroY = y(0);
  const xc = x(sim.cross);
  const xPay = x(spec.days);

  return (
    <div style={{ position: "absolute", left, top, width: W, color: "white", opacity: show }}>
      <div style={{ fontSize: 20, fontWeight: 700, letterSpacing: 3, color: dry > 0.5 ? "#ff9eb8" : "#ffb6dd" }}>
        {dry > 0.5 ? "THE GAP" : "MANY POSSIBLE NEXT WEEKS"}
      </div>
      <div style={{ display: "flex", alignItems: "baseline", gap: 28, marginTop: 14, height: 84 }}>
        {dry > 0 ? (
          <div style={{ fontSize: 70, fontWeight: 800, letterSpacing: -1.5, scale: String(interpolate(drySpring, [0, 1], [0.82, 1])), transformOrigin: "0% 70%" }}>
            <span style={{ color: "#ff9eb8", textShadow: "0 0 24px rgba(255,80,150,0.55)" }}>{days} days</span> short
          </div>
        ) : (
          <div style={{ fontSize: 70, fontWeight: 800, letterSpacing: -1.5 }}>Will it last?</div>
        )}
        <div style={{ fontSize: 24, color: "#8a7b93", fontVariantNumeric: "tabular-nums" }}>{counted} simulated paths</div>
      </div>
      <svg width={W} height={H + 44} style={{ overflow: "visible", marginTop: 14 }}>
        <defs>
          <linearGradient id="fan-band" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#ff4f9a" stopOpacity={0.32} />
            <stop offset="1" stopColor="#ff4f9a" stopOpacity={0.04} />
          </linearGradient>
        </defs>
        {/* Vùng hũ trống: từ ngày cạn của trung vị tới ngày lương */}
        <rect x={xc} y={zeroY} width={(xPay - xc) * band} height={H - zeroY} fill="url(#fan-band)" />
        <line x1={0} x2={W - PAD_R} y1={zeroY} y2={zeroY} stroke={dry > 0 ? "#ff7fb4" : "#ffffff40"} strokeWidth={dry > 0 ? 2.5 : 1.5} strokeDasharray="6 6" />
        <text x={W - PAD_R} y={zeroY - 10} fill="#cdbfd6" fontSize={20} textAnchor="end">0 ₫</text>
        {sim.paths.map((row, i) => {
          const start = a + (i / sim.paths.length) * 34;
          const t = interpolate(fr, [start, start + 26], [0, 1], { ...clamp, easing: out });
          if (t <= 0) return null;
          const hitsZero = row[spec.dryDay + 1] <= 0;
          return (
            <path
              key={i}
              d={line(row)}
              pathLength={1}
              strokeDasharray={`${t} 1`}
              fill="none"
              stroke={hitsZero ? "#ff5ea8" : "#b9a6ff"}
              strokeOpacity={interpolate(dry, [0, 1], [0.22, 0.1])}
              strokeWidth={1.6}
            />
          );
        })}
        <path d={line(sim.p90)} fill="none" stroke="#ffffff" strokeOpacity={0.35 * dry} strokeWidth={2} strokeDasharray="3 5" />
        <path d={line(sim.p10)} fill="none" stroke="#ffffff" strokeOpacity={0.35 * dry} strokeWidth={2} strokeDasharray="3 5" />
        <path d={line(sim.p50)} pathLength={1} strokeDasharray={`${dry} 1`} fill="none" stroke={c.brandVivid} strokeWidth={5} style={{ filter: "drop-shadow(0 0 8px rgba(216,45,139,0.9))" }} />
        {/* Mốc cạn */}
        <g opacity={dry} transform={`translate(${xc} ${zeroY}) scale(${interpolate(drySpring, [0, 1], [0.4, 1])})`}>
          <circle r={14} fill={c.brandVivid} />
          <circle r={26 + 18 * (1 - dry)} fill="none" stroke={c.brandVivid} strokeOpacity={0.6 * (1 - band) + 0.2} strokeWidth={3} />
        </g>
        <text x={xc} y={zeroY - 30} fill="white" fontSize={28} fontWeight={800} textAnchor="middle" opacity={dry}>
          Dry {spec.dryLabel}
        </text>
        <text x={(xc + xPay) / 2} y={zeroY + 56} fill="#ffb6dd" fontSize={26} fontWeight={700} textAnchor="middle" opacity={band}>
          {spec.emptyDays} empty days
        </text>
        {/* Ngày lương */}
        <line x1={xPay} x2={xPay} y1={0} y2={H} stroke="#7fe0b0" strokeOpacity={0.8 * dry} strokeWidth={2.5} />
        <text x={xPay} y={H + 30} fill="#9be7c2" fontSize={22} fontWeight={700} textAnchor="end" opacity={dry}>
          Payday {spec.paydayLabel}
        </text>
        <text x={0} y={H + 30} fill="#8a7b93" fontSize={22}>
          Today {spec.todayLabel} · {vnd(spec.balance)}
        </text>
      </svg>
      <div style={{ fontSize: 18, color: "#6f6178", marginTop: 2 }}>Illustration of the method · the dates come from the app</div>
    </div>
  );
};
