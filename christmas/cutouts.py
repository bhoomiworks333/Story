# Usage: python3 cutouts.py <dir with 1..6.webp>  -> transparent PNGs in assets/
import sys, cv2, numpy as np
from scipy import ndimage as nd
S=sys.argv[1]
R=lambda n: cv2.imread(f'{S}/{n}.webp')
def save(name,img,a,box):
    x0,y0,x1,y1=box; a=np.clip(a,0,1)
    cv2.imwrite(f'assets/{name}.png',np.dstack([img,(a*255).astype('uint8')])[y0:y1,x0:x1])
def biggest(m):
    l,n=nd.label(m); return l==1+np.argmax(nd.sum(m,l,range(1,n+1)))
# hat, from the decorated profile
im=R(2); r=im[...,2].astype(float)
poly=np.zeros(r.shape,'uint8')
cv2.fillPoly(poly,[np.array([[10,295],[10,215],[35,130],[95,112],[165,125],[196,155],[204,172],[200,190],[150,206],[100,226],[76,250],[74,276],[58,286],[30,284]])],1)
m=nd.binary_fill_holes(biggest((r>62)&(poly>0)))
save('hat',im,cv2.GaussianBlur(m.astype('float32'),(0,0),.9),(10,105,220,300))
# tree
im=R(6); h,w=im.shape[:2]
g=np.full((h,w),cv2.GC_BGD,'uint8')
cv2.fillPoly(g,[np.array([[511,90],[610,160],[590,270],[700,480],[800,740],[905,1220],[850,1330],[620,1360],[605,1480],[425,1480],[410,1360],[170,1330],[110,1240],[230,740],[330,480],[430,270],[415,160]])],cv2.GC_PR_FGD)
bg=cv2.GaussianBlur(im,(0,0),3).astype(int)
sat=im.max(2).astype(int)-im.min(2)
fg=(sat>38)&(g==cv2.GC_PR_FGD); g[fg]=cv2.GC_FGD
cv2.fillPoly(g,[np.array([[418,1330],[612,1330],[597,1462],[438,1462]])],cv2.GC_FGD)
cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
m=biggest(nd.binary_closing((g==1)|(g==3),iterations=2))
save('tree',im,cv2.GaussianBlur(m.astype('float32'),(0,0),1),(100,90,910,1485))
# gift: straight-edged box polygon + gold bow by colour
im=R(5); b,gr,r=[im[...,i].astype(int) for i in range(3)]
box=np.zeros(r.shape,'uint8')
cv2.fillPoly(box,[np.array([[197,402],[318,281],[1215,281],[1331,408],[1330,537],[1316,540],[1312,921],[848,926],[688,926],[223,924],[216,536],[197,533]])],1)
reg=np.zeros_like(box); cv2.fillPoly(reg,[np.array([[255,360],[415,280],[415,100],[520,70],[770,200],[1040,80],[1125,140],[1125,280],[1250,380],[1108,445],[388,440]])],1)
bow=nd.binary_closing(((r-b)>45)&(reg>0),iterations=3)
m=biggest(nd.binary_opening((box>0)|bow,iterations=2)|(box>0))
save('gift',im,cv2.GaussianBlur(m.astype('float32'),(0,0),1),(180,60,1350,940))
# profile with status bubble removed (blue taken from the empty-profile frame)
a,e=R(3),R(1); cv2.imwrite('assets/profile.png',a)
c=a.copy(); H=e.shape[0]
bub=np.zeros(a.shape[:2],'uint8'); cv2.rectangle(bub,(60,114),(228,214),1,-1)
yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; d=np.hypot(xx-144.5,yy-254)
clean=np.zeros_like(a); clean[:]=a[110,300]
row=a[215:219].mean(0); xs=[x for x in range(56,234) if x<100 or x>192]   # blue either side of the head
xs=[x for x in xs if abs(x-144.5)<82]
blue=np.stack([np.interp(np.arange(a.shape[1]),xs,nd.uniform_filter1d(row[xs,k],9)) for k in range(3)],-1)[None].repeat(a.shape[0],0)
clean=np.where((d<94)[...,None],blue,np.where((d<108.5)[...,None]&(d>101)[...,None],np.array(a[254,39],float),clean))
clean=cv2.GaussianBlur(clean.astype('float32'),(0,0),.8)
c=np.where(bub[...,None]>0,clean,c).astype('uint8'); cv2.imwrite('assets/profile_nobubble.png',c)
# contact sheet
sh=[]
for n in('hat','tree','gift'):
    i=cv2.imread(f'assets/{n}.png',-1).astype(float); al=i[...,3:]/255
    o=(i[...,:3]*al+np.array([200,120,220])*(1-al)).astype('uint8'); sh.append(cv2.resize(o,(int(o.shape[1]*700/o.shape[0]),700)))
sh.append(cv2.resize(c[90:380,:300],(724,700))); cv2.imwrite(f'{S}/sheet.png',np.hstack(sh))
