import sys, os
import av

src, outdir, step = sys.argv[1], sys.argv[2], float(sys.argv[3])
os.makedirs(outdir, exist_ok=True)
c = av.open(src)
s = c.streams.video[0]
print("duration_s", float(c.duration) / 1e6 if c.duration else None, "size", s.width, s.height, "fps", float(s.average_rate))
nxt, n = 0.0, 0
for f in c.decode(s):
    t = float(f.pts * s.time_base)
    if t >= nxt:
        img = f.to_image()
        img.thumbnail((720, 1280))
        img.save(os.path.join(outdir, f"f_{n:02d}_{t:05.1f}s.png"))
        n += 1
        nxt += step
print("frames", n)
