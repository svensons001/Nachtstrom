#!/usr/bin/env python3
"""Render an original 180-second dark EBM/darkwave instrumental."""
from pathlib import Path
import math
import wave
import numpy as np

SR = 44_100
BPM = 120
SECONDS = 180
N = SR * SECONDS
BEAT = 60.0 / BPM
BAR = 4 * BEAT
OUT = Path(__file__).resolve().parent / "Nachtstrom.wav"
rng = np.random.default_rng(2231)
mix = np.zeros((N, 2), dtype=np.float32)

def bounds(start, length):
    a = max(0, int(round(start * SR)))
    b = min(N, a + max(0, int(round(length * SR))))
    return a, b

def put(start, sig, amp=1.0, pan=0.0):
    if len(sig) == 0:
        return
    a, b = bounds(start, len(sig) / SR)
    sig = np.asarray(sig[:b-a], dtype=np.float32)
    pan = float(np.clip(pan, -1, 1))
    left = math.sqrt((1-pan) * 0.5)
    right = math.sqrt((1+pan) * 0.5)
    mix[a:b, 0] += sig * (amp * left)
    mix[a:b, 1] += sig * (amp * right)

def envelope(t, attack, release, length):
    env = np.ones_like(t, dtype=np.float32)
    if attack > 0:
        env *= np.minimum(t / attack, 1.0)
    if release > 0:
        env *= np.minimum(np.maximum((length - t) / release, 0.0), 1.0)
    return env

def midi_hz(note):
    return 440.0 * (2.0 ** ((note - 69) / 12.0))

def note(start, length, midi, amp, voice="bass", pan=0.0, variant=0):
    n = min(int(round(length * SR)), N - max(0, int(round(start * SR))))
    if n <= 0:
        return
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_hz(midi)
    phase = (2.0 * np.pi * f * t).astype(np.float32)
    if voice == "bass":
        # Rounded saw with a sub and a short filter-like brightness envelope.
        bright = np.exp(-t * 4.2)
        sig = (np.sin(phase) + 0.38*np.sin(2*phase) +
               0.20*np.sin(3*phase) + 0.10*np.sin(4*phase) +
               0.30*np.sin(phase*0.5))
        sig *= (0.70 + 0.30*bright)
        env = envelope(t, 0.008, 0.045, length) * np.exp(-t * 0.8)
        sig = np.tanh(sig * 1.45) * env
    elif voice == "pad":
        lfo = 0.92 + 0.08*np.sin(2*np.pi*0.17*t + variant)
        sig = (np.sin(phase) + 0.47*np.sin(phase*1.003 + 0.2) +
               0.25*np.sin(phase*2.0 + 0.4) + 0.12*np.sin(phase*3.01))
        env = envelope(t, 0.8, 1.2, length)
        sig = sig * env * lfo * 0.43
    elif voice == "lead":
        sig = (np.sin(phase) + 0.42*np.sin(phase*2.01) +
               0.20*np.sin(phase*3.99))
        env = envelope(t, 0.008, 0.10, length) * np.exp(-t*1.0)
        trem = 0.83 + 0.17*np.sin(2*np.pi*5.2*t + variant)
        sig = np.tanh(sig*1.5) * env * trem
    elif voice == "pulse":
        sig = np.sin(phase) + 0.18*np.sin(phase*2.0)
        sig *= envelope(t, 0.01, 0.20, length) * np.exp(-t*2.0)
    else:
        raise ValueError(voice)
    put(start, sig.astype(np.float32), amp, pan)

def kick(start, amp=0.72):
    length = 0.30
    n = int(length * SR)
    t = np.arange(n, dtype=np.float32) / SR
    freq = 43.0 + 105.0*np.exp(-t*28.0)
    phase = (2*np.pi*np.cumsum(freq)/SR).astype(np.float32)
    body = np.sin(phase) * np.exp(-t*13.0)
    click = rng.standard_normal(n).astype(np.float32) * np.exp(-t*130.0) * 0.12
    put(start, np.tanh((body+click)*1.4).astype(np.float32), amp, -0.04)

