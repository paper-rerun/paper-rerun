import numpy as np
s=open('E:/Ciencia/noturno/2023-reardon-ppta-dr3/review/out/pdf2/s001.txt','rb').read().decode('latin1').split('\n')
def path(i):
    p=[list(map(float,s[i].split()[:2]))];j=i+1
    while s[j].rstrip().endswith(' l'): p.append(list(map(float,s[j].split()[:2])));j+=1
    return np.array(p)
bx=lambda x:-20+(x-50.758478)/(451.944293-50.758478)*9
ly=lambda y:-9+(y-39.995981)/(338.540751-39.995981)*10
E=np.linspace(-20,-11,111);M=(E[1:]+E[:-1])/2;W=E[1]-E[0]
def hist(i):
    p=path(i)
    # some curves are split into two consecutive paths
    X,Y=bx(p[:,0]),ly(p[:,1]);z=np.zeros(110)
    for b,m in enumerate(M):
        for a in range(len(X)-1):
            if X[a]<m<X[a+1] : 
                y=Y[a]+(Y[a+1]-Y[a])*(m-X[a])/(X[a+1]-X[a]); z[b]=10**y if y>-10.3 else 0; break
    return z
st=[];i=0
while i<len(s):
    if s[i].rstrip().endswith(' m'):
        p=path(i)
        if len(p)>80 and abs(p[0,0]-50.758478)<1e-3: st.append(i)
        i+=len(p)
    else: i+=1
H=np.array([hist(i) for i in st]);print(len(H),'curves, integrals',np.round(H.sum(1)*W,3))
T=H[-1];Z=H[:-1]
lw=np.log(Z+1e-20).sum(0);w=np.exp(lw-lw.max());w/=w.sum()*W
for b in range(62,68): print('bin %.3f [%.4f,%.4f] total %.4f product of 30 %.4f'%(M[b],E[b],E[b+1],T[b],w[b]))
c=np.append(0,np.cumsum(T))/T.sum();print('published Total: mass below -14.69 %.3f, below %.4f %.3f, below %.4f %.3f'%(np.interp(-14.69,E,c),E[65],c[65],E[66],c[66]))
for n,t in(('Total',T),('product',w)): print(n,'log10 Savage-Dickey, prior 1/9: %.3f'%np.log10((1/9)/t[M<-16.5].mean()))
