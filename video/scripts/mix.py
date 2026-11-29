"""Trộn âm thanh video demo: lời đọc gốc + nhạc nền chạy suốt (tự hạ dưới lời) + SFX tổng hợp tại máy.

Chạy trong video/:
    node scripts/audio-plan.mjs        # out/audio-plan.json: timeline, giây đầu cảnh, mốc SFX (từ scenes.ts, storyBeats.ts)
    uv run --no-project --with numpy python scripts/mix.py
Ra:
    public/music/bed.wav   nhạc đã hạ dưới lời + SFX (Soundtrack.tsx phát khi xem trong Studio và khi render)
    out/mix.wav            bed + lời, dùng để mux vào bản render (xem README)

Nhạc nguồn (MP3 tải từ Pixabay, không commit) đặt ở MUSIC["file"]. SFX không dùng sample: mọi tiếng tạo bằng numpy, seed
cố định nên chạy lại cho cùng kết quả.
"""
import io
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
FF = Path("node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe").resolve()
MUSIC = {
    "file": "public/music/bed-src.mp3",
    "fallback": "public/music/track-a.mp3",
    # "end": khớp đoạn kết của bài với cuối video (bỏ bớt đầu bài nếu bài dài hơn); "start": chạy từ giây `offset`.
    "align": "end",
    "offset": 0.0,
    # Bài ngắn hơn video: nối lại từ giây này bằng crossfade.
    "loop_from": 30.0,
}
# Mức nhạc khi không có lời, theo id cảnh; dưới lời nhân DUCK. Dưới lời ≈ 0,063 (bản 27/11 dùng 0,05, chủ dự án chọn nền nhỏ suốt video ngày 29/11).
LEVEL = {"0": 0.24, "4": 0.17, "6": 0.16, "9": 0.19, "10": 0.30}
LEVEL_APP = 0.14
DUCK = 0.45
SFX_BUS = 0.55

rng = np.random.default_rng(7)
plan = json.loads(Path("out/audio-plan.json").read_text(encoding="utf-8"))
length = round(plan["total"] / 30 * SR)
T = np.arange(length) / SR


def decode(path):
    res = subprocess.run([str(FF), "-v", "error", "-i", str(path), "-f", "wav", "-acodec", "pcm_s16le",
                          "-ar", str(SR), "-ac", "2", "-"], check=True, capture_output=True)
    with wave.open(io.BytesIO(res.stdout), "rb") as f:
        raw = f.readframes(f.getnframes())
    return np.frombuffer(raw, dtype="<i2").astype(np.float32).reshape(-1, 2) / 32768


def write(path, audio):
    peak = float(np.max(np.abs(audio)))
    assert peak < 1, f"Clipping trước chuẩn hóa ({peak:.3f}) ở {path}"
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((audio * 32767).astype("<i2").tobytes())


# ---------- SFX ----------
def t_(dur):
    return np.arange(int(dur * SR)) / SR


def stereo(x, pan=0.0):
    """pan -1 trái … 1 phải, luật công suất không đổi; nhận mono hoặc (pan theo mẫu) mảng."""
    a = (np.asarray(pan) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1)


def onepole_lp(x, cutoff):
    """Lọc thông thấp một cực, cutoff (Hz) có thể đổi theo mẫu."""
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=np.float64), x.shape)
    k = (1 - np.exp(-2 * np.pi * cutoff / SR)).tolist()
    xs = x.tolist()
    y = [0.0] * len(xs)
    acc = 0.0
    for i in range(len(xs)):  # list thuần nhanh hơn chỉ mục mảng numpy nhiều lần
        acc += k[i] * (xs[i] - acc)
        y[i] = acc
    return np.array(y)


def glide(f0, f1, dur, curve=1.0):
    t = t_(dur)
    f = f0 + (f1 - f0) * (t / dur) ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def reverb(x, decay=0.35, mix=0.25, tone=5000):
    """Đuôi vang nhẹ: chập với nhiễu giảm dần (hai kênh khác nhau cho rộng)."""
    n = int(decay * 5 * SR)
    out = np.zeros((len(x) + n, 2))
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / decay)
        ir = onepole_lp(ir, tone)
        ir /= np.sqrt(np.sum(ir**2)) + 1e-9
        size = 1 << int(np.ceil(np.log2(len(x) + n)))
        wet = np.fft.irfft(np.fft.rfft(x[:, ch], size) * np.fft.rfft(ir, size), size)[: len(x) + n]
        out[:, ch] = wet * mix
    out[: len(x)] += x * (1 - mix * 0.5)
    return out


def norm(x, peak):
    return x * (peak / (np.max(np.abs(x)) + 1e-9))


