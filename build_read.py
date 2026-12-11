"""Build Yuki's chest-level reading pose on the standard three-direction rig."""
from struct import pack, unpack_from
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from build_guitar import CAPE_FRONT, FIRST_SLEEVE as GUITAR_SLEEVE, STRUM_FRAMES
from build_jog import FOOT, LEG, ARM_SKIN, CARRY, ELEMENT, FACINGS, HAND, HAND_DETAIL, LOWER_ARM, TORSO, UPPER_ARM, idle_templates
from inspect_assets import WORK

NAME = "nagato_read_book"
BOOK_CHEST = 0x43334B02  # nagato_book_chest
BOOK_HAND = 22
FIRST_SLEEVE = GUITAR_SLEEVE + 2*2*len(FACINGS)*STRUM_FRAMES
BOOK_FRAMES = (0,0,1,2,2,2,2,3,2,2,2,2,2,1,0,0)
HEAD_DIP = (0,0,1,4,6,7,8,8,7,6,6,5,4,2,0,0)
HEADS = (0xAD192971,0x4244F40D)  # headbase and headbase_hat


def read_pose(elements, facing, index):
    side,back = facing==5,facing==2
    frame=BOOK_FRAMES[index]
    width=(23,29,35,35)[frame]
    x=19 if side else 0
    y=-83+(3 if frame else 0)
    normal=[el for el in elements if el[2]!=CARRY]
    pose=[]
    for el in normal:
        key,num,layer,a,b,c,d,tx,ty,z=el
        if key in (UPPER_ARM,ARM_SKIN,LOWER_ARM,HAND,HAND_DETAIL):
            continue
        if key in HEADS:
            el=(key,num,layer,a,b,c,d,tx,ty+HEAD_DIP[index],z)
        pose.append(el)

    sleeves=[]
    shoulders=[np.array(el[7:9]) for el in normal if el[0]==UPPER_ARM]
    for arm,shoulder in enumerate(shoulders):
        sign=1 if shoulder[0]>0 else -1
        hand=np.array((x+sign*width*(.63 if side else 1),y+8+sign*(3 if side else 0)))
        elbow=.58*shoulder+.42*hand+np.array((sign*8,17))
        number=FIRST_SLEEVE+2*(FACINGS.index(facing)*len(BOOK_FRAMES)+index)+arm
        sleeve_depth=3.65 if back else (1 if side and sign>0 else -2.94)
        hand_depth=3.8 if back else -3.27
        pose.append((LOWER_ARM,number,TORSO,1,0,0,1,*elbow,sleeve_depth))
        pose.append((HAND,BOOK_HAND,TORSO,-sign,0,0,1,*hand,hand_depth))
        sleeves.append((number,(shoulder-elbow,np.zeros(2),hand-elbow)))
    pose.append((BOOK_CHEST,frame,TORSO,.63 if side else 1,.10 if side else 0,0,1,x,y,3.5 if back else -3.06))
    if side:
        torso=next(el for el in pose if el[0]==TORSO)
        pose.append((CAPE_FRONT,*torso[1:-1],-3.12))
    return pose,sleeves


def write_read():
    idle,hashes=idle_templates()
    symbols=((BOOK_CHEST,b"nagato_book_chest"),(CAPE_FRONT,b"guitar_cape_front"))
    hashes=pack("<I",unpack_from("<I",hashes)[0]+len(symbols))+hashes[4:]
    hashes+=b"".join(pack("<2I",key,len(symbol))+symbol for key,symbol in symbols)
    chunks=[]
    count=0
    for name in (NAME, "nagato_sit_read"):
        for facing in FACINGS:
            bank,box,elements=idle[facing]
            chunks.append(pack("<I",len(name))+name.encode()+pack("<BIfI",facing,bank,6,len(BOOK_FRAMES)))
            for index in range(len(BOOK_FRAMES)):
                pose,_=read_pose(elements,facing,index)
                if name == "nagato_sit_read":
                    seated=[]
                    for key,num,layer,a,b,c,d,tx,ty,z in pose:
                        if key == LEG:
                            sign = 1 if tx > 0 else -1
                            a = 1 if a > 0 else -1
                            b = 0
                            c = .85 if facing == 5 else sign * .65
                            d = .32
                            tx = 7 if facing == 5 else sign * 12
                            ty = 5
                        elif key == FOOT:
                            tx = 34 if facing == 5 else (32 if tx > 0 else -32)
                            ty = 21
                        else:
                            ty += 35
                        seated.append((key,num,layer,a,b,c,d,tx,ty,z))
                    pose=seated
                ordered=sorted(pose,key=lambda element:element[-1])
                chunks.append(pack("<4fII",*box,0,len(ordered))+b"".join(ELEMENT.pack(*el) for el in ordered))
                count+=len(pose)
    header=b"ANIM"+pack("<5I",4,count,2*len(BOOK_FRAMES)*len(FACINGS),0,2*len(FACINGS))
    with ZipFile(WORK/"nagato_yuki/anim/nagato_read_book.zip","w",ZIP_DEFLATED) as archive:
        archive.writestr("anim.bin",header+b"".join(chunks)+hashes)


if __name__=="__main__":
    write_read()
