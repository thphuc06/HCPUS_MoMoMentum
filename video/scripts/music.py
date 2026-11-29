"""Generate an original, deterministic electronic underscore locally (numpy + stdlib).
No samples, external recordings, services or credentials. 88 BPM, D minor / Bb / F / C.
Run from video/: uv run python scripts/music.py
"""
from pathlib import Path
import wave
import numpy as np

SR = 44100
DURATION = 185
rng = np.random.default_rng(27)
mix = np.zeros((SR * DURATION, 2), dtype=np.float32)
beat = 60 / 88


def note(start, duration, midi, gain, kind="pad", pan=0):
    t = np.arange(int(duration * SR)) / SR
    hz = 440 * 2 ** ((midi - 69) / 12)
    if kind == "pad":
        signal = (np.sin(2*np.pi*hz*t) + .23*np.sin(2*np.pi*hz*2.002*t))
        env = np.minimum(t / .5, 1) * np.minimum((duration-t)/.8, 1)
    elif kind == "pluck":
        signal = np.sin(2*np.pi*hz*t) + .14*np.sin(2*np.pi*hz*2*t)
        env = (1-np.exp(-t*180))*np.exp(-t*4) * np.minimum((duration-t)/.1,1)
    else:
        signal = np.sin(2*np.pi*hz*t)
        env = np.minimum(t/.03,1)*np.exp(-t*2)*np.minimum((duration-t)/.1,1)
    audio = (signal*env*gain).astype(np.float32)
    put(start, audio, pan)
    if kind == "pluck":
        put(start+beat*.75, audio*.18, -pan)


def put(start, audio, pan=0):
    a = int(start*SR)
    n = min(len(audio), len(mix)-a)
    if n <= 0:
        return
    mix[a:a+n,0] += audio[:n] * np.sqrt((1-pan)/2)
    mix[a:a+n,1] += audio[:n] * np.sqrt((1+pan)/2)


chords = [(50,57,60,65), (46,53,57,60), (48,53,57,60), (48,55,58,62)]
for bar in range(int(DURATION/(beat*4))+1):
    start = bar*beat*4
    chord = chords[(bar//2)%4]
    for i, pitch in enumerate(chord):
        note(start,beat*4+.8,pitch,.038,"pad",(i-1.5)*.3)
    # Sparse rhythm and a soft upper motif; no insistent lead melody under narration.
    for step in range(8):
        at = start+step*beat/2
        if step in (0,3,6):
            note(at,1.5,chord[(step+bar)%4]+12,.045,"pluck",.35*(-1)**step)
        if step in (0,4):
            note(at,.8,chord[0]-12,.095,"bass")
            t=np.arange(int(.18*SR))/SR
            put(at, (.065*np.sin(2*np.pi*(48*t+8*(1-np.exp(-25*t))))*np.exp(-t*24)).astype(np.float32))
        if bar>3:
            noise=rng.normal(0,1,int(.045*SR))
            noise=np.diff(noise,prepend=0)
            env=np.exp(-np.arange(len(noise))/SR*100)
            put(at,(noise*env*.006).astype(np.float32),.3)

# Gentle section accents, not notification sounds or simulated UI confirmations.
for at in (0, 43, 102, 146, 172):
    for i,pitch in enumerate((74,77,81)):
        note(at+i*.12,2.8,pitch,.026,"pluck",(i-1)*.4)
fade=np.minimum(np.arange(len(mix))/SR/2,1)*np.minimum((len(mix)-np.arange(len(mix)))/SR/4,1)
mix *= fade[:,None]
peak=float(np.max(np.abs(mix)))
mix *= .65/max(peak, .001)
out=Path('public/music/foresight-bed.wav')
out.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(out),'wb') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((mix*32767).astype('<i2').tobytes())
print(f'{out}: {DURATION}s, stereo {SR} Hz, peak {np.max(np.abs(mix)):.3f}')
