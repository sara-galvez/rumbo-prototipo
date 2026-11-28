"""Pista original para el video demo de Rumbo, generada solo con sintesis.

Uso:
    uv run --with numpy --with scipy python tests/musica.py --dur 90 --out demo/musica/rumbo-tema-90s.wav

Re mayor, 104 BPM. Marimba FM, pad, bajo redondo, kick suave, shaker y clap bajo.
La estructura se reparte segun la duracion: intro, entra el ritmo, levantamiento, cierre.
"""
import argparse

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
BPM = 104
BEAT = 60 / BPM
BAR = 4 * BEAT
FADE = 3.0
SEED = 2026

# Acordes en semitonos MIDI. Base: Dmaj7 Bm7 Gmaj7 A6sus; levantamiento: G A F#m7 Bm7
BASE = [(50, [62, 66, 69, 73]), (47, [62, 66, 69, 71]), (43, [62, 66, 67, 71]), (45, [62, 64, 69, 71])]
LIFT = [(43, [62, 67, 71, 74]), (45, [64, 69, 73, 76]), (42, [61, 66, 69, 73]), (47, [62, 66, 71, 74])]
TONIC = (50, [62, 66, 69, 74])


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def marimba(f, dur=1.2, vel=1.0):
    t = np.arange(int(dur * SR)) / SR
    index = 2.2 * np.exp(-t * 28)  # el brillo del mazo se apaga rapido
    mod = np.sin(2 * np.pi * f * 4.0 * t)
    tone = np.sin(2 * np.pi * f * t + index * mod) + 0.12 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t * 40)
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t * (2.2 + f / 600))
    return vel * tone * env


def pad(freqs, dur, rng):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.07, 0.0, 0.06):
            ph = rng.uniform(0, 2 * np.pi)
            ff = f * 2 ** (det / 12)
            s += np.sin(2 * np.pi * ff * t + ph) + 0.3 * np.sin(4 * np.pi * ff * t + ph)
    att = np.minimum(1, t / 1.2)
    rel = np.minimum(1, (dur - t) / 1.0).clip(0)
    return sosfilt(butter(2, 1800, fs=SR, output="sos"), s * att * rel) / (len(freqs) * 3)


def bass(f, dur):
    t = np.arange(int(dur * SR)) / SR
    env = (1 - np.exp(-t / 0.01)) * np.exp(-t * 1.2) * np.minimum(1, (dur - t) / 0.08).clip(0)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * env


def kick():
    t = np.arange(int(0.35 * SR)) / SR
    f = 48 + 70 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * (1 - np.exp(-t / 0.002))


def noise_hit(rng, dur, lo, hi, decay):
    t = np.arange(int(dur * SR)) / SR
    n = sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), rng.standard_normal(len(t)))
    return n * np.exp(-t * decay) * (1 - np.exp(-t / 0.003))


def add(buf, sig, start, gain, pan=0.0):
    i = int(round(start * SR))
    if i >= buf.shape[1]:
        return
    sig = sig[: buf.shape[1] - i]
    buf[0, i : i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan))
    buf[1, i : i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))


def sections(nbars):
    """Devuelve el nombre de seccion de cada compas segun la duracion total."""
    intro = max(1, round(nbars * 0.18))
    outro = max(1, round(nbars * 0.15))
    lift = max(1, round(nbars * 0.30))
    groove = max(0, nbars - intro - outro - lift)
    a = groove // 2
    return ["intro"] * intro + ["groove"] * a + ["lift"] * lift + ["groove2"] * (groove - a) + ["outro"] * outro


