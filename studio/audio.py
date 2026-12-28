"""Voice, original synthesised sound design and mix. No third-party audio samples are used."""
import importlib.util, json, re
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from .core import CFG, DATA, ROOT, checkpoint, digest, run

SR = 48000
_tts = _asr = None

def production(pid): return json.loads((ROOT / "productions" / pid / "production.json").read_text(encoding="utf-8"))
def events_fn(pid):
    s = importlib.util.spec_from_file_location("ev_" + pid, ROOT / "productions" / pid / "events.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m.events

def sound_module(pid):
    """Each production owns its sound design: ROOTS (key per shot), MAJOR, QUIET, sfx(shot, D, events, put, synth)."""
    s = importlib.util.spec_from_file_location("snd_" + pid, ROOT / "productions" / pid / "sound.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m

def tts(text, v):
    """Cached synthesis: a sentence is only spoken once per voice setting."""
    global _tts
    for a, b in v.get("say", {}).items(): text = re.sub(rf"\b{a}\b", b, text)      # pronunciation only; captions keep the spelling
    p = DATA / "cache/voice" / f"{digest(text, v)}.wav"
    if not p.exists():
        if _tts is None:
            from kokoro_onnx import Kokoro
            _tts = Kokoro(str(DATA / "models/kokoro-v1.0.onnx"), str(DATA / "models/voices-v1.0.bin"))
        x, sr = _tts.create(text, voice=v["voice"], speed=v["speed"], lang=v["lang"], sentence_pause=.22)
        p.parent.mkdir(parents=True, exist_ok=True); sf.write(p, x, sr)
    x, sr = sf.read(p, dtype="float32")
    return resample_poly(x, SR // 8000, sr // 8000)

def asr(path, lang):
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel("base", device="cpu", compute_type="int8", download_root=str(DATA / "models/whisper"), cpu_threads=6)
    seg, _ = _asr.transcribe(str(path), language=lang, word_timestamps=True, beam_size=5)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in seg for w in s.words]

LEAD = 0.12
def timeline(pid):
    """One picture master for all languages: each shot lasts as long as its longest narration."""
    P, fps, t, shots = production(pid), CFG["render"]["fps"], 0., []
    for s in P["shots"]:
        checkpoint()
        d = {l: len(tts(s["vo"][l], v)) / SR for l, v in P["languages"].items()}
        n = round((max(d.values()) + LEAD + s["pad"]) * fps)
        shots.append({"id": s["id"], "start": t, "duration": n / fps, "frames": n, "voice": {l: round(x, 3) for l, x in d.items()}}); t += n / fps
    return {"shots": shots, "duration": t, "fps": fps}

# --- word timing: known script text, placed on recognised word times -------------
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
def align(text, heard, dur):
    """Map script words to times; anchors where recognition agrees, interpolation elsewhere."""
    import difflib
    W = text.split(); a, b = [norm(w) for w in W], [norm(h[0]) for h in heard]
    st = [None] * len(W); en = [None] * len(W)
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(m.size): st[m.a + k], en[m.a + k] = heard[m.b + k][1:]
    i = 0
    while i < len(W):
        if st[i] is not None: i += 1; continue
        j = i
        while j < len(W) and st[j] is None: j += 1
        t0 = en[i - 1] if i else 0.; t1 = st[j] if j < len(W) else dur
        wt = [len(a[k]) + 1 for k in range(i, j)]; c = t0
        for k, x in zip(range(i, j), wt): st[k] = c; c += (t1 - t0) * x / sum(wt); en[k] = c
        i = j
    return [(w, max(0, s), min(dur, max(e, s + .05))) for w, s, e in zip(W, st, en)]

# --- synthesised sound design --------------------------------------------------
rng = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
    return x
def noise(d): return rng.standard_normal(int(d * SR))
def fade(x, a=.01, b=.05):
    x = x.copy(); n, m = max(1, int(a * SR)), max(1, int(b * SR)); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def modal(fs, ds, d, amps=None):
    t = T(d); return sum((amps[i] if amps else 1 / (i + 1)) * np.sin(2 * np.pi * f * t + i) * np.exp(-t * k) for i, (f, k) in enumerate(zip(fs, ds)))
def snap():
    tw = T(.7); y = np.zeros(int(1.1 * SR)); c = filt(noise(.06), 900) * np.exp(-T(.06) * 70); y[:len(c)] += c * .9
    tw = np.sin(2 * np.pi * (260 * tw + 520 * (1 - np.exp(-tw * 9)) / 9 * 2)) * np.exp(-tw * 7); y[:len(tw)] += tw * .35
    m = modal([212, 587, 1130, 1890, 2710], [6, 8, 11, 14, 18], 1.0); y[:len(m)] += m * .22; return y
def boom(d=1.4, f=48): t = T(d); return np.sin(2 * np.pi * (f * t + 55 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 3.4) + .25 * filt(noise(d), None, 180) * np.exp(-t * 9)
def clank(p=1.): return modal([p * f for f in (180, 431, 905, 1433, 2210, 3170)], [7, 9, 12, 15, 20, 26], .9) * .4 + np.pad(filt(noise(.03), 1500) * .5, (0, int(.9 * SR) - int(.03 * SR)))
def wind(d): t = T(d); return fade(filt(noise(d), 180, 1100) * (.25 + .75 * np.linspace(0, 1, len(t)) ** 1.5), .05, .06) * .8
def screech(d):
    t = T(d); k = 1 - t / d; f = np.cumsum(1500 + 900 * k + 60 * np.sin(2 * np.pi * 31 * t)) / SR
    return fade((np.sin(2 * np.pi * f) * .22 + np.sin(2 * np.pi * f * 1.51) * .12 + filt(noise(d), 2200, 9000) * .5) * (k ** .6), .01, .05)
def whirr(d, tr):
    t = T(d); sp = np.interp(t, [0, d * .12, tr, tr + (d - tr) * .24, tr + (d - tr) * .26, d], [2, 2, 19, 19, 0, 0]); ph = np.cumsum(sp) / SR
    return (np.sin(2 * np.pi * ph * 9) * .18 + np.sin(2 * np.pi * ph * 14) * .1 + filt(noise(d), 300, 2500) * .22 * (np.sin(np.pi * ph * 2.5) ** 6)) * np.clip(sp / 19, 0, 1)
def crowd(d):
    t = T(d); y = np.zeros_like(t)
    for _ in range(26):
        f = rng.uniform(170, 420); v = np.cumsum(f * (1 + .04 * np.sin(2 * np.pi * rng.uniform(3, 6) * t + rng.uniform(0, 6)))) / SR
        y += sum(np.sin(2 * np.pi * v * h) * g for h, g in ((1, .5), (2, .5), (3, .35), (4, .16))) * np.clip((t - rng.uniform(0, .35)) * 4, 0, 1)
    return fade((y / 26 + filt(noise(d), 700, 3200) * .10) * np.exp(-t * .9), .05, .4)
def chime(): return modal([659.3, 987.8, 1318.5], [2.4, 3, 4], 2.0, [.5, .4, .2])
from types import SimpleNamespace
_S = SimpleNamespace(snap=snap, boom=boom, clank=clank, wind=wind, screech=screech, whirr=whirr, crowd=crowd, chime=chime, modal=modal, filt=filt, noise=noise, fade=fade, T=T, SR=SR, np=np)      # synth toolbox handed to sound modules

def reverb(x, d=1.1, mix=.2):
    n = noise(d) * np.exp(-T(d) * 5.5); n = filt(n, 200, 5000); n /= np.sqrt((n ** 2).sum()); return x + mix * fftconvolve(x, n)[:len(x)]

def score(pid, tl):
    """Original low pulse and pad; key centre rises for 1854 and resolves at the end."""
    N = int(tl["duration"] * SR) + SR; y = np.zeros(N); t = np.arange(N) / SR; at = {s["id"]: s for s in tl["shots"]}
    mod = sound_module(pid); roots, MAJOR, QUIET = mod.ROOTS, mod.MAJOR, mod.QUIET
    for k, s in at.items():
        a, d = int(s["start"] * SR), s["duration"]; tt = T(d + .5); r = roots[k]; major = k in MAJOR
        pad = sum(g * np.sin(2 * np.pi * r * m * (1 + dt) * tt + p) for m, g, p in ((2, .4, 0), (3, .28, 1), (4 * (1.26 if major else 1.189), .16, 2), (6, .1, 3)) for dt in (-.0018, .0018))
        pad = fade(pad * (.8 + .2 * np.sin(2 * np.pi * .4 * tt)), .35, .5); y[a:a + len(pad)] += pad[:N - a] * .16
    beat = 60 / 104
    for i in range(int(tl["duration"] / beat * 2)):
        b = i * beat / 2; k = next((s for s in tl["shots"] if s["start"] <= b < s["start"] + s["duration"]), None)
        if not k or k["id"] in QUIET: continue
        a = int(b * SR); r = roots[k["id"]]
        q = T(.22); n = np.sin(2 * np.pi * r * 2 * q) * np.exp(-q * 16) * (.34 if i % 4 == 0 else .16); y[a:a + len(n)] += n[:N - a]
        if i % 2: h = filt(noise(.04), 6000) * np.exp(-T(.04) * 110) * .06; y[a:a + len(h)] += h[:N - a]
    return y

def sfx(pid, tl):
    E = events_fn(pid); mod = sound_module(pid); N = int(tl["duration"] * SR) + 2 * SR; y = np.zeros(N)
    def put(t, x, g=1.): a = max(0, int(t * SR)); x = x[:N - a]; y[a:a + len(x)] += x * g
    for s in tl["shots"]:
        t0, D, k = s["start"], s["duration"], s["id"]; e = E(k, D)
        mod.sfx(k, D, e, lambda t, x, g=1., t0=t0: put(t0 + t, x, g), _S)
    return reverb(y)

def mix(pid, lang, tl, out):
    checkpoint(); P = production(pid); N = int(round(tl["duration"] * SR)); vo = np.zeros(N + SR); words = []
    out.mkdir(parents=True, exist_ok=True)
    for s, m in zip(P["shots"], tl["shots"]):
        x = tts(s["vo"][lang], P["languages"][lang]); a = int((m["start"] + LEAD) * SR); vo[a:a + len(x)] += x
        w = out / f"_{s['id']}.wav"; sf.write(w, x, SR); h = asr(w, lang); w.unlink()
        words.append({"shot": s["id"], "words": [(t, round(m["start"] + LEAD + b, 3), round(m["start"] + LEAD + c, 3)) for t, b, c in align(s["vo"][lang], h, len(x) / SR)], "heard": " ".join(z[0] for z in h)})
    vo = filt(vo[:N], 75); vo /= np.abs(vo).max(); vo = np.tanh(vo * 1.6) / np.tanh(1.6) * .8
    env = np.sqrt(sosfilt(butter(1, 5, "low", fs=SR, output="sos"), vo ** 2).clip(0)); duck = 1 / (1 + 9 * env)     # sidechain under speech
    fx, mu = sfx(pid, tl)[:N], score(pid, tl)[:N]
    tail = np.ones(N); k = min(N, int(.9 * SR)); tail[-k:] = .3 + .7 * np.cos(np.linspace(0, np.pi / 2, k)) ** 2; j = min(N, int(.04 * SR)); tail[-j:] *= np.linspace(1, 0, j); fx, mu = fx * tail, mu * tail      # settle without falling silent: the film loops
    m = vo + np.tanh(fx * .62) * (.35 + .65 * duck) * .72 + mu * .5 * duck; d = int(.012 * SR)
    side = np.roll(filt(fx, 400), d) * .10 * duck
    raw = out / f"mix_{lang}_raw.wav"; st = np.stack([m + side, m - side], 1); sf.write(raw, st / max(1, np.abs(st).max() / .95), SR, subtype="PCM_24")
    # measure, apply one constant gain, catch peaks: keeps the punch that dynamic normalisation flattens
    final, gain = out / f"mix_{lang}.wav", 0.
    for _ in range(2):
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.70:attack=2:release=80:level=disabled", "-ar", SR, "-c:a", "pcm_s24le", final], 120)
        lo = run(["ffmpeg", "-hide_banner", "-nostats", "-i", final, "-af", "ebur128", "-f", "null", "-"], 120); gain += -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", lo)[-1])
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.70:attack=2:release=80:level=disabled", "-ar", SR, "-c:a", "pcm_s24le", final], 120)
    raw.unlink(); (out / f"words_{lang}.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    return final
