from pathlib import Path
from struct import pack, unpack_from
from io import BytesIO
from zipfile import ZipFile
from PIL import Image, ImageDraw
import os
DST=Path(os.environ['NAGATO_DST'])
WORK=Path(__file__).parent
def read_build(raw):
    file=BytesIO(raw)
    def get(fmt):
        from struct import calcsize, unpack
        return unpack('<'+fmt,file.read(calcsize('<'+fmt)))
    def string():
        return file.read(get('I')[0]).decode()
    assert file.read(4)==b'BILD'
    version, count, frames=get('3I')
    name=string()
    atlases=[string() for _ in range(get('I')[0])]
    symbols={}
    for _ in range(count):
        key,n=get('2I')
        symbols[key]=[get('IIffffII') for _ in range(n)]
    verts=[get('6f') for _ in range(get('I')[0])]
    names={get('I')[0]:string() for _ in range(get('I')[0])}
    assert not file.read()
    return {names[key]:(key,frames) for key,frames in symbols.items()},verts,atlases
def read_tex(data):
    w,h,_,n=unpack_from('<HHHI',data,8)
    flags=unpack_from('<I',data,4)[0]
    offset=8+10*((flags>>13)&31)
    header=b'DDS '+pack('<7I',124,0x81007,h,w,n,0,0)+bytes(44)
    header+=pack('<II4s5I',32,4,b'DXT5',0,0,0,0,0)+pack('<5I',4096,0,0,0,0)
    return Image.open(BytesIO(header+data[offset:offset+n])).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def inspect(name):
    with ZipFile(DST/'data/anim'/f'{name}.zip') as z:
        symbols,verts,atlases=read_build(z.read('build.bin'))
        sheet=read_tex(z.read(atlases[0]))
    sheet.save(WORK/f'{name}_atlas.png')
    panels=[]
    for sym,(_,frames) in symbols.items():
        print(sym,len(frames),[frame[0] for frame in frames])
        for num,_,x,y,w,h,start,count in frames:
            vs=verts[start:start+count]
            if not vs: continue
            us=[v[3] for v in vs]
            ts=[v[4] for v in vs]
            sw,sh=sheet.size
            bbox=tuple(round(v) for v in (min(us)*sw,(1-max(ts))*sh,max(us)*sw,(1-min(ts))*sh))
            thumb=sheet.crop(bbox)
            thumb.thumbnail((101,92))
            cell=Image.new('RGB',(117,115),'#c9b8a8')
            cell.paste(thumb,((117-thumb.width)//2,6),thumb)
            ImageDraw.Draw(cell).text((3,99),f'{sym}:{num}',fill='black')
            panels.append(cell)
    out=Image.new('RGB',(117*10,115*((len(panels)+9)//10)), 'white')
    for i,panel in enumerate(panels):out.paste(panel,(117*(i%10),115*(i//10)))
    out.save(WORK/f'{name}_parts.png')
if __name__=='__main__':
    inspect('willow')
    inspect('ghost_willow_build')