def sfx_tap():
    t = t_(0.09)
    click = np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t / 0.0018) * 0.25
    body = np.sin(2 * np.pi * 1750 * t) * np.exp(-t / 0.012) + 0.6 * np.sin(2 * np.pi * 880 * t) * np.exp(-t / 0.025)
    return stereo(norm(click + body, 0.5), 0.15)


def sfx_tick():
    t = t_(0.35)
    x = np.sin(2 * np.pi * 2637 * t) * np.exp(-t / 0.05) + 0.5 * np.sin(2 * np.pi * 3951 * t) * np.exp(-t / 0.03)
    return reverb(stereo(norm(x, 0.35), -0.1), decay=0.25, mix=0.3)


def sfx_pop():
    x = glide(480, 1150, 0.11, 0.6) * np.exp(-t_(0.11) / 0.04)
    return reverb(stereo(norm(x, 0.4)), decay=0.2, mix=0.2)


def sfx_whoosh(dur=0.75):
    t = t_(dur)
    p = t / dur
    env = np.sin(np.pi * np.clip(p / 0.62, 0, 1) / 2) ** 2 * np.clip((1 - p) / 0.38, 0, 1) ** 1.5
    cutoff = 250 + 4200 * np.sin(np.pi * np.clip(p / 0.7, 0, 1)) ** 2
    out = np.zeros((len(t), 2))
    for ch in range(2):
        out[:, ch] = onepole_lp(onepole_lp(rng.standard_normal(len(t)), cutoff), cutoff * 1.3) * env
    pan = -0.7 + 1.4 * p
    out[:, 0] *= np.cos((pan + 1) * np.pi / 4) * 1.4
    out[:, 1] *= np.sin((pan + 1) * np.pi / 4) * 1.4
    return norm(out, 0.5)


def sfx_hit(big=False):
    dur = 1.1 if big else 0.7
    t = t_(dur)
    sub = glide(95 if big else 80, 42, dur, 0.35) * np.exp(-t / (0.45 if big else 0.28))
    knock = onepole_lp(rng.standard_normal(len(t)), 1800) * np.exp(-t / 0.03)
    shine = (np.sin(2 * np.pi * 1318.5 * t) + 0.7 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t / 0.35) * 0.18
    x = sub + 0.6 * knock + shine
    return reverb(stereo(norm(x, 0.8)), decay=0.5 if big else 0.3, mix=0.3 if big else 0.2)


def sfx_impact():
    """Khung sáng bay (swish ngắn) rồi đáp xuống tiêu đề sau FLY ≈ 0,43 s (StoryPanel.tsx)."""
    sw = sfx_whoosh(0.45) * 0.55
    hit = sfx_hit()
    lead = int(0.40 * SR)
    out = np.zeros((lead + len(hit), 2))
    out[: len(sw)] += sw
    out[lead:] += hit
    return out


def sfx_shimmer(dur=1.6):
    n = int((dur + 0.6) * SR)
    out = np.zeros((n, 2))
    notes = 440 * 2 ** (np.array([3, 5, 7, 10, 12, 15, 17, 19, 22, 24]) / 12) * 2  # ngũ cung cao
    for k in range(70):
        start = (k / 70) ** 0.8 * dur
        f = rng.choice(notes) * (1 + rng.uniform(-0.003, 0.003))
        g = t_(0.4)
        grain = np.sin(2 * np.pi * f * g) * np.exp(-g / 0.07) * rng.uniform(0.3, 1)
        a = int(start * SR)
        out[a : a + len(g)] += stereo(grain, rng.uniform(-0.8, 0.8))
    air = onepole_lp(rng.standard_normal(n), 6000) * np.sin(np.pi * np.clip(np.arange(n) / SR / dur, 0, 1)) * 0.08
    out += stereo(air)
    return reverb(norm(out, 0.4), decay=0.6, mix=0.35)


def sfx_thud():
    t = t_(1.2)
    x = glide(70, 38, 1.2, 0.4) * np.exp(-t / 0.4) + 0.5 * onepole_lp(rng.standard_normal(len(t)), 400) * np.exp(-t / 0.08)
    low_tone = np.sin(2 * np.pi * 220 * t) * np.exp(-t / 0.5) * 0.12  # nốt trầm buồn nhẹ (A3)
    return reverb(stereo(norm(x + low_tone, 0.8)), decay=0.5, mix=0.25)


def sfx_riser(dur=1.4):
    t = t_(dur)
    p = t / dur
    noise = onepole_lp(rng.standard_normal(len(t)), 300 + 7000 * p**2) * p**2.2
    tone = glide(180, 900, dur, 2.0) * p**2.5 * 0.35
    return reverb(stereo(norm(noise + tone, 0.5)), decay=0.3, mix=0.2)


