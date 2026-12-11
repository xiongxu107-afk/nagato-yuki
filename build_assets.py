from struct import pack, unpack_from
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree.ElementTree import Element, SubElement, tostring
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import numpy as np
from build_guitar import CAPE_FRONT, FACINGS, FRETTING_HAND, PICKING_HAND, STRUM_FRAMES, strum_pose
from build_jog import LEG, idle_templates, jog_pose, leg_frame, poses_for_run, run_leg, sleeve_joints
from build_read import BOOK_CHEST, BOOK_FRAMES, BOOK_HAND, read_pose
from inspect_assets import DST, WORK, read_build, read_tex
from outfits import (CAPE_RUN_LEVELS, SIDE_CAPE_FRAME, SIDE_CAPE_LEVELS, SIDE_CAPE_STEP,
                     bookmark, chest_book, clothes, disappearance_book, electric_guitar, equipment_icon, flower_tea,
                     ghost_wisp, guitar_cape_front, guitar_hand,
                     headgear, literature_bookcase, outfit_sleeve, reading_hand, running_sleeve, skirt,
                     star_staff, uniform_body, uniform_leg)
from preview_outfits import animation_frames, render, sprites
import parka_art

MOD = WORK / 'nagato_yuki'
ID = 'nagato_yuki'
ART = Image.open(WORK / 'concept.png').convert('RGBA')
LANCZOS = Image.Resampling.LANCZOS
FRONT_TOP = [
    (558,251),(579,229),(596,205),(615,178),(634,159),(654,148),(682,141),
    (691,137),(704,143),(723,140),(751,146),(773,157),(793,179),(807,203),
    (820,226),(842,252),(814,242),(824,274),(829,307),(813,286),(814,322),
    (803,306),(801,337),(792,322),(780,348),(771,350),(765,340),(750,363),
    (748,350),(731,361),(731,351),(715,356),(703,359),(691,355),(678,351),
    (674,359),(655,349),(654,360),(643,353),(632,333),(630,350),(620,341),
    (609,319),(607,338),(598,318),(593,290),(587,310),(588,283),(574,308),
    (580,277),(588,242),
]
SIDE = [
    (860,253),(878,227),(896,187),(921,163),(936,153),(950,151),(956,143),
    (970,144),(992,139),(1010,139),(1034,147),(1055,159),(1075,177),
    (1091,198),(1108,239),(1123,259),(1105,249),(1108,274),(1104,308),
    (1098,289),(1089,321),(1071,345),(1071,330),(1049,351),(1050,338),
    (1031,354),(1034,344),(1010,357),(1010,347),(989,359),(986,349),
    (974,354),(968,347),(936,351),(918,341),(909,328),(901,313),(903,303),
    (910,300),(907,290),(900,285),(903,302),(894,287),(889,265),(880,285),
    (879,267),(879,242),
]
BACK = [
    (1138,246),(1156,220),(1177,191),(1197,170),(1220,153),(1248,143),
    (1262,140),(1276,143),(1284,140),(1297,143),(1321,145),(1345,153),
    (1366,167),(1387,189),(1405,221),(1422,256),(1399,245),(1405,274),
    (1404,304),(1398,296),(1387,324),(1368,350),(1370,330),(1355,343),
    (1342,355),(1333,353),(1319,362),(1313,357),(1291,362),(1278,360),
    (1266,357),(1258,362),(1245,352),(1237,357),(1224,348),(1218,354),
    (1204,338),(1204,347),(1193,332),(1184,311),(1185,330),(1176,316),
    (1171,287),(1165,309),(1159,289),(1160,251),(1151,270),(1157,239),
]
def cut(points):
    bounds = (min(x for x,y in points), min(y for x,y in points),
              max(x for x,y in points)+1, max(y for x,y in points)+1)
    image = ART.crop(bounds)
    mask = Image.new('L', (image.width*3, image.height*3))
    ImageDraw.Draw(mask).polygon([((x-bounds[0])*3,(y-bounds[1])*3) for x,y in points], fill=255)
    mask=mask.resize(image.size,LANCZOS)
    # Remove the parchment fringe connected to the cut edge, while protecting
    # the interior hair highlights and the face from color-based removal.
    alpha=np.array(mask)
    r,g,b=np.asarray(image,dtype=np.int16)[:,:,:3].transpose(2,0,1)
    padded=ImageOps.expand(mask,border=20,fill=0)
    eroded=padded.filter(ImageFilter.MinFilter(41)).crop((20,20,image.width+20,image.height+20))
    edge=np.array(eroded)<225
    parchment=(r>120)&(r-g>25)&(g-b>10)&(r-b>48)
    passable=np.pad(((alpha<18)|(edge&parchment)).astype(np.uint8)*255,1,constant_values=255)
    flood=Image.fromarray(passable).copy()
    ImageDraw.floodfill(flood,(0,0),127)
    alpha[np.asarray(flood)[1:-1,1:-1]==127]=0
    # The darkest parchment patches can be sealed off from the exterior
    # by a thin ink stroke or a faint texture highlight.
    alpha[edge & (r-g>38) & (g-b>21) & (r-b>68)]=0
    # Restore interior holes cut by that darker color key, especially on
    # the shaded cheeks and the gold highlights in the hair.
    exterior=Image.fromarray(np.pad((alpha<70).astype(np.uint8)*255,1,constant_values=255)).copy()
    ImageDraw.floodfill(exterior,(0,0),127)
    enclosed=np.asarray(exterior)[1:-1,1:-1]!=127
    alpha[enclosed]=np.asarray(mask)[enclosed]
    image.putalpha(Image.fromarray(alpha))
    return image

