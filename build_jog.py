"""Build the character's short-stride ground run on the standard player rig."""
from io import BytesIO
from math import cos, degrees, pi, sin, sqrt
from struct import Struct, pack
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from inspect_assets import DST, WORK
from outfits import SIDE_CAPE_FRAME, SIDE_CAPE_LEVELS, SIDE_CAPE_STEP, draw_leg, leg_joints

ELEMENT=Struct('<3I7f')
TORSO=0x2c259373
LEG=0x3593a3ae
FOOT=0xc0cf00ce
UPPER_ARM=0xa2f0697f
ARM_SKIN=0x8d57b19d
LOWER_ARM=0x148cae3e
HAND=0x16f6c8ef
HAND_DETAIL=0x102989f3
CARRY=0x2374a278
SWAP_OBJECT=0x68120e8b
LANTERN_OVERLAY=0xc43d94b7
FACINGS=(8,5,2)
RUN_LEG_FRAME=11
RUN_SLEEVE_FRAME=7
STANCE=.405


def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)


CLIPS=(
    ('nagato_jog_pre', tuple((.71+i*.075,ease((i+1)/5)) for i in range(4))),
    ('nagato_jog_loop', tuple((i/16,1) for i in range(16))),
    ('nagato_jog_pst', tuple((.46*(1-(1-i/8)**1.65),ease(1-(i+1)/8)) for i in range(8))),
)
FRAME_COUNT=sum(len(timing) for _,timing in CLIPS)


def poses_for_run():
    for direction,facing in enumerate(FACINGS):
        index=direction*FRAME_COUNT
        for name,timing in CLIPS:
            yield facing,name,[(index+i,phase,amount) for i,(phase,amount) in enumerate(timing)]
            index+=len(timing)


def idle_templates():
    with ZipFile(DST/'data/anim/player_idles.zip') as archive:
        stream=BytesIO(archive.read('anim.bin'))

    def read(fmt):
        layout=Struct('<'+fmt)
        return layout.unpack(stream.read(layout.size))

    assert stream.read(4)==b'ANIM'
    version,_,_,_,entries=read('5I')
    assert version==4
    poses={}
    for _ in range(entries):
        name=stream.read(read('I')[0])
        facing,bank,rate,count=read('BIfI')
        for index in range(count):
            *box,events=read('4fI')
            stream.read(events*4)
            elements=[ELEMENT.unpack(stream.read(ELEMENT.size)) for _ in range(read('I')[0])]
            if index==0 and name==b'idle_loop':
                poses[facing]=(bank,box,elements)
    return poses,stream.read()


def rotate(angle):
    return np.array(((cos(angle),-sin(angle)),(sin(angle),cos(angle))))


def body_bob(phase):
    # Compress just after contact and rise over the brief flight phase.
    return -3.8+7*cos(4*pi*(phase-.10))


def foot_path(phase):
    """Return forward reach, clearance from the ground, and toe angle."""
    stride=24
    if phase < STANCE:
        t=phase/STANCE
        return stride*(1-2*t),0,-.22*(1-ease(t/.28))+.64*ease((t-.63)/.37)
    t=(phase-STANCE)/(1-STANCE)
    # Match the stance velocity at both ends, letting the foot trail
    # briefly before it curls up and comes through under the hips.
    drift=2*stride*(1-STANCE)/STANCE
    reach=-stride+2*stride*ease(t)-drift*sin(2*pi*t)/(2*pi)
    lift=sin(pi*t)**1.35*(23+8*sin(2*pi*t))
    toe_angle=.64+.20*ease(t/.22)-1.06*ease((t-.25)/.75)
    return reach,lift,toe_angle


def leg_frame(index,x):
    return RUN_LEG_FRAME+2*index+int(x>=0)


def run_leg(facing, element, phase, amount):
    _,number,_,_,_,_,scale,x,y,_=element
    hip,knee,ankle,angle,toe=leg_joints(number)
    side=facing==5
    step=(phase+(.5 if x>=0 else 0))%1
    reach,lift,foot_angle=foot_path(step)
    if not side:
        foot_angle*=.13
    sole=max(px*sin(foot_angle)+py*cos(foot_angle)
             for px,py in ((-6,6),(-4,7.8),(0,8.2),(toe-3,7.7),(toe-1,6.1)))+.65
    ground=5 if side else 4
    ground-=lift*(1 if side else .62)
    target=np.array((reach if side else 1.8*sin(2*pi*step),
                     (ground-y-body_bob(phase))/scale-sole))
    hip=np.array(hip)
    if side:
        axis=target-hip
        distance=np.linalg.norm(axis)
        axis/=distance
        # The knee bends forwards, even when the shoe is behind the hip.
        thigh,shin=25,28
        along=min(thigh,(thigh**2-shin**2+distance**2)/(2*distance))
        bend=sqrt(max(0,thigh**2-along**2))
        joint=hip+axis*along+np.array((axis[1],-axis[0]))*bend
    else:
        joint=hip+(target-hip)*.51
        joint[0]-=1.5*sin(pi*lift/30)
    knee=np.array(knee)+(joint-knee)*amount
    ankle=np.array(ankle)+(target-ankle)*amount
    angle+=(degrees(foot_angle)-angle)*amount
    image,bounds=draw_leg(hip,knee,ankle,angle,toe,(-53,-26,57,67))
    crop=image.getbbox()
    return image.crop(crop),tuple(v+bounds[i%2] for i,v in enumerate(crop))