def snare(start, amp=0.25):
    length = 0.22
    n = int(length*SR)
    t = np.arange(n, dtype=np.float32)/SR
    noise = rng.standard_normal(n).astype(np.float32)
    # Dark, short noise burst with a low tuned body.
    noise *= np.exp(-t*22.0)
    body = 0.45*np.sin(2*np.pi*185*t)*np.exp(-t*18.0)
    put(start, np.tanh((noise*0.45+body)*1.2).astype(np.float32), amp, 0.10)

def hat(start, open_hat=False, amp=0.11, pan=0.0):
    length = 0.26 if open_hat else 0.055
    n = int(length*SR)
    t = np.arange(n, dtype=np.float32)/SR
    noise = rng.standard_normal(n).astype(np.float32)
    # High-pass noise via first difference; then fast exponential decay.
    high = np.concatenate(([0.0], np.diff(noise))).astype(np.float32)
    decay = 11.0 if open_hat else 78.0
    sig = high*np.exp(-t*decay)
    put(start, sig, amp, pan)

def section(bar):
    if bar < 8: return "intro"
    if bar < 24: return "groove"
    if bar < 40: return "hook"
    if bar < 48: return "break"
    if bar < 64: return "groove2"
    if bar < 72: return "build"
    if bar < 88: return "final"
    return "coda"

