# Independent: compare deposited slices with the published vector figure (arXiv source PDF)
import numpy as np, glob, sys, re
R='/e/Ciencia/noturno/2023-reardon-ppta-dr3'.replace('/e/','E:/')
s=open(R+'/review/out/pdf/s001.txt','rb').read().decode('latin1').split('\n')
G=np.linspace(-18,-11,256)
Y0={6:332.744703,9:51.623338}; U=57.951219475
X0,Xu=76.24144,(422.857911-76.24144)/16  # 2006..2022
polys=[];i=0
while i<len(s):
    if s[i].endswith(' m'):
        p=[tuple(map(float,s[i].split()[:2]))];j=i+1
        while s[j].endswith(' l'): p.append(tuple(map(float,s[j].split()[:2])));j+=1
        if len(p)>150: polys.append(np.array(p))
        i=j
    else: i+=1
print(len(polys),[len(p) for p in polys][:3])
segs=[]
for i,l in enumerate(s[:-2]):
    if l.endswith(' m') and s[i+1].endswith(' l') and not s[i+2].endswith(' l'):
        a=list(map(float,l.split()[:2]));b=list(map(float,s[i+1].split()[:2]))
        if a[0]==b[0] and i>2960: segs.append((a[0],a[1],b[1]))
FL={6:[1]*6+[0]*7,9:[1,1,1,0,0,1,0,0,0,0]}
k=0
def kde(x):
    # binned on a fine mesh, conv with gaussian (independent of 04's direct sum)
    m=np.concatenate((-36-x,x,-22-x)); h=.01*m.std(ddof=1)
    e=np.linspace(-19,-10,9001);c,_=np.histogram(m,e);mid=(e[1:]+e[:-1])/2
    return np.array([np.sum(c*np.exp(-.5*((g-mid)/h)**2)) for g in G]),h
Z={}
for w in (6,9):
    fs=sorted(glob.glob(f'{R}/data/repo/analysis_codes/data/all/chains/slice_{w}yr/*.npy'))
    for n,f in enumerate(fs):
        x=np.load(f,allow_pickle=False); z,h=kde(x)
        if FL[w][n]: z=z*10**G
        z/=z.sum(); cdf=np.cumsum(z); q=lambda p:G[np.searchsorted(cdf,p)]
        Z[w,n]=z
        p=polys[k];k+=1
        xc=(p[:,0].max()+p[:,0].min())/2; year=2006+(xc-X0)/Xu
        ly=-18+(p[:,1]-Y0[w])/U
        seg=[g for g in segs if abs(g[0]-xc)<.6 and abs((g[1]-Y0[w])/U-3)<4.2 and g[1]>Y0[w]-3]
        fig=[round(-18+(v-Y0[w])/U,4) for v in seg[0][1:]] if seg else None
        # violin profile from polygon
        order=np.argsort(ly[:len(ly)//2]); m=ly.shape[0]
        uy=np.unique(np.round(ly,5)); wid=np.array([np.ptp(p[np.abs(ly-u)<1e-4,0]) for u in uy])
        # expected profile: density convolved with Scott bandwidth for 1e5 draws
        def prof(zz,uy):
            mu=(zz*G).sum();sd=np.sqrt((zz*(G-mu)**2).sum());b=sd*1e5**-.2
            v=np.array([np.sum(zz*np.exp(-.5*((u-G)/b)**2)) for u in uy]);return v/v.max()
        Z[w,n,'fig']=(uy,wid/wid.max()); 
        print(w,n,f[-32:-21],len(x),'fig yr %.2f'%year,'fig range',uy[0],uy[-1],'fig p2.5/p97.5',fig,'dep',round(q(.025),4),round(q(.975),4),'rms prof %.4f'%np.sqrt(np.mean((prof(z,uy)-wid/wid.max())**2)))
print('cross match: rms of each fig violin vs each deposited file (6 yr, last 4)')
for a in range(9,13):
    uy,wf=Z[6,a,'fig']
    print('fig',a,[round(float(np.sqrt(np.mean((prof(Z[6,b],uy)-wf)**2))),4) for b in range(6,13)])
# fraction below -16.5 in the published last violin
for a in (10,11,12):
    uy,wf=Z[6,a,'fig']; pr=prof(Z[6,a],uy)
    print('share of violin area below -16.5, fig/dep',a,wf[uy<-16.5].sum()/wf.sum(),pr[uy<-16.5].sum()/pr.sum())
    c=np.cumsum(wf)/wf.sum()
    q=[10**np.interp(t,c,uy)*1e15 for t in (.16,.5,.84)]; c2=np.cumsum(pr)/pr.sum(); q2=[10**np.interp(t,c2,uy)*1e15 for t in (.16,.5,.84)]
    print('  quantiles of (extra-smoothed) violin: fig',np.round(q,3),'dep same smoothing',np.round(q2,3))
