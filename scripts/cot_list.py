import sys, zipfile
for p in sys.argv[1:]:
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            print(p.rsplit('/',1)[-1], i.filename, i.file_size)