# A moody D-minor / Bb / F / C progression, one chord every four bars.
chords = [(50,53,57), (46,50,53), (41,45,48), (48,52,55)]
for block in range(0, 88, 4):
    chord = chords[(block//4) % len(chords)]
    s = block*BAR
    sec = section(block)
    level = 0.42 if sec in ("intro","break","coda") else 0.30
    for j, pitch in enumerate(chord):
        note(s, 8.0 if block < 84 else 7.0, pitch, level/(1+j*0.14),
             "pad", pan=(-0.48 + 0.48*j), variant=j*0.7)

# A quiet high pad blooms into a distant, cold glow in the intro and build.
for start, length, pitch in [(2,14,74),(10,8,77),(128,15,81),(136,8,77)]:
    note(start,length,pitch,0.085,"pad",pan=0.25)

bass_patterns = [
    [0,0,7,0, 0,3,5,7],
    [0,0,10,7, 0,3,5,3],
    [0,7,10,7, 0,5,3,7],
    [0,0,7,10, 7,5,3,5],
]
minor_scale = [0,2,3,5,7,10,12,15]
motif = [0,3,5,7,5,3,2,3, 0,3,7,10,7,5,3,2]

for bar in range(90):
    sec = section(bar)
    t0 = bar*BAR
    if sec == "intro":
        # A small heartbeat enters late in the intro.
        if bar >= 4:
            kick(t0,0.27)
            note(t0,0.42,38,0.15,"pulse",pan=-0.06)
        if bar >= 6:
            for eighth in (1,3,5,7):
                hat(t0+eighth*0.25,False,0.035,(-0.4 if eighth%2 else 0.4))
        continue

    if sec == "break":
        # Remove the dance kick; leave a breathing low pulse and the pads.
        if bar in (42,46):
            kick(t0,0.26)
        if bar >= 44:
            for eighth in (3,7):
                hat(t0+eighth*0.25,False,0.025,0.35)
        continue

    if sec == "coda":
        if bar == 88:
            kick(t0,0.46)
            note(t0,1.8,38,0.27,"bass",pan=-0.05)
        continue

    groove_gain = {"groove":0.76,"hook":1.0,"groove2":0.82,"build":0.58,"final":1.05}[sec]
    # Four-on-the-floor with a dry backbeat.
    for beat in range(4):
        beat_t=t0+beat*BEAT
        kick(beat_t,0.72*groove_gain)
        if beat in (1,3):
            snare(beat_t,0.19*groove_gain)
        if beat in (1,3):
            hat(beat_t+0.25,True,0.075*groove_gain,0.34 if beat==1 else -0.34)
    # Closed eighth hats, alternating sides.
    if sec != "build":
        for eighth in range(8):
            if eighth in (0,2,4,6): continue
            hat(t0+eighth*0.25,False,0.065*groove_gain,0.35 if eighth%4==1 else -0.35)
    # Sequence of eighth-note bass pulses; each four-bar cell evolves.
    if sec in ("groove","hook","groove2","final"):
        pat=bass_patterns[(bar//4)%len(bass_patterns)]
        for eighth,degree in enumerate(pat):
            pitch=38+degree
            amp=(0.36 if sec in ("hook","final") else 0.30)*groove_gain
            note(t0+eighth*0.25,0.225,pitch,amp,"bass",pan=-0.03)
    elif sec=="build":
        if bar%2==0:
            for eighth in (0,2,4,6):
                note(t0+eighth*0.25,0.20,38+(7 if eighth in (2,6) else 0),
                     0.19*groove_gain,"bass",pan=-0.03)
        for sixteenth in range(16):
            if sixteenth%4==3:
                hat(t0+sixteenth*0.125,False,0.04+0.012*(bar-64),0.3)

    # Bright, minor-key arpeggio arrives in waves instead of staying constant.
    if sec in ("hook","groove2","final"):
        for eighth in range(8):
            idx=(eighth + (bar%2)*2 + (bar//4)%4) % len(motif)
            pitch=62+minor_scale[motif[idx] % len(minor_scale)]
            if idx in (0,4,8,12): pitch-=12
            note(t0+eighth*0.25+0.015,0.18,pitch,
                 (0.14 if sec!="final" else 0.16)*groove_gain,"lead",
                 pan=0.18 if eighth%2==0 else -0.18,variant=eighth*0.4)
    elif sec=="groove" and bar%4 in (2,3):
        # Sparse answer notes in the verses.
        for eighth in (2,6):
            idx=(bar+eighth//2)%len(motif)
            note(t0+eighth*0.25,0.15,74+minor_scale[motif[idx]%len(minor_scale)],
                 0.065, "lead", pan=0.2 if eighth==2 else -0.2)

# Intro and breakdown tension: filtered-style noise swells, kept low in the mix.
for start,length,amp in [(0,15,0.028),(80,15,0.022),(128,15,0.030)]:
    n=int(length*SR); t=np.arange(n,dtype=np.float32)/SR
    noise=rng.standard_normal(n).astype(np.float32)
    low=np.convolve(noise,np.ones(24,dtype=np.float32)/24,mode="same")
    swell=np.sin(np.pi*np.clip(t/length,0,1))**1.3
    put(start,low*swell,amp,pan=0.10)

# Gentle stereo delay. The last seconds fade to silence without shortening the file.
dry=mix.copy()
for delay_s,gain,swap in [(0.285,0.14,True),(0.430,0.085,False),(0.610,0.045,True)]:
    d=int(round(delay_s*SR))
    if swap:
        mix[d:,0]+=dry[:-d,1]*gain
        mix[d:,1]+=dry[:-d,0]*gain
    else:
        mix[d:,0]+=dry[:-d,0]*gain
        mix[d:,1]+=dry[:-d,1]*gain

# Sidechain-like breathing from each quarter-note kick, then soft analog-style saturation.
t=np.arange(N,dtype=np.float32)/SR
phase=np.mod(t,BEAT)
pump=0.77+0.23*(1.0-np.exp(-phase/0.095))
mix *= pump[:,None]
mix=np.tanh(mix*1.7).astype(np.float32)
# Leave headroom; normalize deterministically.
peak=float(np.max(np.abs(mix)))
if peak>0: mix *= (0.88/peak)
# Exact 180.000 s frame count; short fade only affects samples, not duration.
fade=int(0.45*SR)
mix[-fade:] *= np.linspace(1.0,0.0,fade,dtype=np.float32)[:,None]
pcm=np.clip(mix,-1,1)
pcm=(pcm*32767.0).astype('<i2')
OUT.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(OUT),'wb') as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes(pcm.tobytes())
print(f"Wrote {OUT} | {N} frames | {N/SR:.3f}s | peak={np.max(np.abs(pcm))/32768:.3f}")