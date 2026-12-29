import json, os, subprocess

T = json.load(open("ov/timing.json"))
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
       "-r", "24", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
os.makedirs("seg", exist_ok=True)


def run(cmd, out):
    tmp = out.replace(".mp4", ".tmp.mp4")
    subprocess.run(cmd + [tmp], check=True)
    os.replace(tmp, out)


def part(p, title=False, fade_out=False):
    inputs = ["-i", f"src/part{p}.mp4", "-i", "ov/bug.png"]
    chain = ["[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,setsar=1[v0]",
             "[v0][1:v]overlay=0:0[v1]"]
    last, idx = "v1", 2
    items = []
    if title:
        items.append(("title", 0.0, 3.0))
    items += [(k, a, b) for k, (pp, a, b) in T.items() if pp == p]
    if p == 2:
        items.insert(0, ("timecard", 0.0, 2.6))
    for name, a, b in items:
        inputs += ["-i", f"ov/{name}.png"]
        chain.append(f"[{last}][{idx}:v]overlay=0:0:enable='between(t,{a},{b})'[v{idx}]")
        last = f"v{idx}"
        idx += 1
    afil = "[0:a]aresample=48000"
    if fade_out:
        afil += ",afade=t=out:st=26.6:d=0.44"
    chain.append(afil + "[a]")
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(chain),
         "-map", f"[{last}]", "-map", "[a]", *ENC], f"seg/p{p}.mp4")


def endcard(d=3.0):
    run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", "ov/endcard.png",
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-filter_complex",
         f"[0:v]format=yuv420p,loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.35[v]",
         "-map", "[v]", "-map", "1:a", "-t", str(d), *ENC], "seg/end.mp4")


part(1, title=True)
part(2, fade_out=True)
endcard()
# freeze on the last frame with TO BE CONTINUED
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-sseof", "-0.1", "-i", "src/part2.mp4", "-frames:v", "1",
                "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6", "seg/last.png"], check=True)
run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", "seg/last.png", "-i", "ov/bug.png", "-i", "ov/tbc.png",
     "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
     "[0:v]loop=-1:1,trim=duration=2.0,setpts=PTS-STARTPTS,format=rgba[b];[b][1:v]overlay=0:0[c];[c][2:v]overlay=0:0,format=yuv420p[v]",
     "-map", "[v]", "-map", "3:a", "-t", "2.0", *ENC], "seg/freeze.mp4")
open("seg/list.txt", "w").write("file 'p1.mp4'\nfile 'p2.mp4'\nfile 'freeze.mp4'\nfile 'end.mp4'\n")
out = "Airport_Adventures_Ep020_Who_Has_Sir_Speedy.mp4"
run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/list.txt",
     "-c", "copy", "-movflags", "+faststart"], out)
print("done")
