"""Turn the Froberger MIDI into a note list, and the Flemish harpsichord recordings into small files.
usage: make_music.py MIDI_DIR SAMPLE_DIR OUT_DIR   (needs ffmpeg)"""
import sys, os, re, json, subprocess, wave, random
import numpy as np, mido
MID, SMP, OUT = sys.argv[1:]; os.makedirs(OUT, exist_ok=True); random.seed(1656)
N = dict(zip(["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"], range(12)))
samples = {}
def pitch(f, named):
    """Measure the real pitch near the note in the file name, allowing for a wrong octave label."""
    p = subprocess.run(["ffmpeg","-v","error","-ss","0.15","-t","1.2","-i",f,"-ac","1","-ar","44100","-f","f32le","-"], capture_output=True).stdout
    x = np.frombuffer(p, np.float32); x = x*np.hanning(len(x)); ac = np.fft.irfft(np.abs(np.fft.rfft(x, 2**18))**2); best = []
    for o in (12, 0, -12):
        hz = 440*2**((named+o-69)/12); lo, hi = int(44100/hz/1.09), int(44100/hz*1.09)+2; c = lo+int(np.argmax(ac[lo:hi])); best.append((ac[c], c))
    top = max(b[0] for b in best); c = next(c for v, c in best if v > .9*top)
    d = (ac[c-1]-ac[c+1])/(2*(ac[c-1]-2*ac[c]+ac[c+1])); return 44100/(c+d)
def one(fn):
    m = re.search(r"_([A-G]#?)(\d)_rr", fn); f = os.path.join(SMP, fn); named = N[m[1]]+12*(int(m[2])+1); hz = pitch(f, named)
    real = 69+12*np.log2(hz/440); out = f"{m[1].replace('#','s')}{m[2]}.m4a"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-af","silenceremove=start_periods=1:start_threshold=-50dB,afade=t=out:st=4.6:d=1.4","-t","6","-ac","2","-c:a","aac","-b:a","128k",os.path.join(OUT,out)], check=True)
    return named, out, float(real)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(12) as ex:
    for n, o, r in ex.map(one, sorted(f for f in os.listdir(SMP) if f.endswith(".wav"))): samples[n] = [o, round(r, 3)]; print(n, o, round(r,2))
notes, t0, titles = [], 1.2, []
for name, title in (("Suite7","Allemande"),("Suite7-1","Gigue"),("Suite7-2","Courante"),("Suite7-3","Sarabande")):
    m = mido.MidiFile(os.path.join(MID, name+".mid")); t = 0; on = {}; seg = []
    for msg in m:
        t += msg.time
        if msg.type == "note_on" and msg.velocity: on.setdefault((msg.channel,msg.note),[]).append(t)
        elif msg.type in ("note_off","note_on") and on.get((msg.channel,msg.note)): s = on[(msg.channel,msg.note)].pop(0); seg.append([s, msg.note, t-s])
    seg.sort(); chords = {}
    for s in seg: chords.setdefault(round(s[0],3), []).append(s)
    for s, ch in chords.items():          # a player spreads chords a little; a machine does not
        ch.sort(key=lambda c: c[1]); late = random.uniform(-.008,.012)
        for i, c in enumerate(ch): c[0] = s+late+i*random.uniform(.012,.026)*(len(ch) > 1)
    titles.append([title, round(t0,2)]); notes += [[round(t0+s,3), n, round(max(d,.09),3)] for s, n, d in sorted(seg)]; t0 += t+3.2
json.dump(dict(samples=samples, notes=notes, length=round(t0,2), movements=titles), open(os.path.join(OUT,"suite.json"),"w"), separators=(",",":")); print(len(notes), "notes", t0, "s", titles)
