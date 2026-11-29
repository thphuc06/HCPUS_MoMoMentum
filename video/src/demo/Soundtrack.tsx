import React from "react";
import { Audio, staticFile } from "remotion";

/**
 * Nhạc nền đã hạ dưới lời + SFX, trộn sẵn bởi scripts/mix.py theo cùng timeline (out/audio-plan.json). Đổi cảnh, lời hay
 * mốc SFX thì chạy lại `node scripts/audio-plan.mjs && uv run --no-project --with numpy python scripts/mix.py`.
 */
export const Soundtrack: React.FC = () => <Audio src={staticFile("music/bed.wav")} />;