head = cut(FRONT_TOP)
side = ImageOps.mirror(cut(SIDE))
back = cut(BACK)

def premultiplied(image):
    return image.convert('RGBa').tobytes()

def texture(image):
    image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    pixels = premultiplied(image)
    flags = (0xfff << 20) | (3 << 18) | (1 << 13) | (1 << 9) | (4 << 4)
    return b'KTEX' + pack('<IHHHI',flags,image.width,image.height,4*image.width,len(pixels)) + pixels

def fit(image, size, pad=0.04):
    canvas = Image.new('RGBA',size)
    image = image.copy()
    image.thumbnail(tuple(round(v*(1-2*pad)) for v in size),LANCZOS)
    canvas.alpha_composite(image,((size[0]-image.width)//2,(size[1]-image.height)//2))
    return canvas

def pow2(n):
    return 1 << (n-1).bit_length()

def interface(path, art, *names):
    path = MOD / path
    path.parent.mkdir(parents=True,exist_ok=True)
    sheet = Image.new('RGBA',(pow2(art.width),pow2(art.height)))
    sheet.paste(art,(0,0))
    path.with_suffix('.tex').write_bytes(texture(sheet))
    atlas=Element('Atlas')
    SubElement(atlas,'Texture',filename=path.name+'.tex')
    elems=SubElement(atlas,'Elements')
    for name in names or (path.name,):
        SubElement(elems,'Element',name=name+'.tex',u1=str(0.5/sheet.width),
                   u2=str((art.width-0.5)/sheet.width),v1=str(1-(art.height-0.5)/sheet.height),
                   v2=str(1-0.5/sheet.height))
    path.with_suffix('.xml').write_bytes(tostring(atlas))

def write_inventory_icons():
    items = {
        'nagato_winter_coat': equipment_icon('winter'),
        'nagato_green_parka': parka_art.icon(),
        'nagato_witch_cloak': equipment_icon('cloak'),
        'nagato_witch_hat': equipment_icon('hat'),
        'nagato_glasses': equipment_icon('glasses'),
        'nagato_star_staff': star_staff(turn=24)[0],
        'nagato_guitar': electric_guitar(turn=31)[0],
        'nagato_flower_tea': flower_tea()[0],
        'nagato_disappearance': disappearance_book(),
        'nagato_bookmark': bookmark(),
        'nagato_return_bookmark': bookmark(returning=True),
        'nagato_literature_bookcase': literature_bookcase()[0],
    }
    for name, art in items.items():
        bounds = art.getchannel('A').point(lambda alpha: 255 if alpha > 12 else 0).getbbox()
        interface(f'images/inventoryimages/{name}', fit(art.crop(bounds), (64, 64), pad=0.09))

def recolor(image, source, target, selection):
    rgba=np.asarray(image).copy()
    colors=rgba[:,:,:3].astype(np.float32)
    colors[selection] = np.clip(colors[selection]*np.array(target)/np.array(source),0,255)
    rgba[:,:,:3]=colors
    return Image.fromarray(rgba)

def spectral(img):
    gray=ImageOps.grayscale(img)
    out=ImageOps.colorize(gray,'#3d2e51','#f0eafa',mid='#a291b3').convert('RGBA')
    out.putalpha(img.getchannel('A'))
    return out

def ghost_head():
    gray = ImageOps.grayscale(head)
    hair = ImageOps.colorize(gray, '#2b1c3b', '#d9c8e5', mid='#80658f').convert('RGBA')
    face = ImageOps.colorize(gray, '#332443', '#eee8fa', mid='#b0a1c6').convert('RGBA')
    r, g, b = np.asarray(head, dtype=np.int16)[:, :, :3].transpose(2, 0, 1)
    # The warm skin and the pale eye whites are distinct from the purple locks.
    skin = (r > 213) & (g > 165) & (r - b > 42)
    eyes = (r > 220) & (g > 209) & (r - b <= 42)
    skin_mask = Image.fromarray((skin * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.65))
    face_mask = Image.fromarray((eyes * 255).astype(np.uint8))
    art = Image.composite(face, hair, skin_mask)
    art.paste('#f2ebfc', mask=face_mask)
    art.putalpha(head.getchannel('A'))
    return art

def update_ghost_hat():
    # The shipped ghost build contains the authored cloak. Only the head and
    # hat occupy the top 236 rows of each ghost_eyes frame.
    build_path = MOD / 'anim' / f'ghost_{ID}_build.zip'
    with ZipFile(build_path) as source:
        build = source.read('build.bin')
        symbols, vertices, atlases = read_build(build)
        assert len(atlases) == 1
        tex = source.read(atlases[0])
    width, height = unpack_from('<HH', tex, 8)
    atlas = Image.frombytes('RGBa', (width, height), tex[18:]).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    face = ghost_head()
    face = face.resize((267, round(267 * face.height / face.width)), LANCZOS)
    art, _ = headgear(face, 'hat', 0, spectral_hat=True)
    patch = art.crop((0, 0, art.width, 236)).convert('RGBa')
    for _, _, _, _, _, _, start, count in symbols['ghost_eyes'][1]:
        points = vertices[start:start + count]
        u = [v[3] for v in points]
        v = [v[4] for v in points]
        left = round(min(u) * width)
        top = round((1 - max(v)) * height)
        assert round((max(u) - min(u)) * width) == patch.width
        assert round((max(v) - min(v)) * height) >= patch.height
        atlas.paste(patch, (left, top))
    with ZipFile(build_path, 'w', ZIP_DEFLATED) as output:
        output.writestr('build.bin', build)
        output.writestr(atlases[0], texture(atlas))
    interface(f'images/avatars/avatar_ghost_{ID}', fit(art.crop(art.getbbox()), (64, 64)))

def art_for(sym,num,sprite,bounds,style):
    left,top,right,bottom=bounds
    if style == 'parka':
        if sym == 'torso' and num < 9:
            return parka_art.body(num)
        if sym in ('skirt', 'arm_upper_skin'):
            return Image.new('RGBA',(1,1)), (0,0,1,1)
        if sym == 'arm_lower' or (sym == 'arm_upper' and num < 5):
            return parka_art.sleeve(sym,num)
    if style in ('book_ground','book_swap','bookmark','return_bookmark'):
        is_bookmark = style in ('bookmark','return_bookmark')
        art=bookmark(returning=style=='return_bookmark') if is_bookmark else disappearance_book(sym.endswith('_open'))
        if style=='book_ground':
            art=art.rotate(-62,expand=True,resample=Image.Resampling.BICUBIC)
        elif is_bookmark:
            art=art.rotate(-55,expand=True,resample=Image.Resampling.BICUBIC)
        return fit(art.crop(art.getbbox()),sprite.size,.02),bounds
    if style=='tea':
        return flower_tea()
    if style in ('staff','guitar'):
        prop=star_staff if style=='staff' else electric_guitar
        if sym=='swap_walking_stick':
            return prop()
        if sym=='walking_stick_001':
            return prop(43,-44,19)
        return Image.new('RGBA',(1,1)),(0,0,1,1)
    if sym in ('hairpigtails','face','cheeks','ghost_hairpigtails'):
        return Image.new('RGBA',(1,1)),(0,0,1,1)
    if sym in ('headbase','headbase_hat') and num!=3:
        art = (head,side,back,head,head)[num]
        center = (-10,-20,-10,-10,-8)[num]
        width = (208,200,208,208,208)[num]
        height = round(width*art.height/art.width)
        y = 12-height
        if sym=='headbase_hat':
            # Keep the fringe and chin in place while allowing hat geometry to cover the crown.
            crop=round(art.height*.24)
            art=art.crop((0,crop,art.width,art.height))
            y += round(height*.24)
        if num==4:
            y+=8
        art=art.resize((width,round(width*art.height/art.width)),LANCZOS)
        bottom=12+(8 if num==4 else 0)
        bounds=(center-width/2,y,center+width/2,bottom)
        if style in ('hat','glasses','parka'):
            art,delta=parka_art.hood(art,num,bounds) if style=='parka' else headgear(art,style,num)
            bounds=tuple(v+d for v,d in zip(bounds,delta))
        return art,bounds
    if sym=='SWAP_ICON':
        return fit(head,sprite.size),bounds
    if sym=='ghost_eyes':
        # The ghost rig floats this symbol with the tail in its idle and movement loops.
        art = ghost_head()
        width = 267
        height = round(width * art.height / art.width)
        x, y = -width / 2 - 3, -119
        return art, (x, y, x + width, y + height)
    if sym=='ghost_tail':
        return ghost_wisp(num,bounds),bounds
    if sym.startswith('ghost_'):
        return spectral(sprite),bounds
    if sym=='torso' and num<9:
        return uniform_body(num,'cloak' if style=='cloak_motion' else style)
    if sym=='foot' and num<7:
        return Image.new('RGBA',(1,1)),(0,0,1,1)
    if sym=='leg' and num<9:
        return uniform_leg(num)
    if (style=='cloak' and sym in ('skirt','arm_upper','arm_upper_skin')) or (style=='winter' and sym=='arm_upper_skin'):
        return Image.new('RGBA',(1,1)),(0,0,1,1)
    if sym=='skirt' and num<4:
        return skirt(num,style=='winter')
    if style=='winter' and (sym=='arm_lower' or (sym=='arm_upper' and num<5)):
        return outfit_sleeve(sym,num)
    uniform=clothes(sprite,sym,num,style)
    if uniform is not None:
        sprite=uniform
    elif sym in ('hand','arm_upper_skin'):
        pix=np.asarray(sprite).astype(np.int16)
        sprite=recolor(sprite,(255,255,255),(243,207,171),(pix[:,:,0]>55)&(abs(pix[:,:,0]-pix[:,:,1])<30))
    if sym=='hand' and num in (0,2,3,5,6,7,8,9,10,11,13,16,17):
        # Keep the wrist at the existing animation anchor. Grip and prop
        # poses retain their original contact geometry.
        bounds=(left*.83,top*.76,right*.83,bottom*.76)
    elif sym=='arm_lower':
        if num in (2,6):
            bounds=(left*.96,top,right,bottom)
        else:
            bounds=(left,top,right,bottom*.96)
    return sprite,bounds

def string(value):
    encoded=value.encode()
    return pack('<I',len(encoded))+encoded

def symbol_hash(name):
    value = 0
    for byte in name.encode():
        value = (65599 * value + byte) & 0xffffffff
    return value

def make_build(source,target,style="summer",only=None):
    with ZipFile(DST/'data/anim'/f'{source}.zip') as zip_in:
        symbols,verts,atlases=read_build(zip_in.read('build.bin'))
        src=read_tex(zip_in.read(atlases[0]))
    width,height=src.size
    parts=[]
    table={}
    for sym,(key,frames) in symbols.items():
        if only is not None and sym not in only:
            continue
        table[sym]=(key,[])
        for num,duration,x,y,w,h,start,count in frames:
            if style=='book_ground' and num!=4:  # The stock book_sleep ground animation.
                continue
            vs=verts[start:start+count]
            if not vs:
                continue
            left,right=min(v[0] for v in vs),max(v[0] for v in vs)
            top,bottom=min(v[1] for v in vs),max(v[1] for v in vs)
            u1,u2=min(v[3] for v in vs),max(v[3] for v in vs)
            v1,v2=min(v[4] for v in vs),max(v[4] for v in vs)
            sprite=src.crop(tuple(round(v) for v in (u1*width,(1-v2)*height,u2*width,(1-v1)*height)))
            sprite,bounds=art_for(sym,num,sprite,(left,top,right,bottom),style)
            part={'frame':num,'duration':duration,'sprite':sprite,'bounds':bounds}
            parts.append(part)
            table[sym][1].append(part)
    if style=='parka':
        hand_key = symbol_hash('hand')
        hand_frames = []
        for number, info in sprites(ID)[hand_key].items():
            _,sprite,x,y,w,h = info
            bounds = (x,y,x+w,y+h)
            if number in (0,2,3,5):
                sprite,bounds = parka_art.relaxed_hand()
            part = {'frame':number,'duration':1,'sprite':sprite,'bounds':bounds}
            hand_frames.append(part)
        parts.extend(hand_frames)
        table['hand'] = (hand_key,hand_frames)
        frames = []
        for source_part in table['torso'][1]:
            part = source_part.copy()
            if part['frame'] < 9:
                sprite,bounds=parka_art.body(part['frame'],hood_up=True)
                part.update(sprite=sprite,bounds=bounds)
            frames.append(part)
        parts.extend(frames)
        table['torso_hood_up']=(symbol_hash('torso_hood_up'),frames)
        # Small lower-edge deflections; upper vertices stay fixed at the collar.
        for base in ('torso', 'torso_hood_up'):
            for phase, shift in enumerate((-3, 0, 3), 1):
                frames=[]
                for original in table[base][1]:
                    part=original.copy()
                    part['hem_shift']=shift
                    frames.append(part)
                parts.extend(frames)
                name=f'{base}_flutter_{phase}'
                table[name]=(symbol_hash(name),frames)

    if style=='cloak_motion':
        torso_frames = table.pop('torso')[1]
        parts.clear()
        for level in range(1, CAPE_RUN_LEVELS + 1):
            name = f'cape_sway_{level}'
            frames = []
            for source_part in torso_frames:
                part = source_part.copy()
                frame = part['frame']
                if frame in (0, 3, 6):
                    sprite, bounds = uniform_body(frame, 'cloak',
                                                  trail=level*8 if frame==3 else 0,
                                                  flare=level*4 if frame!=3 else 0)
                    part.update(sprite=sprite, bounds=bounds)
                frames.append(part)
            parts.extend(frames)
            table[name] = (symbol_hash(name), frames)
    if 'skirt' in table and style in ('summer','winter'):
        profile=[]
        for part in table['skirt'][1]:
            number=part['frame']
            if number<4:
                sprite,bounds=skirt(number,style=='winter',profile=True)
                part={**part,'sprite':sprite,'bounds':bounds}
            else:
                part=part.copy()
            parts.append(part)
            profile.append(part)
        table['skirt_profile']=(0x5815b07d,profile)
    if 'torso' in table and style in ('summer','winter','cloak'):
        for level in range(SIDE_CAPE_LEVELS):
            sprite,bounds=uniform_body(3,style,level*SIDE_CAPE_STEP)
            part={'frame':SIDE_CAPE_FRAME+level,'duration':1,'sprite':sprite,'bounds':bounds}
            parts.append(part)
            table['torso'][1].append(part)
    if target==ID or style in ('winter','cloak','parka'):
        idle=idle_templates()[0]
        for facing,_,timing in poses_for_run():
            elements=idle[facing][2]
            legs=[el for el in elements if el[0]==LEG]
            for index,phase,amount in timing:
                if not amount:
                    continue
                if target==ID:
                    for leg in legs:
                        sprite,bounds=run_leg(facing,leg,phase,amount)
                        part={'frame':leg_frame(index,leg[7]),'duration':1,'sprite':sprite,'bounds':bounds}
                        parts.append(part)
                        table['leg'][1].append(part)
                pose=jog_pose(elements,facing,index,phase,amount)
                for _,frame,joints in sleeve_joints(elements,pose,index):
                    sprite,bounds=parka_art.moving_sleeve(*joints) if style=='parka' else running_sleeve(*joints,style)
                    part={'frame':frame,'duration':1,'sprite':sprite,'bounds':bounds}
                    parts.append(part)
                    table['arm_lower'][1].append(part)
        for covered in (False,True):
            for facing in FACINGS:
                for phase in range(STRUM_FRAMES):
                    _,sleeves=strum_pose(idle[facing][2],facing,phase,covered)
                    for frame,joints in sleeves:
                        sprite,bounds=parka_art.moving_sleeve(*joints) if style=='parka' else running_sleeve(*joints,style)
                        part={'frame':frame,'duration':1,'sprite':sprite,'bounds':bounds}
                        parts.append(part)
                        table['arm_lower'][1].append(part)
        for facing in FACINGS:
            for index in range(len(BOOK_FRAMES)):
                _,sleeves=read_pose(idle[facing][2],facing,index)
                for frame,joints in sleeves:
                    sprite,bounds=parka_art.moving_sleeve(*joints) if style=='parka' else running_sleeve(*joints,style)
                    part={'frame':frame,'duration':1,'sprite':sprite,'bounds':bounds}
                    parts.append(part)
                    table['arm_lower'][1].append(part)
        for symbol in ('leg','arm_lower'):
            if symbol in table:
                table[symbol][1].sort(key=lambda part:part['frame'])
    if target==ID:
        for frame,fretting in ((FRETTING_HAND,True),(PICKING_HAND,False)):
            sprite,bounds=guitar_hand(fretting)
            part={'frame':frame,'duration':1,'sprite':sprite,'bounds':bounds}
            parts.append(part)
            table['hand'][1].append(part)
        sprite,bounds=reading_hand()
        part={'frame':BOOK_HAND,'duration':1,'sprite':sprite,'bounds':bounds}
        parts.append(part)
        table['hand'][1].append(part)
    if style=='book_swap':
        book_frames=[]
        for frame in sorted(set(BOOK_FRAMES)):
            sprite,bounds=chest_book(frame)
            part={'frame':frame,'duration':1,'sprite':sprite,'bounds':bounds}
            parts.append(part)
            book_frames.append(part)
        table['nagato_book_chest']=(BOOK_CHEST,book_frames)
    if style=='cloak':
        cape=[]
        for frame in range(6):
            sprite,bounds=guitar_cape_front(frame)
            part={'frame':frame,'duration':1,'sprite':sprite,'bounds':bounds}
            parts.append(part)
            cape.append(part)
        table['guitar_cape_front']=(CAPE_FRONT,cape)
    if style=='staff_profile':
        sprite,bounds=star_staff(-31,23,57,tucked_grip=True)
        part=table['swap_walking_stick'][1][0]
        part['sprite'],part['bounds']=sprite,bounds
    if style in ('winter','cloak','hat','glasses','parka'):
        with ZipFile(DST/'data/anim/armor_sweatervest.zip') as z:
            vest,_,_=read_build(z.read('build.bin'))
        key,frames=vest['swap_body']
        num,duration,x,y,w,h,_,_=next(frame for frame in frames if frame[0]==13)
        item=parka_art.icon() if style=='parka' else equipment_icon(style)
        part={'frame':num,'duration':duration,'sprite':item,
              'bounds':(x-w/2,y-h/2,x+w/2,y+h/2)}
        parts.append(part)
        table['swap_body']=(key,[part])
    write_anim_build(target, table, parts)


def write_anim_build(target, table, parts, animation=None):
    # Place larger pieces first. Padding protects adjacent sprites under filtering.
    sheet_width=1024
    x=y=2
    row_height=0
    for part in sorted(parts,key=lambda part:part['sprite'].height,reverse=True):
        sprite=part['sprite']
        if x+sprite.width+2>sheet_width:
            y+=row_height+4
            x=2
            row_height=0
        part['xy']=x,y
        row_height=max(row_height,sprite.height)
        x+=sprite.width+4
    sheet_height=pow2(y+row_height+2)
    sheet=Image.new('RGBA',(sheet_width,sheet_height))
    build=b'BILD'+pack('<3I',6,len(table),len(parts))+string(target)+pack('<I',1)+string('atlas-0.tex')
    vb=[]
    # Match the game's build format, including custom symbols added above.
    symbols=sorted(table.items(),key=lambda entry:entry[1][0])
    for sym,(key,frames) in symbols:
        build+=pack('<2I',key,len(frames))
        for part in frames:
            sprite=part['sprite']
            x,y=part['xy']
            sheet.paste(sprite,(x,y))
            l,t,r,b=part['bounds']
            u1,u2=x/sheet_width,(x+sprite.width)/sheet_width
            v1,v2=1-y/sheet_height,1-(y+sprite.height)/sheet_height
            build+=pack('<IIffffII',part['frame'],part['duration'],(l+r)/2,(t+b)/2,r-l,b-t,len(vb),6)
            a=(l,t,0,u1,v1,0)
            c=(r,t,0,u2,v1,0)
            shift=part.get('hem_shift',0)
            d=(l+shift,b,0,u1,v2,0)
            e=(r+shift,b,0,u2,v2,0)
            vb.extend((a,c,d,c,e,d))
    build+=pack('<I',len(vb))+b''.join(pack('<6f',*v) for v in vb)
    build+=pack('<I',len(symbols))+b''.join(pack('<I',key)+string(sym) for sym,(key,_) in symbols)
    read_build(build)
    (MOD/'anim').mkdir(exist_ok=True)
    with ZipFile(MOD/'anim'/f'{target}.zip','w',ZIP_DEFLATED) as zip_out:
        zip_out.writestr('build.bin',build)
        zip_out.writestr('atlas-0.tex',texture(sheet))
        if animation is not None:
            zip_out.writestr('anim.bin', animation)
    sheet.save(WORK/f'{target}_preview.png')

def write_bookcase():
    name = 'nagato_literature_bookcase'
    key = symbol_hash(name)
    sprite, bounds = literature_bookcase()
    l, t, r, b = bounds
    part = {'frame': 0, 'duration': 1, 'sprite': sprite, 'bounds': bounds}
    animation = b'ANIM' + pack('<5I', 4, 1, 1, 0, 1)
    animation += string('idle') + pack('<BIfI', 255, key, 30, 1)
    animation += pack('<4fII', (l+r)/2, (t+b)/2, r-l, b-t, 0, 1)
    animation += pack('<3I7f', key, 0, key, 1, 0, 0, 1, 0, 0, 0)
    animation += pack('<2I', 1, key) + string(name)
    write_anim_build(name, {name: (key, [part])}, [part], animation)


def write_model_outfits():
    table,parts={},[]
    for style,name in (
        ('winter','nagato_winter_coat'),('cloak','nagato_witch_cloak'),
        ('parka','nagato_green_parka'),
    ):
        frames=[]
        for number in range(9):
            sprite,bounds=parka_art.body(number) if style=='parka' else uniform_body(number,style)
            part={'frame':number,'duration':1,'sprite':sprite,'bounds':bounds}
            frames.append(part)
        table[name]=(symbol_hash(name),frames)
        parts.extend(frames)
    for style,name,source in (
        ('hat','nagato_witch_hat','hat_top'),('glasses','nagato_glasses','hat_goggles'),
    ):
        with ZipFile(DST/'data/anim'/f'{source}.zip') as archive:
            original,_,_=read_build(archive.read('build.bin'))
        frames=[]
        for number,duration,x,y,w,h,_,_ in original['swap_hat'][1]:
            if number>2:
                continue
            template=(head,side,back)[number].resize((208,200),LANCZOS)
            sprite,_=headgear(template,style,number,include_head=False)
            crop=sprite.getbbox()
            if crop is not None:
                sprite=sprite.crop(crop)
            else:
                sprite=Image.new('RGBA',(1,1))
            if style=='glasses':
                w=168 if number==0 else 112
                h=w*sprite.height/sprite.width
                x=-2 if number==0 else -12
                y=-43
                bounds=(x-w/2,y-h/2,x+w/2,y+h/2)
            else:
                height=w*sprite.height/sprite.width
                bounds=(x-w/2,y+h/2-height,x+w/2,y+h/2)
            part={'frame':number,'duration':duration,'sprite':sprite,
                  'bounds':bounds}
            frames.append(part)
        table[name]=(symbol_hash(name),frames)
        parts.extend(frames)
    write_anim_build('nagato_outfits_model',table,parts)


def main():
    make_build('willow',ID)
    update_ghost_hat()
    body=('torso','torso_pelvis','arm_upper','arm_lower')
    make_build('willow','nagato_winter_coat','winter',body+('skirt','arm_upper_skin'))
    make_build('willow','nagato_green_parka','parka',body+('skirt','arm_upper_skin','headbase','headbase_hat'))
    make_build('willow','nagato_witch_cloak','cloak',body+('skirt','arm_upper_skin'))
    make_build('willow','nagato_witch_cloak_motion','cloak_motion',('torso',))
    make_build('willow','nagato_witch_hat','hat',('headbase',))
    make_build('willow','nagato_glasses','glasses',('headbase',))
    make_build('walking_stick','nagato_star_staff','staff')
    make_build('walking_stick','nagato_star_staff_profile','staff_profile',('swap_walking_stick',))
    make_build('walking_stick','nagato_guitar','guitar')
    make_build('cook_pot_food10','nagato_flower_tea','tea',('bananajuice',))
    make_build('books','nagato_disappearance','book_ground',('books01',))
    make_build('swap_books','nagato_disappearance_swap','book_swap',
               ('book_sleep_closed','book_sleep_open','book_sleep_peruse'))
    make_build('papyrus','nagato_bookmark','bookmark')
    make_build('papyrus','nagato_return_bookmark','return_bookmark')
    write_bookcase()
    write_model_outfits()
    write_inventory_icons()
    front_pose=animation_frames('player_idles.zip','idle_loop')[8][0]
    portrait_art=render(front_pose,sprites(ID))
    portrait_art=portrait_art.crop(portrait_art.getbbox())
    portrait_art=portrait_art.resize(tuple(round(v*1.45) for v in portrait_art.size),LANCZOS)
    portrait_art.save(WORK/'portrait_preview.png')
    interface('modicon',fit(head,(128,128)))
    interface(f'images/map_icons/{ID}',fit(head,(128,128)))
    interface(f'images/avatars/avatar_{ID}',fit(head,(64,64)))
    interface(f'images/avatars/self_inspect_{ID}',fit(head,(64,64)))
    interface(f'images/saveslot_portraits/{ID}',fit(portrait_art,(119,103)))
    portrait=fit(portrait_art,(187,284),.015)
    interface(f'images/selectscreen_portraits/{ID}',portrait)
    silho=Image.new('RGBA',portrait.size,'#1d1a20')
    silho.putalpha(portrait.getchannel('A'))
    interface(f'images/selectscreen_portraits/{ID}_silho',silho)
    big=fit(portrait_art,(490,654),.06)
    interface(f'bigportraits/{ID}',big)
    interface(f'bigportraits/{ID}_none',big,f'{ID}_none',f'{ID}_none_oval')
    for prefix,color in [('names_','#302833'),('names_gold_','#efcc81')]:
        label=Image.new('RGBA',(768,230))
        draw=ImageDraw.Draw(label)
        font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',157)
        draw.text((384,109),'长门有希',anchor='mm',fill=color,font=font,
                  stroke_width=4,stroke_fill='#e2bfab' if prefix=='names_' else '#4c3030')
        interface(f'images/{prefix}{ID}',label,ID)

if __name__=='__main__':
    main()
