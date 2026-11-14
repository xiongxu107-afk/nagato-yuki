from io import BytesIO
from struct import unpack,calcsize
from zipfile import ZipFile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from inspect_assets import DST, WORK, read_build

def animation_frames(file, selected_name):
    with ZipFile(DST/'data/anim'/file) as zip_in:
        stream=BytesIO(zip_in.read('anim.bin'))
    def get(fmt):
        return unpack('<'+fmt,stream.read(calcsize('<'+fmt)))
    def string():
        return stream.read(get('I')[0]).decode()
    assert stream.read(4)==b'ANIM'
    version,_,_,_,n=get('5I')
    poses={}
    for _ in range(n):
        name=string()
        direction,bank,rate,count=get('BIfI')
        for frame in range(count):
            x,y,w,h,events=get('4fI')
            stream.read(events*4)
            elements=[get('3I7f') for _ in range(get('I')[0])]
            if name==selected_name:
                poses.setdefault(direction,[]).append(elements)
    return poses

def sprites(build):
    path=WORK/'nagato_yuki/anim'/f'{build}.zip'
    with ZipFile(path) as zip_in:
        sy,verts,names=read_build(zip_in.read('build.bin'))
        data=zip_in.read(names[0])
    w,h=unpack('<HH',data[8:12])
    atlas=Image.frombytes('RGBa',(w,h),data[18:]).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    result={}
    for name,(hash_value,frames) in sy.items():
        result[hash_value]={}
        for num,_,x,y,w,h,start,count in frames:
            vs=verts[start:start+count]
            us=[v[3] for v in vs]
            ts=[v[4] for v in vs]
            bounds=(round(min(us)*atlas.width),round((1-max(ts))*atlas.height),
                    round(max(us)*atlas.width),round((1-min(ts))*atlas.height))
            art=atlas.crop(bounds)
            result[hash_value][num]=(name,art,x-w/2,y-h/2,w,h)
    return result

def render(frame,data,held=False,profile=False,canvas_size=(410,490),origin=(205,408)):
    canvas=Image.new('RGBA',canvas_size)
    hidden_arm=0x473084a if held else 0x2374a278
    for key,num,layer,a,b,c,d,tx,ty,z in sorted(frame,key=lambda v:v[-1],reverse=True):
        info=data.get(key,{}).get(num)
        if profile and info is not None and info[0]=='skirt' and info[1].getbbox():
            info=data.get(0x5815b07d,{}).get(num,info)
        if info is None or layer in (hidden_arm, 0x24e51f5c): continue
        name,art,x,y,w,h=info
        matrix=np.array([[a,c],[b,d]])
        if abs(np.linalg.det(matrix))<0.0001:continue
        scale=np.diag([art.width/w,art.height/h])
        inverse=scale@np.linalg.inv(matrix)
        offset=-inverse@np.array([tx+origin[0],ty+origin[1]])-scale@np.array([x,y])
        affine=(inverse[0,0],inverse[0,1],offset[0],inverse[1,0],inverse[1,1],offset[1])
        canvas.alpha_composite(art.transform(canvas.size,Image.Transform.AFFINE,affine,resample=Image.Resampling.BICUBIC))
    return canvas


def preview():
    poses=animation_frames('player_idles.zip','idle_loop')
    base=sprites('nagato_yuki')
    presets=[
        ('北高夏服',[]),
        ('冬季外套',['nagato_winter_coat']),
        ('邪恶魔法师',['nagato_witch_cloak','nagato_witch_hat']),
        ('细框眼镜',['nagato_glasses']),
    ]
    out=Image.new('RGB',(1200,956),'#e8d9c7')
    draw=ImageDraw.Draw(out)
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',25)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
    for column,(label,builds) in enumerate(presets):
        data=base.copy()
        for build in builds:
            overlay=sprites(build)
            if build!='nagato_witch_cloak':
                # These prefabs use swap_body only for their inventory item on the ground.
                overlay={key:frames for key,frames in overlay.items()
                         if next(iter(frames.values()))[0]!='swap_body'}
            data.update(overlay)
        x=300*column
        draw.text((x+150,27),label,anchor='mm',fill='#3b2b34',font=font)
        for row,(direction,title) in enumerate(((8,'正面'),(5,'侧面'),(2,'背面'))):
            y=53+300*row
            draw.rounded_rectangle((x+7,y,x+293,y+293),radius=12,fill='#f5eadb',outline='#cbb69e',width=2)
            image=render(poses[direction][0],data,profile=direction==5)
            image=image.resize((280,335),Image.Resampling.LANCZOS)
            out.paste(image,(x+10,y-33),image)
            draw.text((x+150,y+275),title,anchor='mm',fill='#604b51',font=small)
    out.save(WORK/'outfit_preview.png')


if __name__=='__main__':
    preview()