def jog_pose(elements, facing, index, phase, amount):
    bob=body_bob(phase)*amount
    side=facing==5
    pelvis=np.array((0,-43))
    lean=rotate(amount*(.125+.02*sin(4*pi*(phase-.1)))) if side else np.eye(2)
    trail=round(amount*(31+8*cos(4*pi*(phase-.41)))/SIDE_CAPE_STEP)
    cape_frame=SIDE_CAPE_FRAME+min(SIDE_CAPE_LEVELS-1,trail)
    shoulders=[np.array((e[7],e[8])) for e in elements if e[0]==UPPER_ARM and e[2]!=CARRY]
    elbows=[np.array((e[7],e[8])) for e in elements if e[0]==LOWER_ARM and e[2]!=CARRY]
    carry_shoulder=next(np.array((e[7],e[8])) for e in elements if e[0]==UPPER_ARM and e[2]==CARRY)
    carry_side=1 if facing!=2 else -1
    carry_turn=rotate(carry_side*amount*(.16+.04*sin(2*pi*phase)))
    carry_motion=carry_turn @ np.diag((1-.17*amount,1-.06*amount))
    new=[]
    for key,frame,layer,a,b,c,d,x,y,z in elements:
        if side and key==TORSO:
            frame=cape_frame
        position=np.array((x,y))
        matrix=np.array(((a,c),(b,d)))
        if key==LEG and amount:
            frame=leg_frame(index,x)
        elif layer==CARRY or key==LANTERN_OVERLAY:
            # Shift the carried item and its grip as a pair. Keep the tool's
            # scale independent of the shorter arm posture.
            position=carry_shoulder+carry_motion@(position-carry_shoulder)
            matrix=(carry_turn if key in (SWAP_OBJECT,LANTERN_OVERLAY) else carry_motion)@matrix
        elif key in (UPPER_ARM,ARM_SKIN,LOWER_ARM,HAND,HAND_DETAIL):
            shoulder=min(shoulders,key=lambda p:abs(p[0]-x))
            sign=1 if shoulder[0]>=0 else -1
            swing=sign*cos(2*pi*(phase-.13))*amount
            # The idle profile places the near arm farther forward. Bring
            # both shoulders into a common running posture before swinging.
            tilt=rotate(-.38*swing+(.21*sign-.10)*amount if side else -.045*swing)
            shorten=np.diag((1-amount*(.04 if side else .18),1-.09*amount))
            motion=tilt@shorten
            if key in (LOWER_ARM,HAND,HAND_DETAIL):
                elbow=min(elbows,key=lambda p:abs(p[0]-shoulder[0]))
                bend=rotate(-.64*amount-.20*swing if side else -.15*amount-.06*swing)
                position=elbow+bend@(position-elbow)
                matrix=bend@matrix
            position=shoulder+motion@(position-shoulder)
            matrix=motion@matrix
        if key not in (LEG,FOOT):
            position=pelvis+lean@(position-pelvis)
            matrix=lean@matrix
        position[1]+=bob
        new.append((key,frame,layer,matrix[0,0],matrix[1,0],matrix[0,1],matrix[1,1],
                    position[0],position[1],z))
    return new


def sleeve_joints(elements, pose, index):
    """Use the same transformed joints as the original hand and carried item."""
    for arm, elbow in enumerate(i for i,e in enumerate(elements) if e[0]==LOWER_ARM):
        source=elements[elbow]
        carried=source[2]==CARRY
        shoulder, wrist = (
            min((i for i,e in enumerate(elements) if e[0]==symbol and (e[2]==CARRY)==carried),
                key=lambda i:abs(elements[i][7]-source[7]))
            for symbol in (UPPER_ARM,HAND)
        )
        anchor=np.array(pose[elbow][7:9])
        joints=tuple(np.array(pose[i][7:9])-anchor for i in (shoulder,elbow,wrist))
        yield elbow,RUN_SLEEVE_FRAME+3*index+arm,joints


def with_run_sleeves(elements, pose, index):
    frames={elbow:frame for elbow,frame,_ in sleeve_joints(elements,pose,index)}
    assembled=[]
    for i,element in enumerate(pose):
        key,_,layer,*_,x,y,z=element
        if key in (UPPER_ARM,ARM_SKIN):
            continue
        if i in frames:
            element=(key,frames[i],layer,1,0,0,1,x,y,z)
        assembled.append(element)
    return assembled


def write_jog():
    poses,hash_table=idle_templates()
    chunks=[]
    element_count=frame_count=0
    for facing,name,timing in poses_for_run():
        bank,box,elements=poses[facing]
        chunk=pack('<I',len(name))+name.encode()+pack('<BIfI',facing,bank,30,len(timing))
        for index,phase,amount in timing:
            pose=jog_pose(elements,facing,index,phase,amount)
            if amount:
                pose=with_run_sleeves(elements,pose,index)
            chunk+=pack('<4fII',*box,0,len(pose))+b''.join(ELEMENT.pack(*el) for el in pose)
            element_count+=len(pose)
            frame_count+=1
        chunks.append(chunk)
    header=b'ANIM'+pack('<5I',4,element_count,frame_count,0,len(chunks))
    path=WORK/'nagato_yuki/anim/nagato_jog.zip'
    with ZipFile(path,'w',ZIP_DEFLATED) as archive:
        archive.writestr('anim.bin',header+b''.join(chunks)+hash_table)


if __name__=='__main__':
    write_jog()
