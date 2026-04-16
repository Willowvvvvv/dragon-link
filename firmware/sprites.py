"""
Dragon Link - Cute Q-version pixel dragon sprites (RGB565).
Style: round head, big eyes, tiny wings, blush cheeks, small horns.
Pokémon Charmander / baby dragon aesthetic.
"""

# RGB565 color palette
C_TRANS  = 0x0000  # transparent key
C_RED    = 0xF986  # #FF3333 main body
C_DRED   = 0xB104  # #B01020 body shadow
C_ORANG  = 0xFC60  # #FF8C00 belly/horns
C_YELLO  = 0xFFE0  # #FFFF00 highlight
C_WHITE  = 0xFFFF
C_BLACK  = 0x0000
C_PINK   = 0xFBD0  # #FF7890 blush/tongue
C_GREEN  = 0x07E0
C_GREY   = 0x7BEF
C_DGREY  = 0x39E7
C_LBLUE  = 0x867F  # #88CCFF light blue wing

PALETTE = [
    C_TRANS,   # 0
    C_RED,     # 1 body
    C_DRED,    # 2 shadow
    C_ORANG,   # 3 belly/horn
    C_YELLO,   # 4 highlight
    C_WHITE,   # 5 eye white
    C_BLACK,   # 6 outline/pupil
    C_PINK,    # 7 blush/tongue
    C_GREY,    # 8
    C_DGREY,   # 9
    C_LBLUE,   # 10 wing
]

# -- Main body: 24x24 cute chibi dragon --
BODY_W = 24
BODY_H = 24
_ = 0; R = 1; D = 2; O = 3; Y = 4; W = 5; B = 6; P = 7; G = 8; L = 10
# fmt: off
BODY = bytes([
# Row 0-3: horns + head top
_,_,_,_,_,_,_,O,_,_,_,_,_,_,O,_,_,_,_,_,_,_,_,_,
_,_,_,_,_,_,O,O,_,_,_,_,_,O,O,_,_,_,_,_,_,_,_,_,
_,_,_,_,_,_,B,R,B,B,B,B,B,R,B,_,_,_,_,_,_,_,_,_,
_,_,_,_,_,B,R,R,R,R,R,R,R,R,R,B,_,_,_,_,_,_,_,_,
# Row 4-7: big round head with eyes
_,_,_,_,B,R,R,R,R,R,R,R,R,R,R,R,B,_,_,_,_,_,_,_,
_,_,_,B,R,R,W,W,W,R,R,R,W,W,W,R,R,B,_,_,_,_,_,_,
_,_,_,B,R,W,W,B,W,R,R,W,W,B,W,R,R,B,_,_,_,_,_,_,
_,_,_,B,R,W,B,B,W,R,R,W,B,B,W,R,R,B,_,_,_,_,_,_,
# Row 8-9: cheeks + nose
_,_,_,B,R,R,W,W,R,R,R,R,W,W,R,R,R,B,_,_,_,_,_,_,
_,_,_,B,R,P,P,R,R,R,B,R,R,P,P,R,R,B,_,_,_,_,_,_,
# Row 10-11: mouth area
_,_,_,_,B,R,R,R,R,B,B,B,R,R,R,R,B,_,_,_,_,_,_,_,
_,_,_,_,_,B,R,R,R,R,R,R,R,R,R,B,_,_,_,_,_,_,_,_,
# Row 12-15: neck + body + wings
_,_,_,_,_,_,B,R,R,R,R,R,R,R,B,_,_,_,_,_,_,_,_,_,
_,_,_,L,L,B,R,R,O,O,O,O,R,R,R,B,L,L,_,_,_,_,_,_,
_,_,L,L,L,B,R,O,O,Y,Y,O,O,R,R,B,L,L,L,_,_,_,_,_,
_,_,_,L,L,B,R,O,Y,Y,Y,Y,O,R,R,B,L,L,_,_,_,_,_,_,
# Row 16-19: lower body
_,_,_,_,_,B,R,R,O,O,O,O,R,R,R,B,_,_,_,_,_,_,_,_,
_,_,_,_,_,B,R,R,R,R,R,R,R,R,R,B,_,_,_,_,_,_,_,_,
_,_,_,_,_,B,R,D,R,R,R,R,R,D,R,B,_,_,_,_,_,_,_,_,
_,_,_,_,_,B,R,D,D,R,R,R,D,D,R,B,_,_,_,_,_,_,_,_,
# Row 20-23: feet + tail
_,_,_,_,B,D,D,D,B,_,_,_,B,D,D,D,B,_,_,_,_,_,_,_,
_,_,_,_,B,D,B,D,B,_,_,_,B,D,B,D,B,_,_,_,_,_,_,_,
_,_,_,_,_,B,_,B,_,_,_,_,_,B,_,B,_,R,R,B,_,_,_,_,
_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,R,O,B,_,_,_,
])
# fmt: on

