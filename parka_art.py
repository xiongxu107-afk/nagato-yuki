from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from outfits import Art, cloth_texture
from functools import lru_cache
from pathlib import Path

GREEN = '#727453'
DARK = '#35392b'
FUR = '#e7d9bc'


def curve(points, subdivisions=8):
    points=np.array(points,dtype=float)
    extended=np.concatenate((points[:1],points,points[-1:]))
    result=[]
    for i in range(1,len(extended)-2):
        a,b,c,d=extended[i-1:i+3]
        for t in np.linspace(0,1,subdivisions,endpoint=False):
            result.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return np.array([*result,points[-1]])


def fur(art, points, width=10):
    center=curve(points,12)
    segment=np.linalg.norm(np.diff(center,axis=0),axis=1)
    distance=np.concatenate(([0],np.cumsum(segment)))
    steps=np.linspace(0,distance[-1],max(8,round(distance[-1]*1.5)))
    center=np.column_stack([np.interp(steps,distance,center[:,axis]) for axis in (0,1)])
    tangent=np.gradient(center,axis=0)
    tangent/=np.maximum(np.linalg.norm(tangent,axis=1)[:,None],.001)
    normal=tangent[:,[1,0]]*[-1,1]
    # Unequal locks break both edges, while the dark root gives the fur depth.
    thickness=width*(.48+.055*np.sin(steps*.53)+.035*np.sin(steps*1.41))
    edge=.9*np.sin(steps*2.1)+.5*np.sin(steps*3.7)
    left=center+normal*(thickness+edge)[:,None]
    right=center-normal*(thickness+.7*np.sin(steps*2.7))[:,None]
    art.path([tuple(p) for p in np.concatenate((left,right[::-1]))], '#c3b398', '#494336',1.4)
    rng=np.random.default_rng(781)
    for i in range(1,len(center)-2,7):
        span=int(rng.integers(5,11))
        j=min(len(center)-1,i+span)
        tip=center[i]+normal[i]*(thickness[i]+rng.uniform(.3,1.8))
        root=center[i]-normal[i]*thickness[i]*.65-tangent[i]*1.6
        art.path([tuple(root),tuple(tip-tangent[i]*3),
                  tuple(tip+tangent[i]*.8-normal[i]*1.2),tuple(tip+tangent[i]*1.8),
                  tuple(center[j]+normal[j]*thickness[j]*.2)],
                 '#eee3cd',None)
        if i%3==0:
            art.path([tuple(root+normal[i]*1.1),tuple(tip-tangent[i]*.6)],
                     None,'#a59982',.65)


def textile(image):
    image=cloth_texture(image)
    rgba=np.array(image)
    fabric=(rgba[:,:,3]>200)&(rgba[:,:,1]>rgba[:,:,2]*1.15)&(rgba[:,:,1]<170)
    # Broad lighting describes the padded cloth before the sparse surface hatching.
    yy,xx=np.mgrid[:image.height,:image.width]
    light=.88+.17*np.sin(np.pi*(xx/image.width)*.9)-.025*yy/image.height
    colors=rgba[:,:,:3].astype(float)
    colors[fabric]*=light[fabric,None]
    rgba[:,:,:3]=colors.clip(0,255).astype('uint8')
    image=Image.fromarray(rgba)
    layer=Image.new('RGBA',image.size)
    draw=ImageDraw.Draw(layer)
    rng=np.random.default_rng(118)
    for _ in range(round(image.width*image.height/260)):
        x,y=rng.integers((0,0),image.size)
        length=int(rng.integers(4,11))
        draw.line((int(x),int(y),int(x)-length//2,int(y)+length),
                  fill=(41,39,26,42),width=1)
    layer.putalpha(Image.fromarray((np.asarray(layer.getchannel('A'))*fabric).astype('uint8')))
    return Image.alpha_composite(image,layer)

def fold(art, points, width=3):
    line=curve(points,10)
    tangent=np.gradient(line,axis=0)
    normal=tangent[:,[1,0]]*[-1,1]
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],.001)
    taper=np.sin(np.linspace(0,np.pi,len(line)))[:,None]
    shade=line+normal*taper*width
    shape=[tuple(p) for p in np.concatenate((line,shade[::-1]))]
    shadow=Art(art.bounds)
    shadow.path(getattr(art,'_cloth_project',lambda nodes:nodes)(shape),'#485239',None)
    art.image.alpha_composite(shadow.image.filter(ImageFilter.GaussianBlur(art.scale*.8)))
    art.path(shape,'#515a3d',None)
    highlight=line-normal*taper*1.1
    art.path([tuple(p) for p in highlight],None,'#999d72',.7)


