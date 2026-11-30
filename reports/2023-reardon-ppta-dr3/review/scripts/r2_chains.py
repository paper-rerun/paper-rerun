import numpy as np,glob,os,struct,datetime
B='E:/Ciencia/noturno/2023-reardon-ppta-dr3/'; C=B+'data/repo/analysis_codes/data/all/chains/'
def wq(x,q):  # sorted-rank quantile, independent of np.percentile
    s=np.sort(x); t=q*(len(s)-1); i=int(t); return s[i]+(t-i)*(s[min(i+1,len(s)-1)]-s[i])
def S(x): m=wq(x,.5); return tuple(round(float(v),4) for v in (m,wq(x,.84)-m,m-wq(x,.16)))
def tau(x):
    x=np.asarray(x,float)-np.mean(x); n=len(x); f=np.fft.rfft(x,2*n); a=np.fft.irfft(f*np.conj(f))[:n]; a/=a[0]
    t=1.
    for m in range(1,n):
        t+=2*a[m]
        if m>=6*t: break
    return t,a[1]
for f in sorted(glob.glob(C+'chain_*.npy')):
    x=np.load(f,allow_pickle=False); nm=open(f.replace('chain_','').replace('.npy','_pars.txt')).read().split()
    b=os.path.basename(f)[19:]
    dup=len(x)-len(np.unique(x,axis=0)); consec=int((np.diff(x[:,:min(len(nm),x.shape[1])-1],axis=0)==0).all(1).sum())
    print('\n',b,x.shape,'nonfinite',int((~np.isfinite(x)).sum()),'dup rows',dup,'consecutive-identical',consec,'names dup',len(nm)-len(set(nm)))
    if len(nm)>x.shape[1]: nm=[n for n in nm if not n.startswith('sat_orb')]
    g=[n for n in nm if n.startswith('gw')]
    k=x[:,nm.index('nmodel')]
    print('   tail cols (lnpost,lnlike,acc,pt) first row',np.round(x[0,-4:],3),'last',np.round(x[-1,-4:],3))
    for n in g:
        c=x[:,nm.index(n)]; print('   all',n,S(c),'tau %.1f acf1 %.2f'%tau(c))
        if '_v_' in b:
            print('     nm>.5',S(c[k>.5]),'nm<.5',S(c[k<=.5]),'tau(nm>.5 subset) %.1f'%tau(c[k>.5])[0])
    if '_v_' in b:
        h=k>.5; t,a=tau(h); p=h.mean(); n=len(h); se=np.sqrt(p*(1-p)*t/n); print('   HDfrac %.4f BF %.3f inv %.3f tau %.1f acf1 %.2f ESS %.0f'%(p,p/(1-p),(1-p)/p,t,a,n/t),'95%% (tau) %.2f-%.2f'%tuple((p+s*1.96*se)/(1-p-s*1.96*se) for s in(-1,1)),'switch',int((h[1:]!=h[:-1]).sum()))
        # halves / quarters
        print('   quarters BF',[round(float(q.mean()/(1-q.mean())),2) for q in np.array_split(h,4)])
    # batch vs tau for the main parameter
x=np.load(C+'chain_commonNoise_pl_nocorr_freegam_DE440.npy');nm=open(C+'commonNoise_pl_nocorr_freegam_DE440_pars.txt').read().split()
a=x[:,nm.index('gw_pl_nocorr_freegam_log10_A')];g=x[:,nm.index('gw_pl_nocorr_freegam_gamma')]
print('\nfree: A',S(10**a*1e15),'alpha',S((3-g)/2))
x=np.load(C+'chain_commonNoise_pl_nocorr_fixgam_DE440.npy');nm=open(C+'commonNoise_pl_nocorr_fixgam_DE440_pars.txt').read().split()
print('fixed A',S(10**x[:,nm.index('gw_pl_nocorr_fixgam_log10_A')]*1e15))
def blocks(v,nb,q): 
    b=np.array([np.quantile(p,q) for p in np.array_split(v,nb)]); d=b-b.mean(); return b.std(ddof=1)/np.sqrt(nb),(d[1:]*d[:-1]).sum()/(d**2).sum()
for lab,fn,par,hd in [('crn gamma','commonNoise_pl_nocorr_freegam_DE440','gw_pl_nocorr_freegam_gamma',0),('crn logA','commonNoise_pl_nocorr_freegam_DE440','gw_pl_nocorr_freegam_log10_A',0),('hd gamma','commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440','gw_pl_hd_freegam_gamma',1),('ephem logA','commonNoise_pl_nocorr_freegam_DE440_BE_BE2','gw_pl_nocorr_freegam_log10_A',0),('ephem gamma','commonNoise_pl_nocorr_freegam_DE440_BE_BE2','gw_pl_nocorr_freegam_gamma',0)]:
    x=np.load(C+'chain_'+fn+'.npy');nm=open(C+fn+'_pars.txt').read().split();v=x[:,nm.index(par)]
    if hd: v=v[x[:,nm.index('nmodel')]>.5]
    print(lab,'n',len(v),'tau %.1f'%tau(v)[0],{nb:tuple(round(float(z),4) for z in blocks(v,nb,.5)) for nb in (5,10,20,40)},'(SE of median, lag-1 corr of block medians)')
# pyc header vs current source
p=open(B+'scripts/__pycache__/04_recount.cpython-312.pyc','rb').read(16); fl,mt,sz=struct.unpack('<III',p[4:16])
st=os.stat(B+'scripts/04_recount.py'); print('pyc src mtime',datetime.datetime.fromtimestamp(mt),'size',sz,'| now',datetime.datetime.fromtimestamp(st.st_mtime),st.st_size)
m=sorted((os.stat(f).st_mtime,f) for f in glob.glob(B+'data/repo/**/*',recursive=True) if os.path.isfile(f)); print('first files',[(str(datetime.datetime.fromtimestamp(t)),os.path.basename(f)) for t,f in m[:4]])
mc=min((t,f) for t,f in m if f.endswith('.npy')); print('first npy',datetime.datetime.fromtimestamp(mc[0]))