# -- Eye overlays (5x3 each) --
EYE_W = 5
EYE_H = 3
EYE_OFFSET_X = 6   # left eye position within body
EYE_OFFSET_Y = 6

EYE_OPEN = bytes([
    W,W,B,W,_,
    W,B,B,W,_,
    _,W,W,_,_,
])

EYE_CLOSED = bytes([
    _,_,_,_,_,
    B,B,B,B,_,
    _,_,_,_,_,
])

EYE_HAPPY = bytes([
    _,B,_,B,_,
    _,_,B,_,_,
    _,_,_,_,_,
])

# Right eye offset (6 pixels right of left eye)
EYE_R_OFFSET_X = 12

# -- Mouth overlays (5x2) --
MOUTH_W = 5
MOUTH_H = 2
MOUTH_OFFSET_X = 9
MOUTH_OFFSET_Y = 10

MOUTH_CLOSED = bytes([
    _,B,B,B,_,
    _,_,_,_,_,
])

MOUTH_OPEN = bytes([
    B,B,B,B,B,
    B,P,P,P,B,
])

MOUTH_HAPPY = bytes([
    _,B,_,B,_,
    _,_,B,_,_,
])

# -- Tail sway offsets --
TAIL_SWAY = [0, 0, 1, 1, 0, 0, -1, -1]

# -- Small overlay icons --
ZZZ_W = 6
ZZZ_H = 5
ZZZ = bytes([
    _,W,W,W,_,_,
    _,_,_,W,_,_,
    _,_,W,_,_,_,
    _,W,_,_,_,_,
    _,W,W,W,_,_,
])

HEART_W = 5
HEART_H = 5
HEART = bytes([
    _,R,_,R,_,
    R,R,R,R,R,
    R,R,R,R,R,
    _,R,R,R,_,
    _,_,R,_,_,
])

BUBBLE_W = 7
BUBBLE_H = 6
BUBBLE = bytes([
    _,W,W,W,W,W,_,
    W,W,W,W,W,W,W,
    W,W,W,W,W,W,W,
    _,W,W,W,W,W,_,
    _,_,_,W,W,_,_,
    _,_,_,_,W,_,_,
])

EXCL_W = 3
EXCL_H = 7
EXCL = bytes([
    _,Y,_,
    _,Y,_,
    _,Y,_,
    _,Y,_,
    _,_,_,
    _,Y,_,
    _,_,_,
])

BONE_W = 9
BONE_H = 3
BONE = bytes([
    W,W,_,_,_,_,_,W,W,
    _,W,W,W,W,W,W,W,_,
    W,W,_,_,_,_,_,W,W,
])

# -- Accessory overlays --
HAT_DOCTOR_W = 10
HAT_DOCTOR_H = 5
HAT_DOCTOR = bytes([
    _,_,_,B,B,B,B,_,_,_,
    _,_,B,G,G,G,G,B,_,_,
    _,B,B,B,B,B,B,B,B,_,
    B,G,G,G,G,G,G,G,G,B,
    _,B,B,B,B,B,B,B,B,_,
])

HORN_DEVIL_W = 12
HORN_DEVIL_H = 4
HORN_DEVIL = bytes([
    R,_,_,_,_,_,_,_,_,_,_,R,
    R,R,_,_,_,_,_,_,_,_,R,R,
    _,R,R,_,_,_,_,_,_,R,R,_,
    _,_,_,_,_,_,_,_,_,_,_,_,
])

# -- Recording indicator (mic icon 5x5) --
MIC_W = 5
MIC_H = 5
MIC_ICON = bytes([
    _,_,R,_,_,
    _,R,R,R,_,
    _,R,R,R,_,
    _,_,R,_,_,
    _,R,R,R,_,
])