def render(dur):
    rng = np.random.default_rng(SEED)
    n = int(round(dur * SR))
    dry = np.zeros((2, n))
    nbars = int(np.ceil(dur / BAR))
    secs = sections(nbars)
    k = kick()
    # intensidad por seccion: crece hasta el levantamiento y se aligera al cerrar
    drums = {"intro": 0, "groove": 0.6, "lift": 1.0, "groove2": 0.8, "outro": 0.45}
    low = {"intro": 0, "groove": 0.75, "lift": 1.0, "groove2": 0.9, "outro": 0.65}
    for b, sec in enumerate(secs):
        t0 = b * BAR
        prog = LIFT if sec == "lift" else BASE
        root, chord = TONIC if b >= nbars - 2 else prog[b % 4]
        last = b == nbars - 1
        add(dry, pad([hz(m) for m in chord], BAR + 1.0, rng), t0, 0.30 if sec == "lift" else 0.22, rng.uniform(-0.2, 0.2))
        # marimba: arpegio en corcheas; en intro y cierre, solo negras
        step = 1.0 if sec in ("intro", "outro") else 0.5
        notes = chord + [chord[1] + 12, chord[2] + 12]
        for j, beat in enumerate(np.arange(0, 4, step)):
            if last and beat > 0:
                break
            m = notes[rng.integers(len(notes))] if (j % 3 == 2) else notes[j % len(notes)]
            vel = 0.8 + 0.2 * rng.random() - (0.15 if beat % 1 else 0)
            add(dry, marimba(hz(m), vel=vel), t0 + beat * BEAT + rng.normal(0, 0.004), 0.30, 0.45 * np.sin(j * 1.3))
        if sec == "lift":  # melodia de marimba una octava arriba en los tiempos 1 y 3
            for beat in (0, 2.5):
                add(dry, marimba(hz(chord[3] + 12), 1.5), t0 + beat * BEAT, 0.20, -0.3)
        if sec != "intro":
            for beat, ln in ((0, 1.5), (1.5, 1.0), (2.5, 1.5)):
                if not (last and beat > 0):
                    add(dry, bass(hz(root - 12 if root >= 45 else root), ln * BEAT), t0 + beat * BEAT, 0.42 * low[sec])
        g = drums[sec]
        if g and b < nbars - 2:
            for beat in (0, 2):
                add(dry, k, t0 + beat * BEAT, 0.5 * g)
            for e in range(8):
                hit = noise_hit(rng, 0.09, 5000, 11000, 60)
                add(dry, hit, t0 + e * BEAT / 2 + rng.normal(0, 0.003), (0.07 if e % 2 else 0.04) * max(g, 0.7), 0.35)
            if sec in ("lift", "groove2"):
                for beat in (1, 3):
                    add(dry, noise_hit(rng, 0.2, 900, 3500, 22), t0 + beat * BEAT, 0.06, -0.15)
    # reverb: convolucion con ruido decreciente, distinto por canal para dar ancho
    tir = np.arange(int(2.4 * SR)) / SR
    lp = butter(1, 6000, fs=SR, output="sos")
    wet = np.stack([fftconvolve(dry[c], sosfilt(lp, rng.standard_normal(len(tir))) * np.exp(-tir * 2.6), mode="full")[:n] for c in range(2)])
    wet *= np.abs(dry).max() / (np.abs(wet).max() + 1e-12) * 0.35
    mix = dry + wet
    t = np.arange(n) / SR
    mix *= np.minimum(1, t / 0.05)  # sin click al inicio
    mix *= np.clip((dur - t) / FADE, 0, 1) ** 1.5
    peak = 10 ** (-1 / 20)
    mix *= peak / np.abs(mix).max()
    return mix, secs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert a.dur >= 10, "la duracion minima es 10 s"
    mix, secs = render(a.dur)
    pcm = np.round(mix.T * 32767).astype(np.int16)
    wavfile.write(a.out, SR, pcm)
    # autoverificacion
    assert len(pcm) == int(round(a.dur * SR))
    pk = np.abs(pcm).max() / 32767
    assert abs(20 * np.log10(pk) + 1) < 0.05 and np.abs(pcm).max() < 32767
    print(f"{a.out}: {len(pcm) / SR:.3f} s, pico {20 * np.log10(pk):.2f} dBFS, {len(secs)} compases")
    cur, start = secs[0], 0
    for i, s in enumerate(secs + ["fin"]):
        if s != cur:
            print(f"  {start * BAR:6.1f} s a {min(i * BAR, a.dur):6.1f} s  {cur}")
            cur, start = s, i


if __name__ == "__main__":
    main()
