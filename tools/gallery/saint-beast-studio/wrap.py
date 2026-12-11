"""Bake axial patches around curved anatomy so end-on and grazing views keep pigment."""
def image_pixels(im):
    w,h=im.size;arr=np.empty(w*h*4,np.float32);im.pixels.foreach_get(arr)
    return arr.reshape(h,w,4)
def gather_patch(rows_uv,rows_n,meta):
    # Parameter U runs along the bone and V goes around its circumference.
    uv=np.asarray(rows_uv,dtype=np.float32);norm=np.asarray(rows_n,dtype=np.float32)
    n=uv.shape[1];rows=uv.shape[0]
    uv=np.concatenate([uv,uv[:,:1]],axis=1);norm=np.concatenate([norm,norm[:,:1]],axis=1)
    u0=np.linspace(0,rows-1,patchw);v0=np.linspace(0,n,patchh)
    u,vv=np.meshgrid(u0,v0)
    ii=np.minimum(u.astype(int),rows-2);jj=np.minimum(vv.astype(int),n-1)
    fu=(u-ii)[:,:,None];fv=(vv-jj)[:,:,None]
    def interp(a):return (1-fu)*((1-fv)*a[ii,jj]+fv*a[ii,jj+1])+fu*((1-fv)*a[ii+1,jj]+fv*a[ii+1,jj+1])
    st=interp(uv);ny=interp(norm[:,:,None]);ph,pw=paint_pixels.shape[:2];sh,sw=rear_pixels.shape[:2]
    px=st[:,:,0]*(pw-1);py=st[:,:,1]*(ph-1)
    source=paint_pixels[np.clip(py.round().astype(int),0,ph-1),np.clip(px.round().astype(int),0,pw-1),:3]
    tx=((u/(rows-1)*2.14+np.sin(vv/n*2*pi)*.085+meta*.173)%1*(sw-1)).astype(int)
    ty=((vv/n*2.1+np.sin(u/(rows-1)*pi)*.092+meta*.317)%1*(sh-1)).astype(int)
    reverse=rear_pixels[ty,tx,:3]
    # Preserve front markings on camera-facing surfaces; blend directional rear
    # pigment into the grazing strip instead of smearing a single background pixel.
    w=np.clip((1-np.abs(ny))**.93*.91+np.maximum(0,ny)*.43,0,.95)
    return np.asarray(source*(1-w)+reverse*w,np.float32)
def register_patch(rows_uv,rows_n,face_start,steps,n,mat):
    ix=len(patches);patches.append(gather_patch(rows_uv,rows_n,ix))
    for j in range(steps-1):
        for k in range(n):
            f=face_start+j*n+k
            face_mats[f]='wrap.'+mat
            wrap_uv[f]=(ix,[(j/(steps-1),k/n),(j/(steps-1),(k+1)/n),((j+1)/(steps-1),(k+1)/n),((j+1)/(steps-1),k/n)])
def assemble_patches():
    global wrapped,patchcols,patchrows
    patchcols=math.ceil(math.sqrt(len(patches)*patchh/patchw));patchrows=math.ceil(len(patches)/patchcols)
    w=patchcols*(patchw+4);h=patchrows*(patchh+4)
    img=np.full((h,w,4),.22,np.float32);img[:,:,3]=1
    for i,a in enumerate(patches):
        x=(i%patchcols)*(patchw+4);y=(i//patchcols)*(patchh+4)
        img[y:y+patchh+4,x:x+patchw+4,:3]=np.pad(a,((2,2),(2,2),(0,0)),mode='edge')
    wrapped=bpy.data.images.new('Unwrapped anatomical pigment',w,h,alpha=False)
    wrapped.pixels.foreach_set(img.ravel());wrapped.file_format='JPEG';wrapped.pack()
def patch_uv(ix,uv):
    x=(ix%patchcols)*(patchw+4)+2.5+uv[0]*(patchw-1)
    y=(ix//patchcols)*(patchh+4)+2.5+uv[1]*(patchh-1)
    return x/(patchcols*(patchw+4)),y/(patchrows*(patchh+4))
patchw=224
patchh=112
