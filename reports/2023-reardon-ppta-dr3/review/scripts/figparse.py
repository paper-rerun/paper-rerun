import re,sys
s=open(sys.argv[1],'rb').read().decode('latin1')
# print short paths (2 points) and text placement
lines=s.split('\n')
for i,l in enumerate(lines):
    if l.endswith(' m') and i+1<len(lines) and lines[i+1].endswith(' l') and not lines[i+2].endswith(' l'):
        print(i,l,'|',lines[i+1],'|',lines[i+2])
    if ' Do' in l or 'Tj' in l or 'TJ' in l or l.startswith('1 0 0 1') or ' Td' in l: print(i,l[:110])
