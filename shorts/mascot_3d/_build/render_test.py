import sys, json, shutil, glob, os
sys.path.insert(0, "/home/claude/daybrief/shorts")
import soundfile as sf, make_countdown as mc
SRC = "/tmp/countdown_nmvcyb8i"
def reuse(lines, voice, work, *a, **k):
    durs = []
    for i in range(len(lines)):
        shutil.copy(f"{SRC}/v{i:02d}.wav", f"{work}/v{i:02d}.wav"); info = sf.info(f"{work}/v{i:02d}.wav"); durs.append(info.frames / info.samplerate)
    return durs, info.samplerate
mc.tts_gemini_any = reuse
spec = json.load(open(sys.argv[1])); spec["images_dir"] = sys.argv[3]; spec["mascot_set"] = sys.argv[4]; spec.pop("keep_images_to", None)
json.dump(spec, open(sys.argv[1] + ".t.json", "w"))
mc.main(sys.argv[1] + ".t.json", sys.argv[2])
