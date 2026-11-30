import hashlib,json,sys
t={e['path']:e['sha'] for e in json.load(open('tree.json'))['tree']}
for f,p in [('README.md','README.md'),('README_codes','analysis_codes/README'),('scrambles_02_ppta.npz','analysis_codes/pairwise/scrambles_02_ppta.npz')]:
    b=open(f,'rb').read(); print(f,hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()==t[p])
m=json.load(open('../../data/manifest.json'))['files']; bad=0
for e in m:
    b=open('../../data/repo/'+e['path'],'rb').read()
    if hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()!=t[e['path']]: bad+=1
print(len(m),sum(e['bytes'] for e in m)/1e6,'bad',bad)
