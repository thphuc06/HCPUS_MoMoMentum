"""Mix licensed A/B music and original narration; reuse the approved video stream.
Run in video/: node scripts/audio-plan.mjs && uv run python scripts/mix-ab.py
Source MP3s are local-only; see README for attribution and source links.
"""
import json
import io
import subprocess
import wave
from pathlib import Path
import numpy as np

SR = 48000
FF = Path('node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe').resolve()
plan = json.loads(Path('out/audio-plan.json').read_text())
length = round(plan['total'] / 30 * SR)


def decode(path):
    result = subprocess.run([str(FF), '-v', 'error', '-i', str(path), '-f', 'wav',
                             '-acodec', 'pcm_s16le', '-ar', str(SR), '-ac', '2', '-'],
                            check=True, capture_output=True)
    with wave.open(io.BytesIO(result.stdout), 'rb') as f:
        raw = f.readframes(f.getnframes())
    return np.frombuffer(raw, dtype='<i2').astype(np.float32).reshape(-1, 2) / 32768


def write(path, audio):
    assert np.max(np.abs(audio)) < 1, 'Clipping before normalization'
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((audio * 32767).astype('<i2').tobytes())


tracks = {key: decode(f'public/music/track-{key}.mp3') for key in ('a', 'b')}
for key, audio in tracks.items():
    rms = float(np.sqrt(np.mean(audio**2)))
    tracks[key] = audio * (.10 / rms)

starts = {}
speech = []
voice = np.zeros((length, 2), np.float32)
offset = 0
for scene in plan['scenes']:
    starts[scene['id']] = offset / 30
    for item in scene['voice']:
        start = round((offset + item['from']) / 30 * SR)
        data = decode(Path('public') / item['file'])
        count = min(len(data), round(item['len'] / 30 * SR), length - start)
        voice[start:start+count] += data[:count]
        speech.append(((offset + item['from'])/30, (offset+item['from']+item['len'])/30))
    offset += scene['duration'] - 10

# Change music at actual scene boundaries. Crossfade 1.6 seconds; no long overlay.
sections = [('b', 0, 2), ('a', starts['1'], 2), ('b', starts['4'], 24),
            ('a', starts['5'], 67), ('b', starts['7'], 43), ('a', starts['9'], 126)]
bed = np.zeros_like(voice)
cross = 1.6
for i, (key, start, source) in enumerate(sections):
    end = sections[i+1][1] if i+1 < len(sections) else length/SR
    begin = max(0, start-cross/2) if i else 0
    finish = min(length/SR, end+cross/2) if i+1 < len(sections) else end
    a, b = round(begin*SR), round(finish*SR)
    source_start = round(source*SR)
    clip = tracks[key][source_start:source_start+b-a].copy()
    assert len(clip) == b-a, f'Track {key} too short'
    t = np.arange(len(clip))/SR + begin
    gain = np.ones(len(clip))
    if i: gain *= np.sin(np.clip((t-begin)/cross,0,1)*np.pi/2)
    if i+1 < len(sections): gain *= np.cos(np.clip((t-(end-cross/2))/cross,0,1)*np.pi/2)
    bed[a:b] += clip*gain[:,None]
    print(f'{key.upper()}: {begin:.2f}–{finish:.2f}s (source {source}s)')

write('public/music/foresight-ab-bed.wav', bed)
t = np.arange(length)/SR
duck = np.zeros(length)
for start,end in speech:
    duck = np.maximum(duck, np.minimum(np.clip((t-start+10/30)/(10/30),0,1), np.clip((end+36/30-t)/(36/30),0,1)))
fade = np.clip(np.minimum(t/1.5, (length/SR-t)/(70/30)),0,1)
bookends = np.maximum(np.clip(starts['1']-t,0,1), np.clip(t-starts['10'],0,1))
music = bed*((.22-.17*duck)*fade*bookends)[:,None]
assert not np.any(music[round(starts['1']*SR):round(starts['10']*SR)])
mix = voice + music
write('out/story-ab-mix.wav', mix)
print(f'Music only: intro ends {starts["1"]:.2f}s; outro starts {starts["10"]:.2f}s')
print(f'Duration {length/SR:.3f}s; peak {np.max(np.abs(mix)):.3f}; voices {len(speech)}')
