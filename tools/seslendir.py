"""Baykuş Fısıltı'nın sabit cümlelerini doğal bir yapay sesle MP3'e çevirir.

Gerekenler (bir kez):  pip install supertonic lameenc numpy
Kullanım:
    sh build.sh
    node tools/cumleler.js > tools/cumleler.json
    python tools/seslendir.py --ses F2

Çıktı: docs/ses/<dil>/<özet>.mp3 ve docs/ses/clips.json.
Dosya adı, cümlenin FNV-1a özeti; uygulama aynı özeti hesaplayıp kaydı bulur.
Var olan kayıtlar yeniden üretilmez; sesi değiştirmek için --yeniden kullanın.
Model: Supertonic 3 (kod Apache-2.0, model OpenRAIL-M).
"""
import argparse, json, os, sys, time
import numpy as np, lameenc
from supertonic import TTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fnv(s):
    h = 0x811c9dc5
    for b in s.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"

def tidy(wav, sr):
    w = wav.squeeze().astype(np.float32)
    loud = np.where(np.abs(w) > 0.01)[0]
    if len(loud):
        pad = int(0.06 * sr)
        w = w[max(0, loud[0] - pad):min(len(w), loud[-1] + pad)]
    rms = float(np.sqrt(np.mean(w ** 2))) or 1e-6
    w = w * min(0.1 / rms, 0.95 / (float(np.max(np.abs(w))) or 1e-6))
    return w

def mp3(w, sr, path):
    pcm = (np.clip(w, -1, 1) * 32767).astype(np.int16).tobytes()
    e = lameenc.Encoder(); e.set_bit_rate(48); e.set_in_sample_rate(sr); e.set_channels(1); e.set_quality(2)
    with open(path, "wb") as f:
        f.write(e.encode(pcm) + e.flush())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ses", default="F2", help="F1–F5 ya da M1–M5; iki dilde aynı ses kullanılır")
    ap.add_argument("--hiz", type=float, default=0.92)
    ap.add_argument("--yeniden", action="store_true")
    a = ap.parse_args()
    lines = json.load(open(os.path.join(ROOT, "tools", "cumleler.json"), encoding="utf-8"))
    tts = TTS(); style = tts.get_voice_style(a.ses); sr = tts.sample_rate
    out = {"v": 1, "ses": a.ses}
    t0 = time.time(); n = 0
    for lang in ("tr", "en"):
        d = os.path.join(ROOT, "docs", "ses", lang); os.makedirs(d, exist_ok=True)
        keep = set()
        for text in lines[lang]:
            h = fnv(text); keep.add(h)
            p = os.path.join(d, h + ".mp3")
            if os.path.exists(p) and not a.yeniden:
                continue
            wav, _ = tts.synthesize(text, voice_style=style, lang=lang, speed=a.hiz, total_steps=10)
            mp3(tidy(wav, sr), sr, p); n += 1
            if n % 25 == 0:
                print(f"{n} kayıt, {time.time() - t0:.0f} sn", flush=True)
        for f in os.listdir(d):
            if f.endswith(".mp3") and f[:-4] not in keep:
                os.remove(os.path.join(d, f))
        out[lang] = sorted(keep)
    json.dump(out, open(os.path.join(ROOT, "docs", "ses", "clips.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print(f"bitti: {n} yeni kayıt, {time.time() - t0:.0f} sn")

if __name__ == "__main__":
    main()
