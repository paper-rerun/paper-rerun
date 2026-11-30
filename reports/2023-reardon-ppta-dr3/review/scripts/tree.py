import json,sys
t=json.load(open(sys.argv[1]))
for e in t['tree']:
    p=e['path']
    if e['type']!='blob' or 'corr_chains' in p or '/stats/' in p or '3sig' in p or '_maxlike' in p: continue
    print(e['size'],p)
print('--corr_chains not npz:')
for e in t['tree']:
    if 'corr_chains/' in e['path'] and not e['path'].endswith('.npz'): print(e['size'],e['path'])
