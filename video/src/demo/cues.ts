// Mốc hiệu ứng âm thanh (SFX), tính từ cùng dữ liệu dựng hình: scenes.ts (taps, spotlight, fan), storyBeats.ts, lời đọc.
// Không có mốc gõ tay: đổi cắt clip hay lời thì SFX tự dời theo. scripts/audio-plan.mjs ghi danh sách này ra JSON để
// scripts/mix.py tổng hợp và trộn.
import type { SceneData } from "./scenes.ts";
import { beats } from "./storyBeats.ts";
import { FPS, srcToOut, TRANSITION_FRAMES, type DemoPlan } from "./timeline.ts";

export type CueKind =
  | "whoosh" // chuyển cảnh
  | "tap" // chạm trên app
  | "tick" // spotlight hiện, khoản chi xuất hiện
  | "pop" // nhịp kể chuyện đổi
  | "impact" // con số chính bay sang cột trái
  | "shimmer" // các đường Monte Carlo được vẽ
  | "thud" // điểm cạn
  | "riser" // dẫn vào "Enough?"
  | "hit" // "Enough?"
  | "chime"; // logo kết

export type Cue = { t: number; kind: CueKind; gain: number; len?: number };

/** Giây bắt đầu của từng cảnh trên trục video (các cảnh chồng nhau TRANSITION_FRAMES). */
export function sceneStarts(plan: DemoPlan): number[] {
  let off = 0;
  return plan.scenes.map((s) => {
    const at = off;
    off += s.duration - TRANSITION_FRAMES;
    return at / FPS;
  });
}

export function buildCues(scenes: SceneData[], plan: DemoPlan): Cue[] {
  const starts = sceneStarts(plan);
  const cues: Cue[] = [];
  scenes.forEach((sc, i) => {
    const p = plan.scenes[i];
    const t0 = starts[i];
    const segs = p.clip?.segments ?? null;
    const at = (src: number) => t0 + srcToOut(segs, src) / FPS;
    const inScene = (t: number) => t >= t0 && t < t0 + p.duration / FPS;
    if (i > 0) cues.push({ t: t0 - 0.12, kind: sc.kind === "end" ? "chime" : "whoosh", gain: sc.kind === "end" ? 0.9 : 0.45 });

    if (sc.kind === "intro") {
      const v = p.voice;
      const t1 = v[1]?.from ?? 60;
      const t2 = v[2]?.from ?? t1 + 60;
      const t3 = v[3]?.from ?? t2 + 90;
      const step = Math.max(30, t2 - t1) / sc.spends.length;
      sc.spends.forEach((_, k) => cues.push({ t: t0 + (t1 + k * step) / FPS, kind: "tick", gain: 0.35 + 0.08 * k }));
      cues.push({ t: t0 + t3 / FPS - 1.4, kind: "riser", gain: 1.0, len: 1.4 });
      cues.push({ t: t0 + t3 / FPS, kind: "hit", gain: 0.9 });
    }

    if (sc.kind === "app") {
      for (const tap of sc.clip.taps ?? []) {
        const t = at(tap.t);
        if (inScene(t)) cues.push({ t, kind: "tap", gain: 0.35 });
      }
      for (const sp of sc.clip.spotlights ?? []) {
        const t = at(sp.from);
        // Spotlight trùng nhịp có số bay đã có "impact"; khỏi chồng "tick".
        const flies = (beats[sc.id] ?? []).some((b) => b.fly && Math.abs(b.at - sp.from) < 0.1);
        if (inScene(t) && !flies) cues.push({ t, kind: "tick", gain: 0.4 });
      }
      (beats[sc.id] ?? []).forEach((b, k) => {
        if (k === 0) return;
        const t = at(b.at);
        if (sc.fan && b.at >= sc.fan.at && b.at <= sc.fan.until) return; // biểu đồ quạt che nhịp này
        if (inScene(t)) cues.push(b.fly ? { t, kind: "impact", gain: 0.8 } : { t, kind: "pop", gain: 0.45 });
      });
      if (sc.fan) {
        cues.push({ t: at(sc.fan.at), kind: "shimmer", gain: 0.55, len: 1.6 });
        cues.push({ t: at(sc.fan.dryAt), kind: "thud", gain: 0.85 });
      }
    }
  });
  return cues.sort((a, b) => a.t - b.t);
}