def sfx_chime():
    t = t_(3.2)
    x = np.zeros(len(t))
    for i, f in enumerate([329.63, 415.30, 493.88, 622.25, 739.99]):  # Emaj9
        d = i * 0.035
        g = np.clip(t - d, 0, None)
        partial = np.sin(2 * np.pi * f * g) + 0.25 * np.sin(2 * np.pi * f * 2.01 * g)
        x += partial * np.exp(-g / 1.1) * (t >= d) * (1 - np.exp(-g / 0.01))
    return reverb(stereo(norm(x, 0.45)), decay=0.9, mix=0.4)


SFX = {"tap": sfx_tap, "tick": sfx_tick, "pop": sfx_pop, "whoosh": sfx_whoosh, "impact": sfx_impact,
       "shimmer": sfx_shimmer, "thud": sfx_thud, "riser": sfx_riser, "hit": lambda: sfx_hit(big=True),
       "chime": sfx_chime}
# Dời tiếng so với mốc: whoosh đạt đỉnh đúng điểm chuyển cảnh; riser kết đúng lúc "Enough?".
LEAD = {"whoosh": 0.42}

sfx = np.zeros((length, 2))
cache = {}
for cue in plan["cues"]:
    kind = cue["kind"]
    if kind not in cache:
        cache[kind] = SFX[kind]()
    clip = cache[kind] * cue["gain"]
    a = round((cue["t"] - LEAD.get(kind, 0)) * SR)
    if a < 0:
        clip, a = clip[-a:], 0
    b = min(length, a + len(clip))
    sfx[a:b] += clip[: b - a]
sfx *= SFX_BUS

# ---------- Lời ----------
voice = np.zeros((length, 2))
speech = []
for sc, start_s in zip(plan["scenes"], plan["starts"]):
    for item in sc["voice"]:
        a = round((start_s + item["from"] / 30) * SR)
        data = decode(Path("public") / item["file"])
        n = min(len(data), round(item["len"] / 30 * SR), length - a)
        voice[a : a + n] += data[:n]
        speech.append((start_s + item["from"] / 30, start_s + (item["from"] + item["len"]) / 30))

# ---------- Nhạc ----------
src = Path(MUSIC["file"]) if Path(MUSIC["file"]).exists() else Path(MUSIC["fallback"])
track = decode(src)
track *= 0.10 / float(np.sqrt(np.mean(track**2)))
if MUSIC["align"] == "end" and len(track) >= length:
    bed = track[len(track) - length :].copy()
else:
    a = round(MUSIC["offset"] * SR)
    bed = track[a : a + length].copy()
    xf = round(2.0 * SR)
    while len(bed) < length:
        tail = track[round(MUSIC["loop_from"] * SR) :]
        ramp = np.linspace(0, 1, xf)[:, None]
        bed[-xf:] = bed[-xf:] * np.cos(ramp * np.pi / 2) + tail[:xf] * np.sin(ramp * np.pi / 2)
        bed = np.concatenate([bed, tail[xf:]])
    bed = bed[:length]

level = np.full(length, LEVEL_APP)
for sid, start_s in zip(plan["ids"], plan["starts"]):
    if sid in LEVEL:
        level[round(start_s * SR) :] = LEVEL[sid]
    elif plan["ids"].index(sid) > 0:
        level[round(start_s * SR) :] = LEVEL_APP
k = round(1.0 * SR)  # chuyển mức trong 1 giây
padded = np.concatenate([[0.0], np.cumsum(np.pad(level, (k // 2, k - k // 2 - 1), mode="edge"))])
level = (padded[k:] - padded[:-k]) / k  # trung bình trượt O(n)

duck = np.zeros(length)
for s, e in speech:
    duck = np.maximum(duck, np.minimum(np.clip((T - s + 0.25) / 0.25, 0, 1), np.clip((e + 0.9 - T) / 0.9, 0, 1)))
fade = np.clip(np.minimum(T / 0.6, (length / SR - T) / 2.0), 0, 1)
music = bed * (level * (1 - (1 - DUCK) * duck) * fade)[:, None]

Path("public/music").mkdir(parents=True, exist_ok=True)
write("public/music/bed.wav", music + sfx)
mix = voice + music + sfx
write("out/mix.wav", mix)
print(f"music {src.name}; {len(plan['cues'])} SFX; {len(speech)} voice lines; {length / SR:.2f}s; peak {np.max(np.abs(mix)):.3f}")
