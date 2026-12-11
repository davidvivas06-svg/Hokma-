import sys, urllib.request, os
dest_dir = sys.argv[1]
urls = sys.argv[2:]
for url in urls:
    name = url.rsplit('/', 1)[-1]
    path = os.path.join(dest_dir, name)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Hokma research)"})
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            data = r.read()
            f.write(data)
        print("OK", url, len(data), "bytes ->", path)
    except Exception as e:
        print("FAIL", url, repr(e))
