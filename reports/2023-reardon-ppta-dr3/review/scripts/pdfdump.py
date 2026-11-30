import re,sys,zlib
d=open(sys.argv[1],'rb').read()
out=sys.argv[2]
print(d[:20], re.findall(rb'/(?:Creator|Producer|CreationDate) ?\([^)]*\)',d))
n=0
for m in re.finditer(rb'(\d+) 0 obj(.*?)stream\r?\n',d,re.S):
    s=m.end(); e=d.index(b'endstream',s); raw=d[s:e]; hdr=m.group(2)[-300:]
    try: x=zlib.decompressobj().decompress(raw)
    except zlib.error: x=raw
    n+=1
    h=hdr.replace(b'\n',b' ')
    print(m.group(1).decode(),len(x),h[:150])
    if b'FontFile' not in h and len(x)<3000000: open(f'{out}/s{int(m.group(1)):03d}.txt','wb').write(x)
