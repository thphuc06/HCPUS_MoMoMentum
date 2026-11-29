import React, { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import QRCode from "qrcode";
import { loadFont } from "@remotion/google-fonts/JetBrainsMono";
import { c } from "../theme";
import { Night } from "./AppScene";
import type { EndScene as EndData } from "./scenes";
import { VoiceTrack } from "./Subtitles";
import type { ScenePlan } from "./timeline";

// Email và mật khẩu dùng font monospace để không lẫn 0/O, l/I khi người xem gõ lại.
const { fontFamily: mono } = loadFont("normal", { weights: ["700"], subsets: ["latin"] });

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const out = Easing.bezier(0.16, 1, 0.3, 1);

/** Mã QR vẽ bằng SVG từ ma trận của thư viện `qrcode` (đồng bộ, không cần ảnh ngoài). */
const Qr: React.FC<{ text: string; size: number }> = ({ text, size }) => {
  const { n, d } = useMemo(() => {
    const m = QRCode.create(text, { errorCorrectionLevel: "L" }).modules;
    let path = "";
    for (let r = 0; r < m.size; r++)
      for (let col = 0; col < m.size; col++) if (m.data[r * m.size + col]) path += `M${col} ${r}h1v1h-1z`;
    return { n: m.size, d: path };
  }, [text]);
  const quiet = 3;
  return (
    <svg width={size} height={size} viewBox={`${-quiet} ${-quiet} ${n + quiet * 2} ${n + quiet * 2}`} shapeRendering="crispEdges">
      <rect x={-quiet} y={-quiet} width={n + quiet * 2} height={n + quiet * 2} fill="white" />
      <path d={d} fill={c.ink} />
    </svg>
  );
};

/**
 * Liên kết tự đăng nhập: `/#/login?demo=<base64url({"e","p"})>`, cùng định dạng với frontend/src/auth/demoLink.ts. Phần sau
 * `#` không gửi lên máy chủ; app đọc một lần rồi xóa khỏi địa chỉ.
 */
const demoLink = (url: string, login: { user: string; password: string }) => {
  const bytes = new TextEncoder().encode(JSON.stringify({ e: login.user, p: login.password }));
  const token = btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  return `${url.replace(/\/$/, "")}/#/login?demo=${token}`;
};

const Row: React.FC<{ k: string; v: string }> = ({ k, v }) => (
  <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: 14 }}>
    <span style={{ width: 170, fontSize: 28, color: c.muted }}>{k}</span>
    <span style={{ fontFamily: mono, fontSize: 36, fontWeight: 700, color: c.ink }}>{v}</span>
  </div>
);

// Cảnh kết: chữ trên hình trùng lời nên không hiện phụ đề. Thẻ "Try it live" hiện khi đọc tagline và giữ tới hết cảnh.
export const EndScene: React.FC<{ data: EndData; plan: ScenePlan; login?: { user: string; password: string } }> = ({
  data,
  plan,
  login,
}) => {
  const fr = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t0 = plan.voice[0]?.from ?? 0;
  const t1 = plan.voice[1]?.from ?? t0 + 40;
  const rise = (d: number): React.CSSProperties => ({
    opacity: interpolate(fr, [d - 6, d + 10], [0, 1], clamp),
    translate: interpolate(fr, [d - 6, d + 18], ["0px 30px", "0px 0px"], { ...clamp, easing: out }),
  });
  const cardAt = t1 + 8;
  const card = spring({ frame: fr - cardAt, fps, config: { damping: 16 } });
  const host = data.url.replace(/^https?:\/\//, "");
  return (
    <Night>
      <AbsoluteFill style={{ alignItems: "center", textAlign: "center", color: "white", paddingTop: 120 }}>
        <div style={{ fontSize: 130, fontWeight: 800, letterSpacing: -2, ...rise(t0) }}>
          {data.title.split(" ")[0]} <span style={{ color: c.brandVivid }}>{data.title.split(" ").slice(1).join(" ")}</span>
        </div>
        <div style={{ fontSize: 50, fontWeight: 600, color: "#e9dff0", marginTop: 18, ...rise(t1) }}>{data.tagline}</div>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 52,
            marginTop: 64,
            padding: "34px 52px 34px 34px",
            borderRadius: 36,
            background: c.paper,
            boxShadow: `0 30px 90px rgba(200,32,126,${0.35 * card})`,
            textAlign: "left",
            opacity: interpolate(fr, [cardAt, cardAt + 8], [0, 1], clamp),
            translate: `0px ${interpolate(card, [0, 1], [60, 0])}px`,
          }}
        >
          <Qr text={login ? demoLink(data.url, login) : data.url} size={400} />
          <div>
            <div style={{ fontSize: 22, fontWeight: 700, letterSpacing: 3, color: c.brand }}>SCAN TO TRY IT · DEMO ACCOUNT</div>
            <div style={{ fontSize: 30, fontWeight: 600, color: c.ink, marginTop: 10 }}>{host}</div>
            {login ? (
              <>
                <Row k="Email" v={login.user} />
                <Row k="Password" v={login.password} />
              </>
            ) : (
              <div style={{ marginTop: 18, fontSize: 24, color: c.muted, border: `2px dashed ${c.muted}`, borderRadius: 12, padding: "10px 16px" }}>
                login from --props=login.local.json
              </div>
            )}
            <div style={{ fontSize: 20, color: c.muted, marginTop: 16 }}>Sample data · nothing real is moved</div>
          </div>
        </div>
      </AbsoluteFill>
      <VoiceTrack voice={plan.voice} area={{ left: 260, width: 1400, bottom: 56 }} subtitles={false} />
    </Night>
  );
};
