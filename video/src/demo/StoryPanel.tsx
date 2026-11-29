import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { AppScene, Box } from "./scenes";
import { beats } from "./storyBeats";

export { storyTitles } from "./storyBeats";
import { srcToOut, type ScenePlan } from "./timeline";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const out = Easing.bezier(0.16, 1, 0.3, 1);
const FLY = 13; // frame bay
const HERO_TOP = 513; // đỉnh dòng hero trong khung 1920×1080 khi panel đặt ở top 435

const fmt = (v: number, digits = 0) => v.toFixed(digits);

export const StoryPanel: React.FC<{
  data: AppScene;
  plan: ScenePlan;
  left: number;
  width: number;
  toFrame: (b: Box) => Box;
}> = ({ data, plan, left, width, toFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const steps = beats[data.id];
  if (!steps) return null;
  const segs = plan.clip?.segments ?? null;
  const timed = steps.map((b) => ({ ...b, frame: srcToOut(segs, b.at) }));
  const index = timed.reduce((last, b, i) => (frame >= b.frame ? i : last), 0);
  const beat = timed[index];
  const delay = beat.fly ? FLY - 4 : 0;
  const local = frame - beat.frame - delay;
  const enter = interpolate(local, [0, 14], [0, 1], clamp);
  const pop = beat.count ? spring({ frame: local, fps, config: { damping: 12, stiffness: 160 } }) : 1;
  const color = beat.tone ?? "#ffb6dd";
  let hero: React.ReactNode = beat.hero;
  if (beat.count) {
    const v = interpolate(local, [0, 22], [beat.count.from, beat.count.to], { ...clamp, easing: out });
    const [pre, post] = beat.hero.split("{n}");
    hero = (
      <>
        {pre}
        <span style={{ color, textShadow: `0 0 26px ${color}99`, fontVariantNumeric: "tabular-nums" }}>{fmt(v, beat.count.digits)}</span>
        {post}
      </>
    );
  }

  // Khung bay: từ spotlight đang mở lúc nhịp bắt đầu tới vị trí hero.
  let flyer: React.ReactNode = null;
  if (beat.fly && frame - beat.frame < FLY + 6) {
    const sp = (data.clip.spotlights ?? []).find((s) => s.from <= beat.at + 0.05 && (s.to == null || s.to > beat.at));
    if (sp) {
      const from = toFrame(sp.box);
      const to = { x: left - 16, y: HERO_TOP - 10, w: Math.min(width, 620), h: 100 };
      const t = interpolate(frame - beat.frame, [0, FLY], [0, 1], { ...clamp, easing: Easing.bezier(0.6, 0, 0.2, 1) });
      const o = interpolate(frame - beat.frame, [0, 3, FLY - 2, FLY + 6], [0, 1, 1, 0], clamp);
      const lerp = (p: number, q: number) => p + (q - p) * t;
      // Cung nhẹ đi lên giữa đường cho chuyển động tự nhiên.
      const lift = Math.sin(t * Math.PI) * 60;
      flyer = (
        <div
          style={{
            position: "absolute",
            left: lerp(from.x, to.x),
            top: lerp(from.y, to.y) - lift,
            width: lerp(from.w, to.w),
            height: lerp(from.h, to.h),
            borderRadius: 18,
            border: `3px solid ${color}`,
            background: `${color}26`,
            boxShadow: `0 0 40px ${color}aa`,
            opacity: o,
          }}
        />
      );
    }
  }

  return (
    <>
      {flyer}
      <div style={{ position: "absolute", left, top: 435, width, color: "white" }}>
        <div style={{ display: "flex", gap: 10, marginBottom: 30 }}>
          {timed.map((b, i) => (
            <div key={b.at} style={{ height: 4, flex: 1, borderRadius: 4, background: i <= index ? color : "#ffffff18" }} />
          ))}
        </div>
        <div style={{ opacity: enter, transform: `translateY(${(1 - enter) * 18}px)` }}>
          <div style={{ fontSize: 20, fontWeight: 700, letterSpacing: 3, color }}>{beat.eyebrow}</div>
          <div
            style={{
              fontSize: beat.hero.length > 22 ? 52 : 70,
              fontWeight: 800,
              letterSpacing: -1.5,
              lineHeight: 1.12,
              marginTop: 18,
              scale: String(interpolate(pop, [0, 1], [0.8, 1])),
              transformOrigin: "0% 70%",
            }}
          >
            {hero}
          </div>
          <div style={{ fontSize: 29, lineHeight: 1.45, color: "#cdbfd6", marginTop: 18, maxWidth: 950 }}>{beat.detail}</div>
        </div>
      </div>
    </>
  );
};
