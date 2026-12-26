import cv2,numpy as np,sys
def comp(base,var,out,kind):
    A=cv2.imread(base);B=cv2.imread(var)
    if B.shape!=A.shape:B=cv2.resize(B,(A.shape[1],A.shape[0]))
    d=cv2.GaussianBlur(cv2.absdiff(A,B).max(2),(9,9),0)
    m=(d>40).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    H,W=m.shape;best=None
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<300 or w>W*.6 or h>H*.3:continue
        if best is None or a>st[best][4]:best=i
    frac=(d>40).mean()
    if best is None:print(out,'NO REGION',round(frac,3));return False
    x,y,w,h,a=st[best]
    if kind=='eyes':
        # take all blobs on the same row band (both eyes)
        ys=[i for i in range(1,n) if st[i][4]>200 and abs((st[i][1]+st[i][3]/2)-(y+h/2))<h and st[i][2]<W*.6]
        x0=min(st[i][0] for i in ys);x1=max(st[i][0]+st[i][2] for i in ys);y0=min(st[i][1] for i in ys);y1=max(st[i][1]+st[i][3] for i in ys)
    else:x0,y0,x1,y1=x,y,x+w,y+h
    px,py=int((x1-x0)*.25)+12,int((y1-y0)*.35)+12
    M=np.zeros((H,W),np.float32);cv2.ellipse(M,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2+px,(y1-y0)//2+py),0,0,360,1,-1)
    M=cv2.GaussianBlur(M,(0,0),8)[...,None]
    C=(B*M+A*(1-M)).astype(np.uint8);cv2.imwrite(out,C)
    print(out,kind,(x0,y0,x1,y1),'global diff',round(frac,3));return True
if __name__=='__main__':comp(*sys.argv[1:5])
