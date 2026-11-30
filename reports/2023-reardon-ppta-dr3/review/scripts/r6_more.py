import numpy as np,glob,json
B='E:/Ciencia/noturno/2023-reardon-ppta-dr3/';C=B+'data/repo/analysis_codes/data/all/chains/'
# 1 product of the 30 per-pulsar histograms read from the published figure, against the published Total
s=open(B+'review/out/pdf2/s001.txt','rb').read().decode('latin1').split('\n')
def path(i):
    p=[list(map(float,s[i].split()[:2]))];j=i+1
    while s[j].rstrip().endswith(' l'): p.append(list(map(float,s[j].split()[:2])));j+=1
    return np.array(p)
bx=lambda x:-20+(x-50.758478)/(451.944293-50.758478)*9
ly=lambda y:-9+(y-39.995981)/(338.540751-39.995981)*10
E=np.linspace(-20,-11,111);M=(E[1:]+E[:-1])/2
def hist(i):
    p=path(i);lx=bx(p[:,0]);z=np.full(110,np.nan)
    for a in range(len(p)-1):
        if abs(p[a,1]-p[a+1,1])<1e-6 and p[a+1,0]>p[a,0]+.01:
            z[(M>lx[a])&(M<lx[a+1])]=10**ly(p[a,1]) if p[a,1]>-.99 else 0
    return z
starts=[];i=0
while i<len(s):
    if s[i].rstrip().endswith(' m'):
        p=path(i)
        if len(p)>80 and abs(p[0,0]-50.758478)<1e-3: starts.append(i)
        i+=len(p)
    else: i+=1
hs=[hist(i) for i in starts];print('curves',len(starts),'integrals',np.round([np.nansum(h)*(E[1]-E[0]) for h in hs],3))
tot=hs[-1];k=slice(62,68)
pr=np.sum([np.log(h[k]+1e-20) for h in hs[:-1]],axis=0);w=np.exp(pr-pr.max())
print('bins',np.round(M[k],3),'\nproduct of singles',np.round(w/w.sum(),4),'\npublished total  ',np.round(tot[k]/tot[k].sum(),4))
y=np.log(tot[64:67]);d2=y[0]-2*y[1]+y[2];print('3-point Gaussian through bin centres',M[64:67],': peak %.4f sigma %.4f'%(M[65]+(E[1]-E[0])*(y[0]-y[2])/(2*d2),(E[1]-E[0])/np.sqrt(-d2)))
print('mass below -14.69 in total (hist) %.3f; below lower edge of peak bin %.4f: %.3f'%(np.interp(-14.69,E,np.append(0,np.cumsum(tot))/tot.sum()),E[65],tot[:65].sum()/tot.sum()))
# 2 arrows in the slice figure
t=open(B+'review/out/pdf/s001.txt','rb').read().decode('latin1').split('\n');Y0=332.744703;U=57.951219475
for i,l in enumerate(t[:-1]):
    if l.rstrip().endswith(' m') and t[i+1].rstrip().endswith(' c') and i>2000:
        x,y=map(float,l.split()[:2]);y0=Y0 if y>320 else 51.623338
        u=(y-y0)/U;n=u*255/7;print('arrow x %.1f start log10A %.4f in grid steps %.3f'%(x,-18+u,n),'-> nearest above %d = %.3fe-15'%(np.ceil(n),10**(-18+np.ceil(n)*7/255)*1e15))
# 3 fine scan for a lower cut that gives 2.7 +0.8 -0.7
G=np.linspace(-18,-11,256);F=sorted(glob.glob(C+'slice_6yr/*.npy'));x=np.load(F[-1],allow_pickle=False)
m=np.concatenate((-36-x,x,-22-x));h=.01*m.std(ddof=1);e=np.linspace(-19,-10,9001);c,_=np.histogram(m,e);tt=(e[1:]+e[:-1])/2
d=np.array([np.sum(c*np.exp(-.5*((g-tt)/h)**2)) for g in G]);hits=[]
for cut in G[(G>-18)&(G<-14.8)]:
    dd=d*(G>=cut);cc=np.cumsum(dd)/dd.sum();g=10**G[[np.searchsorted(cc,q) for q in(.16,.5,.84)]]*1e15
    y=x[x>cut];q=10**np.percentile(y,[16,50,84])*1e15
    for n,r in (('grid',g),('direct',q)):
        if [round(v,1) for v in (r[1],r[2]-r[1],r[1]-r[0])]==[2.7,.8,.7]: hits.append((n,round(cut,3)))
print('cuts that give the printed triple:',hits)
# 4 chi: verdict counts under the pre-declared burn-in reading
S=json.load(open(B+'runs/out/score.json'));cl={c['id']:c for c in json.load(open(B+'claims.json',encoding='utf-8'))['primary']}
cnt={}
for r in S['rows']:
    st=cl[r['id']]['printed_step'];v=S['secondary'].get(r['id']+'_burn25');v=[v] if isinstance(v,float) else v
    def vd(o): 
        w=max(abs(a-b)/st for a,b in zip(o,r['printed']));return 'reproduced' if w<=.5+1e-9 else 'near miss' if w<=2+1e-9 else 'not reproduced'
    a=vd(r['ours']);b=vd(v) if v else a;assert a==r['verdict'];cnt[b]=cnt.get(b,0)+1
    if a!=b: print('burn25 changes',r['id'],a,'->',b,np.round(v,3),'printed',r['printed'])
print('burn25 counts',cnt)
for drop in (['n_eff'],['n_eff','crn_fixed_A','crn_fixed_log10A']):
    q={};[q.__setitem__(r['verdict'],q.get(r['verdict'],0)+1) for r in S['rows'] if r['id'] not in drop];print('listed apart',drop,q)
print('interval claims',sum(c['kind']=='median_ci68' for c in cl.values()),'numbers',sum(3 if c['kind']=='median_ci68' else 1 for c in cl.values()))
for f in('DE421_BE','DE438_BE'):
    z=np.load(C+f'chain_commonNoise_pl_nocorr_freegam_{f}.npy',allow_pickle=False)[:,272];print(f,'nmodel column range',z.min(),z.max(),'sd',z.std())
print('first 9 yr limit in log10 A from frozen recipe:',np.log10(1.1871615001565343e-15),'(Conclusions print -14.92); direct',np.log10(1.1327831672519324e-15))
