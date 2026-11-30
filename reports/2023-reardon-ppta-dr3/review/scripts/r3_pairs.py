# n_eff deconvolution, independent ratio, full recomputation of all scrambled-sky ratios
import numpy as np,json,ast
B='E:/Ciencia/noturno/2023-reardon-ppta-dr3/'; P=B+'data/repo/analysis_codes/pairwise/'
src=open(P+'correlations_utils_ipta.py').read(); t=src[src.index('psrnames = [')+11:]; names=ast.literal_eval(t[:t.index(']')+1])
pos=json.load(open(P+'positions.json')); X=np.array([pos[n] for n in names]); ij=[(i,j) for i in range(30) for j in range(i)]
I=np.array(ij); Y=np.linspace(-.99,.99,256)
neff=lambda s:(s**-2.).sum()**2/(s**-4.).sum()
def load(pre,bw):
    out=[]
    for k in range(1,436):
        with np.load(f'{P}corr_chains/{k}_{pre}_gaussian_{bw}.npz',allow_pickle=False) as d: out.append((d['arr_1'].squeeze(),d['arr_0'].squeeze()))
    return out
def hw(x,z):
    c=np.concatenate(([0],np.cumsum((z[1:]+z[:-1])/2*np.diff(x))));c/=c[-1]; a,b=np.interp([.16,.84],c,x);return (b-a)/2
def sd(x,z):
    w=z/z.sum();m=(w*x).sum();return np.sqrt((w*(x-m)**2).sum())
def orf(cz): x=(1-cz)/2; return .5-x/4+1.5*x*np.log(x)
xf=np.linspace(-1,1,4001); z0=np.load(P+'../pairwise/corr_chains/1_corr_hd_fixA_gaussian_0.274.npz')
print('files per npz',z0.files,[z0[f].shape for f in z0.files])
def coef(x,z,K):
    z=z/np.trapezoid(z,x); return np.array([np.trapezoid(z*np.cos(k*np.pi*(x+1)/2),x) for k in range(K+1)])
for pre in ('corr_hd_fixA','corr_hd_reweight_more1713'):
    D=load(pre,0.274); H=np.array([hw(x,z) for x,z in D]);Sd=np.array([sd(x,z) for x,z in D])
    bad=sum((~np.isfinite(z)).sum()+(z<0).sum() for x,z in D)
    print('\n',pre,'smoothed n_eff68 %.1f sd %.1f'%(neff(H),neff(Sd)),'range 68 %.3f-%.3f'%(H.min(),H.max()),'range sd %.3f-%.3f'%(Sd.min(),Sd.max()),'bad',bad)
    for K in (4,5,6,7,8,10):
        h2=.274**2; hh=[];ss=[];neg=0
        for x,z in D:
            c=coef(x,z,K)*np.exp((np.arange(K+1)*np.pi/2)**2*h2/2)
            r=.5*c[0]+sum(c[k]*np.cos(k*np.pi*(xf+1)/2) for k in range(1,K+1))
            neg+=(r<-.02).any(); r=np.maximum(r,0); hh.append(hw(xf,r));ss.append(sd(xf,r))
        hh=np.array(hh);ss=np.array(ss)
        print('  deconvolved K=%d: n_eff68 %.1f  sd %.1f | min sd %.3f min hw %.3f max hw %.3f  pairs with ringing %d'%(K,neff(hh),neff(ss),ss.min(),hh.min(),hh.max(),neg))
    # crude quadrature
    q=np.sqrt(np.maximum(H**2-h2,1e-6)); print('  quadrature subtraction n_eff68 %.1f'%neff(q))
    # forward check of mechanism: smooth a deconvolved K=6 set -> recovers ~smoothed?
    if pre=='corr_hd_fixA':
        S=load(pre,'silverman'); r=[]
        for (x,z),(x2,z2) in zip(D,S):
            a=coef(x,z,2);b=coef(x2,z2,2); v=b[2]/a[2]; 
            if abs(a[2])>.05 and v>0: r.append(.274**2-2*np.log(v)/np.pi**2)
        print('  implied Silverman bandwidth: median',np.sqrt(np.median(r)),'10-90%',np.sqrt(np.percentile(r,[10,90])))
print('\nscrambled skies')
with np.load(B+'review/fetch/scrambles_02_ppta.npz',allow_pickle=False) as s: print({k:s[k].shape for k in s.files}); th,ph=s['thetas'],s['phis']
i,j=I[:,0],I[:,1]; kk=np.arange(435)
def interpm(F,v):
    u=(v-Y[0])/(Y[1]-Y[0]); m=np.clip(u.astype(int),0,254); f=u-m; return F[kk,m]*(1-f)+F[kk,m+1]*f
for lab,pre,suf in (('varied','corr_hd_reweight_more1713','_reweight'),('fixed','corr_hd_fixA','')):
  for bw in ('0.274','silverman'):
    F=np.array([np.interp(Y,x,z) for x,z in load(pre,bw)])
    base=np.log(interpm(F,np.zeros(435))).sum()
    obs=np.log(interpm(F,orf((X[i]*X[j]).sum(1)))).sum()-base
    st=np.load(f'{P}likelihood_ratios_{bw}_scrambles_02_ppta_gaussian{suf}.npy',allow_pickle=False)
    n=len(th); ts=np.empty(n)
    for m in range(n):
        v=np.stack((np.cos(ph[m])*np.sin(th[m]),np.sin(ph[m])*np.sin(th[m]),np.cos(th[m])),1)
        ts[m]=np.log(interpm(F,orf((v[i]*v[j]).sum(1)))).sum()-base
    d=np.abs(ts[1:1+len(st)]-st) if n>=len(st)+1 else np.array([np.nan])
    print(lab,bw,'log10 ratio %.4f'%(obs/np.log(10)),'stored above',int((st>obs).sum()),len(st),'recomputed above (skies 1..)',int((ts[1:]>obs).sum()),'all',int((ts>obs).sum()),n,'max|diff stored| %.2e'%d.max())
