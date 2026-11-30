import numpy as np,glob
B='E:/Ciencia/noturno/2023-reardon-ppta-dr3/';C=B+'data/repo/analysis_codes/data/all/chains/'
# BE hypermodel: which side has constrained jup elements
f='commonNoise_pl_nocorr_freegam_v_pl_nocorr_freegam_DE440_BE';x=np.load(C+'chain_'+f+'.npy',allow_pickle=False);nm=open(C+f+'_pars.txt').read().split();k=x[:,nm.index('nmodel')]>.5
print('n model1',k.sum(),'model0',(~k).sum())
for n in [n for n in nm if 'orb_elem' in n or 'mass' in n or 'drift' in n]: print(n,'sd nm>.5 %.3f'%x[k,nm.index(n)].std(),'nm<.5 %.3f'%x[~k,nm.index(n)].std(),'lohi',np.round(np.percentile(x[k,nm.index(n)],[0,100]),3))
f='commonNoise_pl_nocorr_freegam_DE440_BE_BE2';x=np.load(C+'chain_'+f+'.npy',allow_pickle=False);nm=open(C+f+'_pars.txt').read().split()
print('BE_BE2 plain jup sd',[round(x[:,nm.index(n)].std(),3) for n in nm if 'jup_orb' in n])
# slices: proper mid-bin interpolation, random-draw sensitivity, scans
G=np.linspace(-18,-11,256);st=G[1]-G[0]
def z(x):
    m=np.concatenate((-36-x,x,-22-x));h=.01*m.std(ddof=1);e=np.linspace(-19,-10,9001);c,_=np.histogram(m,e);t=(e[1:]+e[:-1])/2
    d=np.array([np.sum(c*np.exp(-.5*((g-t)/h)**2)) for g in G]);return d/d.sum()
F={w:sorted(glob.glob(f'{C}slice_{w}yr/*.npy')) for w in (6,9)}
pr=lambda q:'%.3f +%.3f -%.3f'%(q[1],q[2]-q[1],q[1]-q[0])
print('\nwindow | grid | half-bin-corrected CDF | range/dup/nonfinite | CDF around p16')
for n,fn in enumerate(F[6]):
    x=np.load(fn,allow_pickle=False);d=z(x);c=np.cumsum(d)
    g=10**G[[np.searchsorted(c,t) for t in(.16,.5,.84)]]*1e15
    edges=np.append(G-st/2,G[-1]+st/2);cc=np.append(0,c);q=10**np.interp([.16,.5,.84],cc,edges)*1e15
    hit=all(round(v,1)==t for v,t in zip((g[1],g[2]-g[1],g[1]-g[0]),(2.7,.8,.7)))
    if n>=6 : print(n,fn[-32:-21],pr(g),'|',pr(q),'|',round(x.min(),3),round(x.max(),3),'uniq',len(np.unique(x)),'of',len(x),'nonfin',(~np.isfinite(x)).sum(),'MATCH' if hit else '')
x=np.load(F[6][12],allow_pickle=False);d=z(x);rng=np.random.default_rng(7)
out={}
for s in range(400):
    dr=np.searchsorted(np.cumsum(d),rng.random(100000)*.9999999999);dr=G[np.minimum(dr,255)]
    t=tuple(np.round([10**np.median(dr)*1e15,(10**np.percentile(dr,84)-10**np.median(dr))*1e15,(10**np.median(dr)-10**np.percentile(dr,15))*1e15,(10**np.median(dr)-10**np.percentile(dr,16))*1e15],2));out[t]=out.get(t,0)+1
print('400 draws of authors procedure, last window (med,+84,-15,-16):',out)
print('scan lower cut, frozen grid recipe / direct, looking for 2.7 +0.8 -0.7')
for cut in np.arange(-17.5,-14.75,.25):
    dd=d*(G>cut);c=np.cumsum(dd)/dd.sum();g=10**G[[np.searchsorted(c,t) for t in(.16,.5,.84)]]*1e15
    y=x[x>cut];q=10**np.percentile(y,[16,50,84])*1e15;print(' cut %.2f'%cut,pr(g),'| direct',pr(q))
# HDI on the grid, mode
o=np.argsort(d)[::-1];k=np.searchsorted(np.cumsum(d[o]),.68)+1;h=np.sort(G[o[:k]]);print('grid HDI',10**h[0]*1e15,10**h[-1]*1e15,'contiguous',len(h)==round((h[-1]-h[0])/st)+1,'mode',10**G[d.argmax()]*1e15)
# intermediate windows: CDF at the lower grid point with reweighting (does draw noise flip 1.265->1.187?)
for w,n in((6,3),(9,2),(9,0)):
    y=z(np.load(F[w][n],allow_pickle=False))*10**G;y/=y.sum();c=np.cumsum(y);i=np.searchsorted(c,.95);print('UL',w,n,'grid %.3f log %.4f'%(10**G[i]*1e15,G[i]),'CDF at i-1,i: %.5f %.5f'%(c[i-1],c[i]),'half-bin-corrected %.3f'%(10**np.interp(.95,np.append(0,c),np.append(G-st/2,G[-1]+st/2))*1e15))
# synthetic control for the deconvolution of n_eff
rng=np.random.default_rng(3);X=np.linspace(-1,1,2001)
def hw(r):
    c=np.concatenate(([0],np.cumsum((r[1:]+r[:-1])/2*np.diff(X))));c/=c[-1];a,b=np.interp([.16,.84],c,X);return(b-a)/2
ne=lambda s:(s**-2.).sum()**2/(s**-4.).sum()
for seed in range(3):
    T,Sm,De=[],[],[]
    for _ in range(435):
        r=np.exp(-.5*((X-rng.normal(0,.35))/rng.uniform(.3,1.1))**2);r/=np.trapezoid(r,X)
        a=[np.trapezoid(r*np.cos(k*np.pi*(X+1)/2),X) for k in range(40)];f=[np.exp(-(k*np.pi/2)**2*.274**2/2) for k in range(40)]
        sm=.5+sum(a[k]*f[k]*np.cos(k*np.pi*(X+1)/2) for k in range(1,40))
        dc=.5+sum(a[k]*np.cos(k*np.pi*(X+1)/2) for k in range(1,6))
        T.append(hw(r));Sm.append(hw(sm));De.append(hw(np.maximum(dc,0)))
    print('control: true n_eff %.1f smoothed %.1f deconvolved(K=5) %.1f'%tuple(ne(np.array(t)) for t in(T,Sm,De)))