def seam(art, points):
    line=curve(points,12)
    art.path([tuple(p) for p in line],None,'#424c33',1.1)
    for i in range(0,len(line)-2,4):
        art.path([tuple(p+(.9,0)) for p in line[i:i+2]],None,'#b1ac80',.65)


@lru_cache(maxsize=6)
def torso_panel(view, hood_up):
    source=Image.open(Path(__file__).parent/'art_sources/parka/torso_atlas.png').convert('RGBA')
    col=view
    row=int(hood_up)
    width,height=source.size
    panel=source.crop((col*width//3,row*height//2,(col+1)*width//3,(row+1)*height//2))
    bounds=panel.getchannel('A').point(lambda a:255 if a>24 else 0).getbbox()
    panel=panel.crop(bounds)
    return panel


def body(number, hood_up=False):
    view=1 if 3<=number<=5 else 2 if 6<=number<=8 else 0
    bounds=((-48,-102,48,26),(-43,-102,30,26),(-49,-102,49,26))[view]
    image=torso_panel(view,hood_up).copy()
    image=image.resize((round((bounds[2]-bounds[0])*2),256),Image.Resampling.LANCZOS)
    if hood_up and view != 2:
        return connected_panel(view)[0], CONNECTED_BOUNDS[view]
    if hood_up:
        # The raised hood covers the neck. Remove the standing collar above
        # its attachment seam so it cannot draw across the back of the hood.
        image=image.crop((0,60,image.width,image.height))
        bounds=(bounds[0],-72,bounds[2],bounds[3])
        if view==2:
            return connected_back()
    return image,bounds


@lru_cache(maxsize=1)
def connected_back():
    # The crown, nape and coat back share one continuous painted surface and
    # one torso transform. Head bob cannot open their attachment seam.
    image=Image.open(Path(__file__).parent/'art_sources/parka/back_connected.png').convert('RGBA')
    crop=image.getchannel('A').point(lambda a:255 if a>24 else 0).getbbox()
    image=image.crop(crop).resize((424,544),Image.Resampling.LANCZOS)
    # Raise only the crown; keep the nape, shoulders and coat hem fixed.
    split = 272  # y=-110 in the original 2px/world-unit panel.
    upper = image.crop((0, 0, image.width, split))
    upper = upper.resize((image.width, split + 96), Image.Resampling.LANCZOS)
    lower = image.crop((0, split, image.width, image.height))
    result = Image.new("RGBA", (image.width, image.height + 96))
    result.alpha_composite(upper)
    result.alpha_composite(lower, (0, split + 96))
    return result,(-110,-294,102,26)


def sleeve_image(shoulder, elbow, wrist, has_cuff=True):
    shoulder,elbow,wrist=map(lambda p:np.array(p,dtype=float),(shoulder,elbow,wrist))
    centers=curve([shoulder,shoulder*.40+elbow*.60,elbow,elbow*.35+wrist*.65,wrist],10)
    tangent=np.gradient(centers,axis=0)
    tangent/=np.maximum(np.linalg.norm(tangent,axis=1)[:,None],.001)
    normal=tangent[:,[1,0]]*[-1,1]
    widths=np.interp(np.linspace(0,1,len(centers)),[0,.35,.65,1],[14,16,13,10])
    left=centers+normal*widths[:,None]
    right=centers-normal*widths[:,None]
    extent=np.concatenate((left,right))
    low=np.floor(extent.min(axis=0)).astype(int)-6
    high=np.ceil(extent.max(axis=0)).astype(int)+6
    art=Art((*low,*high))
    art.path([tuple(p) for p in np.concatenate((left,right[::-1]))],GREEN,DARK,2.1)
    facing=centers-normal*(widths*.35)[:,None]
    lit=centers+normal*(widths*.60)[:,None]
    art.path([tuple(p) for p in np.concatenate((facing,lit[::-1]))],'#898d62',None)
    art.path([tuple(p) for p in (centers+normal*(widths*.65)[:,None])[3:-3:5]],
             None,'#4a5136',1.4)
    for t in (.28,.52,.71):
        i=round(t*(len(centers)-1))
        center=centers[i]
        n=normal[i]
        along=tangent[i]
        fold(art,[tuple(center-n*widths[i]*.75-along*4),
                  tuple(center+along*1.5),tuple(center+n*widths[i]*.65-along*3)],2)
    seam(art,[tuple(p) for p in (centers-normal*(widths*.80)[:,None])[::7]])
    if has_cuff:
        band=wrist-tangent[-1]*4
        fur(art,[tuple(band-normal[-1]*11),tuple(band),tuple(band+normal[-1]*11)],10)
    return textile(art.result()),art.bounds


def sleeve(symbol, number):
    lower=symbol=='arm_lower'
    wrist=(((0,31),(-2,44),(-37,13),(0,30),(-2,44),(0,31),(-37,13))[number]
           if lower else ((-1,38),(-2,36),(0,34),(-1,38),(0,20))[number])
    if lower: return sleeve_image((0,-6),np.array(wrist)*.40,wrist)
    image,bounds=sleeve_image((0,-6),np.array(wrist)*.40,wrist,has_cuff=False)
    # The upper arm has no cuff. Its end overlaps the separate forearm.
    return image,bounds


def moving_sleeve(shoulder, elbow, wrist):
    return sleeve_image(shoulder,elbow,wrist)

def relaxed_hand():
    art=Art((-8,-5,9,18))
    art.path([(-4,-3),(4,-3),(4,2,6,5,5,9),
              (5,14,3,16,1,14),(-1,17,-3,15,-3,12),
              (-6,14,-7,10,-6,7),(-5,5,-5,0,-4,-3)],
             '#ebc3a2','#49392f',1.2)
    art.path([(-3,6),(-1,8,1,8,2,6)],None,'#b78c71',.8)
    return art.result(),art.bounds


@lru_cache(maxsize=3)
def hood_panel(view):
    source=Image.open(Path(__file__).parent/'art_sources/parka/hood_atlas.png').convert('RGBA')
    width,height=source.size
    panel=source.crop((view*width//3,0,(view+1)*width//3,height))
    bounds=panel.getchannel('A').point(lambda a:255 if a>24 else 0).getbbox()
    return panel.crop(bounds)


CONNECTED_BOUNDS = ((-118,-306,102,26),(-118,-306,102,26))

@lru_cache(maxsize=6)
def fitted_panel(view, filename, register_to=None):
    source=Image.open(Path(__file__).parent/'art_sources/parka'/filename).convert('RGBA')
    cell=(view*source.width//2,0,(view+1)*source.width//2,source.height)
    panel=source.crop(cell)
    registration=panel
    if register_to is not None:
        with Image.open(Path(__file__).parent/'art_sources/parka'/register_to) as reference:
            if reference.size != source.size:
                raise ValueError("Registered hood atlases must share a canvas size")
            registration=reference.crop(cell)
    panel=panel.crop(registration.getchannel('A').point(lambda a:255 if a>24 else 0).getbbox())
    width,height=440,664
    split=492
    source_split=panel.height*.55
    mesh=[]
    for y in range(0,height,4):
        end=min(y+4,height)
        def edges(row):
            if row<=split:
                sy=row/split*source_split
            else:
                sy=source_split+(row-split)/(height-split)*(panel.height-source_split)
            t=np.clip((row-350)/150,0,1)
            factor=1-.40*t*t*(3-2*t)
            center=panel.width*.5
            half=panel.width*.5/factor
            return center-half,sy,center+half
        l0,y0,r0=edges(y);l1,y1,r1=edges(end)
        mesh.append(((0,y,width,end),(l0,y0,l1,y1,r1,y1,r0,y0)))
    shell=panel.transform((width,height),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
    return shell


@lru_cache(maxsize=2)
def connected_panel(view):
    baseline='connected_front_side_covered.png'
    shell=fitted_panel(view,baseline).copy()
    trim=fitted_panel(view,'connected_front_side_trimmed.png',baseline)
    width,height=shell.size
    # Blend only the edited part of the upper fur. In side view the common
    # registration keeps the shorter tip from being stretched back out.
    if view==0:
        across=np.interp(np.arange(width), (56,86,355,385), (0,1,1,0))
        down=np.interp(np.arange(height), (98,150,306,355), (0,1,1,0))
    else:
        across=np.interp(np.arange(width), (185,224), (0,1))
        down=np.interp(np.arange(height), (53,79,311,367), (0,1,1,0))
    mask=Image.fromarray(np.rint(255*down[:,None]*across).astype('uint8'))
    shell=Image.composite(trim,shell,mask)
    # This revision only changes the upper hood. Retain the exact prior torso
    # pixels, including summer uniform, button placket and pockets.
    previous=fitted_panel(view,'connected_front_side_snug.png')
    shell.paste(previous.crop((0,500,width,height)),(0,500))
    # Keep the unpainted opening as a mask for the original head.
    alpha=np.asarray(shell.getchannel('A')).copy()
    if view==0:
        lining=shell.copy()
        ImageDraw.floodfill(lining,(width//2,350),(37,43,29,255),thresh=4)
        shell=lining
    # Keep the unchanged original portrait inside the same torso transform as
    # its connected hood, so running cannot change the crown clearance.
    portrait, head_bounds = original_head(view)
    x,y,r,b = head_bounds
    left,top,right,bottom = CONNECTED_BOUNDS[view]
    dx,dy=((1.3,-75.15),(11.4,-77.05))[view]
    portrait=portrait.resize((round((r-x)*2),round((b-y)*2)),Image.Resampling.LANCZOS)
    px,py=round((x+dx-left)*2),round((y+dy-top)*2)
    yy,xx=np.mgrid[:portrait.height,:portrait.width]
    sx,sy=xx+px,yy+py
    valid=(sx>=0)&(sx<width)&(sy>=0)&(sy<500)
    sample=alpha[np.clip(sy,0,height-1),np.clip(sx,0,width-1)]
    envelope=np.zeros_like(alpha,dtype=bool)
    for row,line in enumerate(alpha):
        occupied=np.flatnonzero(line>32)
        if occupied.size:
            end=width if view==1 else occupied[-1]+1
            envelope[row,occupied[0]:end]=True
    inside=envelope[np.clip(sy,0,height-1),np.clip(sx,0,width-1)]
    allowed=(sample<128)&valid&inside
    # Side profile may extend beyond the open front edge of the garment.
    if view==1: allowed |= (sx>=width)&(sy>=0)&(sy<500)
    portrait.putalpha(Image.fromarray((np.asarray(portrait.getchannel('A'))*allowed).astype('uint8')))
    shell.alpha_composite(portrait,(px,py))
    return shell,alpha


@lru_cache(maxsize=2)
def original_head(view):
    from zipfile import ZipFile
    from struct import unpack
    from inspect_assets import read_build
    with ZipFile(Path(__file__).parent/'nagato_yuki/anim/nagato_yuki.zip') as archive:
        symbols,verts,names=read_build(archive.read('build.bin'))
        data=archive.read(names[0])
    width,height=unpack('<HH',data[8:12])
    atlas=Image.frombytes('RGBa',(width,height),data[18:]).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    frame=next(frame for frame in symbols['headbase'][1] if frame[0]==view)
    _,_,x,y,w,h,start,count=frame
    vs=verts[start:start+count]
    us=[v[3] for v in vs];ts=[v[4] for v in vs]
    box=(round(min(us)*width),round((1-max(ts))*height),round(max(us)*width),round((1-min(ts))*height))
    return atlas.crop(box),(x-w/2,y-h/2,x+w/2,y+h/2)


def hood(head, direction, bounds=None):
    # The portrait and connected hood are already composed into torso_hood_up.
    return Image.new('RGBA',(1,1)),(0,0,1,1)


def icon():
    return torso_panel(0,False).copy()
