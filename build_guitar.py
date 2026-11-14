"""Build the three-direction strumming animation on Yuki's existing rig."""
from math import atan2, pi, sin
from struct import pack, unpack_from
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from build_jog import (ARM_SKIN, CARRY, ELEMENT, FACINGS, FRAME_COUNT as JOG_FRAMES,
                       HAND, HAND_DETAIL, LOWER_ARM, RUN_SLEEVE_FRAME, TORSO,
                       UPPER_ARM, idle_templates, rotate)
from inspect_assets import WORK

NAME = "nagato_guitar_play"
CLOAK_NAME = "nagato_guitar_play_cloak"
GUITAR_SYMBOL = 0x4F38567F  # pan_flute01
CAPE_FRONT = 0xA9C1D0F2  # guitar_cape_front
FRETTING_HAND = 20
PICKING_HAND = 21
FRAME_COUNT = 34
STRUM_FRAMES = 9
FIRST_SLEEVE = RUN_SLEEVE_FRAME+3*JOG_FRAMES*len(FACINGS)


def strum_pose(elements, facing, frame, covered=False):
    side, back = facing == 5, facing == 2
    beat = 2*pi*((frame-7)%STRUM_FRAMES)/STRUM_FRAMES
    guitar_angle = (1.08 if not back else -1.08)+.028*sin(beat)
    guitar_turn = rotate(guitar_angle)
    guitar_matrix = guitar_turn*(.75 if covered else .79)
    guitar_origin = np.array((17 if side else -12 if back else 12,-78))
    if covered:
        guitar_origin += (7 if back else -8,4)
    fret = guitar_origin+guitar_matrix@np.array((0,-38 if side else -41))
    strum = guitar_origin+guitar_matrix@np.array((6*sin(beat),28+5*sin(beat)))
    normal = [el for el in elements if el[2] != CARRY]
    shoulders = [] if covered else [np.array(el[7:9]) for el in normal if el[0]==UPPER_ARM]
    pose = [el for el in normal if el[0] not in (UPPER_ARM,ARM_SKIN,LOWER_ARM,HAND,HAND_DETAIL)]
    sleeves = []
    guitar_hands = side
    for arm,shoulder in enumerate(shoulders):
        fretting = (shoulder[0] > 0) != back
        hand_position = fret if fretting else strum
        wrist = hand_position
        if guitar_hands:
            wrist = hand_position+guitar_turn@np.array((2,8) if fretting else (-4,8))
            hand_frame = FRETTING_HAND if fretting else PICKING_HAND
            grip = guitar_turn
        elbow = .54*shoulder+.46*wrist+np.array((9 if shoulder[0]>0 else -10,15))
        forearm = wrist-elbow
        if not guitar_hands:
            old_elbow,hand = (min((e for e in normal if e[0]==key),key=lambda e:abs(e[7]-shoulder[0]))
                              for key in (LOWER_ARM,HAND))
            old_forearm = np.array(hand[7:9])-np.array(old_elbow[7:9])
            turn = rotate(atan2(forearm[1],forearm[0])-atan2(old_forearm[1],old_forearm[0]))
            a,b,c,d = hand[3:7]
            grip = turn@np.array(((a,c),(b,d)))
            hand_frame = hand[1]
        direction = FACINGS.index(facing)+len(FACINGS)*covered
        number = FIRST_SLEEVE+2*(direction*STRUM_FRAMES+frame%STRUM_FRAMES)+arm
        # Keep the far sleeve behind the shirt and neck. Only the fingers
        # crossing the strings belong in front of the guitar.
        sleeve_depth = 3.5 if back else (1.0 if side and fretting else -3.12)
        pose.append((HAND,hand_frame,TORSO,*grip.T.ravel(),*hand_position,3.45 if back else -3.23))
        pose.append((LOWER_ARM,number,TORSO,1,0,0,1,*elbow,sleeve_depth))
        sleeves.append((number,(shoulder-elbow,np.zeros(2),forearm)))
    pose.append((GUITAR_SYMBOL,0,TORSO,*guitar_matrix.T.ravel(),*guitar_origin,3.25 if back else -3))
    if covered and not back:
        torso = next(el for el in pose if el[0]==TORSO)
        pose.append((CAPE_FRONT,*torso[1:-1],-3.06))
    return pose,sleeves


def write_guitar():
    idle, hashes = idle_templates()
    symbols = ((GUITAR_SYMBOL,b"pan_flute01"),(CAPE_FRONT,b"guitar_cape_front"))
    hashes = pack("<I",unpack_from("<I",hashes)[0]+len(symbols))+hashes[4:]
    hashes += b"".join(pack("<2I",key,len(symbol))+symbol for key,symbol in symbols)
    chunks = []
    count = 0
    for covered,name in ((False,NAME),(True,CLOAK_NAME)):
        for facing in FACINGS:
            bank,box,elements = idle[facing]
            chunks.append(pack("<I",len(name))+name.encode()+pack("<BIfI",facing,bank,30,FRAME_COUNT))
            for frame in range(FRAME_COUNT):
                pose,_ = strum_pose(elements,facing,frame,covered)
                # Klei stores the frontmost element first, as in the source rig.
                ordered = sorted(pose, key=lambda element: element[-1])
                chunks.append(pack("<4fII",*box,0,len(ordered))+b"".join(ELEMENT.pack(*el) for el in ordered))
                count += len(pose)
    entries = 2*len(FACINGS)
    header = b"ANIM"+pack("<5I",4,count,FRAME_COUNT*entries,0,entries)
    with ZipFile(WORK/"nagato_yuki/anim/nagato_guitar_play.zip","w",ZIP_DEFLATED) as archive:
        archive.writestr("anim.bin",header+b"".join(chunks)+hashes)


if __name__ == "__main__":
    write_guitar()
