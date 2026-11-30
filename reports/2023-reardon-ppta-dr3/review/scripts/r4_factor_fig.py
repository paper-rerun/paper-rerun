# Read the 'Total' factorised-likelihood histogram out of the published vector figure (arXiv source)
import numpy as np
s=open('E:/Ciencia/noturno/2023-reardon-ppta-dr3/review/out/pdf2/s001.txt','rb').read().decode('latin1').split('\n')
def path(i):
    p=[list(map(float,s[i].split()[:2]))];j=i+1
    while s[j].rstrip().endswith(' l'): p.append(list(map(float,s[j].split()[:2])));j+=1
    return np.array(p)
bx=lambda x:-20+(x-50.758478)/(451.944293-50.758478)*9
ly=lambda y:-9+(y-39.995981)/(338.540751-39.995981)*10
E=np.linspace(-20,-11,111);M=(E[1:]+E[:-1])/2
p=path(3986);lx=bx(p[:,0]);v=ly(p[:,1])
print('first/last pts',lx[:3],v[:3],lx[-3:],v[-3:])
# horizontal treads: consecutive points with the same y
z=np.zeros(110)
for a in range(len(p)-1):
    if abs(p[a,1]-p[a+1,1])<1e-6 and p[a+1,0]>p[a,0]:
        k=(M>lx[a])&(M<lx[a+1]); z[k]=10**v[a] if p[a,1]>-.99 else 0
w=E[1]-E[0]; print('integral',z.sum()*w,'n bins filled',(z>0).sum())
c=np.concatenate(([0],np.cumsum(z)))/z.sum()
q=[np.interp(t,c,E) for t in (.16,.5,.84)]
print('histogram interpolated p16/50/84',np.round(q,4),'A',10**np.array(q)*1e15, 'peak bin',M[z.argmax()],'neighbouring bins',[(round(M[i],3),round(z[i],4)) for i in range(z.argmax()-3,z.argmax()+4)])
m=(z*M).sum()/z.sum();sd=np.sqrt((z*(M-m)**2).sum()/z.sum());print('mean',m,'sd',sd,'sd minus bin width^2/12',np.sqrt(max(sd**2-w*w/12,0)))
d=z[M<-16.5];print('avg density below -16.5',d.mean(),'bins',len(d),'zeros',(d==0).sum(),'log10 SD BF, prior 1/9: %.3f'%np.log10((1/9)/d.mean()))
k=(M>-18)&(M<-16.5);z18=z[M>-18];print('restricted prior -18: log10 BF %.3f'%np.log10((1/7)/(z[k].mean()/(z18.sum()*w))))
