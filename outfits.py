from PIL import Image, ImageDraw, ImageFilter, ImageOps
import numpy as np

INK = '#251e27'
BLUE = '#7194ab'
RIBBON = '#763343'
SHIRT = '#eee4d7'
BROWN = '#4e3935'
CAPE = '#503d40'
LINING = '#795957'
SIDE_CAPE_FRAME = 11
SIDE_CAPE_LEVELS = 12
SIDE_CAPE_STEP = 4
CAPE_RUN_LEVELS = 6


def cloth_texture(image):
    pixels=np.array(image)
    y,x=np.mgrid[:image.height,:image.width]
    thread=2.4*(np.sin((x+y)*1.07)+np.sin((x-y)*1.22))
    grain=np.random.default_rng(4903).normal(0,2.4,x.shape)
    light=thread+grain+1.3*np.sin((x-2*y)*.13)
    fabric=(pixels[:,:,3]>15)&(pixels[:,:,:3].max(axis=2)>46)
    rgb=pixels[:,:,:3].astype(float)
    rgb[fabric]=np.clip(rgb[fabric]+light[fabric,None],0,255)
    pixels[:,:,:3]=rgb
    return Image.fromarray(pixels)


class Art:
    """Draw smooth silhouettes in symbol coordinates, including their rig origin."""
    scale = 3

    def __init__(self, bounds, image=None):
        self.bounds = bounds
        self.shirt_scale = 1
        x, y, right, bottom = bounds
        size = (round((right-x)*self.scale), round((bottom-y)*self.scale))
        self.image = Image.new('RGBA',size) if image is None else image.resize(size,Image.Resampling.BICUBIC)
        self.draw = ImageDraw.Draw(self.image)

    def point(self, point):
        x,y=point
        if y>-65:
            y=-65+(y+65)*self.shirt_scale
        return ((x-self.bounds[0])*self.scale, (y-self.bounds[1])*self.scale)

    def path(self, nodes, fill, stroke=INK, width=2.2):
        points = [nodes[0]]
        for node in nodes[1:]:
            if len(node)==2:
                points.append(node)
                continue
            x,y = points[-1]
            a,b,c,d,e,f = node
            for k in range(1,13):
                t=k/12
                q=1-t
                points.append((q**3*x+3*q*q*t*a+3*q*t*t*c+t**3*e,
                               q**3*y+3*q*q*t*b+3*q*t*t*d+t**3*f))
        pixels = [self.point(p) for p in points]
        if fill:
            self.draw.polygon(pixels,fill=fill)
            pixels.append(pixels[0])
        if stroke:
            self.draw.line(pixels,fill=stroke,width=max(1,round(width*self.scale)),joint='curve')

    def dot(self,x,y,r,color):
        self.draw.ellipse((self.point((x-r,y-r)),self.point((x+r,y+r))),fill=color)

    def result(self):
        w,h=self.image.size
        return self.image.resize((round(w/self.scale),round(h/self.scale)),Image.Resampling.LANCZOS)


def shirt(art, number, style):
    side = 3 <= number <= 5
    back = 6 <= number <= 8
    # Front and back share the waist joint at x=0. Side poses have a narrower
    # chest plane and shift the collar towards the face in the original bank.
    if side:
        outer=[(-14,-75),(-1,-82,12,-80,18,-69),(24,-58,22,-43,21,-34),
               (19,-22,21,-10,22,1),(13,6,-12,6,-22,1),(-21,-27,-22,-57,-14,-75)]
        neck=[(-10,-76),(9,-80),(19,-68),(7,-49)]
        center=15
    else:
        outer=[(-19,-71),(-15,-77,-7,-80,0,-79),(7,-80,15,-77,19,-71),
               (24,-69,29,-66,30,-58),(27,-44,24,-26,25,-12),
               (26,-7,26,-1,25,2),(12,8,-12,8,-25,2),
               (-26,-1,-26,-7,-25,-12),(-24,-26,-27,-44,-30,-58),(-29,-66,-24,-69,-19,-71)]
        neck=[(-13,-75),(-6,-79,6,-79,13,-75),(0,-42)]
        center=0
    winter=style=='winter'
    art.path(outer,BROWN if winter else '#f1e9df')
    if winter:
        left,right=(-21,21) if side else (-24,24)
        art.path([(left,-11),(left+10,-5,right-10,-5,right,-11),
                  (right,1),(right-12,7,left+12,7,left,1)],'#3f302e',width=1.5)
        for x in range(left+3,right,5):
            rib_y=2-4*(x/right)**2
            art.path([(x,rib_y-7),(x+.4,rib_y)],None,'#644b42',1.15)
    else:
        edge=19 if side else 23
        art.path([(-edge,-49),(-edge+6,-40,-edge+4,-18,-edge+11,-8),
                  (-2,-5,-7,1,-edge,1),(-edge+1,-15,-edge-1,-37,-edge,-49)],'#d7cfc9',None)
        art.path([(edge,-36),(edge-5,-26,edge-8,-13,edge-17,-9),
                  (edge-11,-9,edge-5,-10,edge-1,-13)],'#e1d5cc',None)
        art.path([(-edge+3,-8),(-edge+11,-4,edge-9,-4,edge-3,-8)],None,'#c3b6af',1.25)
    if back:
        art.path([(-22,-73),(-13,-69,13,-69,22,-73),(22,-47),
                  (13,-42,-13,-42,-22,-47)],BLUE)
        art.path([(-18,-68),(-18,-51),(-10,-47,10,-47,18,-51),(18,-68)],None,RIBBON,2.6)
        if not winter:
            art.path([(-21,-49),(-13,-45,13,-45,21,-49)],None,'#9ab8c7',1.25)
        return

    art.path(neck,'#c6d6d9' if winter else '#dce8e8',None)
    if side:
        art.path([(-17,-74),(-7,-78),(-3,-65,8,-50,15,-45),
                  (18,-55,16,-67,15,-73),(20,-71),(24,-56,23,-44,18,-39),
                  (10,-38,0,-46,-8,-55),(-16,-64,-18,-68,-17,-74)],BLUE)
        art.path([(-15,-72),(-9,-56,8,-42,18,-42),(20,-46,20,-55,18,-63)],None,RIBBON,2.4)
        if not winter:
            art.path([(-16,-70),(-8,-60,4,-47,14,-46)],None,'#a0bfce',1.35)
    else:
        art.path([(-24,-68),(-14,-76),(-9,-58,-4,-47,0,-43),(4,-47,9,-58,14,-76),(24,-68),
                  (16,-53,9,-42,0,-35),(-9,-42,-16,-53,-24,-68)],BLUE)
        art.path([(-20,-67),(-13,-54,-6,-44,0,-39),(6,-44,13,-54,20,-67)],None,RIBBON,2.55)
        if not winter:
            art.path([(-17,-70),(-13,-61,-7,-51,-1,-46)],None,'#a0bfce',1.35)
            art.path([(4,-48),(9,-53,13,-60,16,-67)],None,'#96b4c4',1.35)
    if winter:
        art.path([(center,-28),(center+1,-16,center+1,-5,center+1,2)],None,'#251c20',2)
        if not side:
            for sign in (-1,1):
                art.path([(sign*13,-16),(sign*21,-19),(sign*23,-10)],None,'#816158',1.8)
        art.dot(center+4,-9,1.7,'#b08971')
    bow(art, center, -35 if not side else -40, .76 if side else 1, RIBBON, '#a75465',
        profile=side and not winter)


def bow(art, x, y, size, fill, high, profile=False):
    def p(coords):
        def project(u,v):
            if profile:
                return x+size*(u*(.77 if u<0 else .37)+v*.16),y+size*(v-.16*u)
            return x+size*u,y+size*v
        return [tuple(v for u,k in zip(node[::2],node[1::2]) for v in project(u,k))
                for node in coords]
    art.path(p([(0,0),(-6,6,-6,15,-9,23),(-4,20),(-1,22),(2,7),
                (8,22),(11,19),(14,20),(10,9,5,4,3,0)]),fill,width=1.65)
    art.path(p([(0,-1),(-4,-4,-10,-8,-15,-6),(-16,-2,-15,4,-12,6),
                (-7,6,-3,4,0,2),(3,4,10,6,14,4),(15,0,15,-4,13,-6),
                (8,-6,4,-4,0,-1)]),fill,width=1.65)
    art.path(p([(-12,-4),(-6,-2,-3,-1,0,1),(7,-2,11,-3,13,-3)]),None,high,1.3)
    art.dot(x,y,2.8*size,high)


def resting_cloak(art,side,flare):
    if side:
        art.path([(13,-63),(-5,-72,-19,-84,-33,-84),
                  (-34,-70,-43,-53,-43,-39),(-44,-11,-47,17,-58,37),
                  (-45,43,-24,41,-11,39),(-13,15,-15,-8,-8,-27),
                  (-1,-45,8,-49,13,-63)],CAPE)
        art.path([(-34,-58),(-36,-28,-44,14,-47,36)],None,'#755451',1.8)
        art.path([(-23,-47),(-29,-23,-27,13,-19,36)],None,'#3d2d35',1.7)
        return

    def panel(sign):
        def project(nodes):
            return [tuple(v for x,y in zip(node[::2],node[1::2])
                          for v in (sign*(x-flare*cape_hem_weight(y)),
                                    y-.25*flare*cape_hem_weight(y))) for node in nodes]

        art.path(project([(-8,-65),(-18,-81,-28,-86,-36,-84),
                          (-34,-69,-42,-53,-43,-42),(-49,-15,-50,19,-58,37),
                          (-45,43,-34,40,-27,40),(-28,14,-22,-13,-14,-29),
                          (-12,-44,-9,-55,-8,-65)]),CAPE)
        art.path(project([(-31,-59),(-33,-28,-43,13,-46,36)]),None,'#755451',1.8)
        art.path(project([(-13,-57),(-20,-22,-28,13,-31,35)]),None,'#3d2d35',1.7)

    panel(-1)
    panel(1)


def cape_hem_weight(y):
    return max(0, (y+58)/100)**2


def cloak(art, number, trail=0, flare=0):
    side=3 <= number <= 5
    back=6 <= number <= 8
    if back:
        def panel(nodes, fill, stroke=INK, width=2.2):
            points = [tuple(v for x, y in zip(node[::2],node[1::2])
                            for v in (x*(1+flare/55*cape_hem_weight(y)),
                                      y-.33*flare*cape_hem_weight(y))) for node in nodes]
            art.path(points, fill, stroke, width)

        panel([(-29,-86),(-18,-88,-7,-76,0,-76),(7,-76,18,-88,29,-86),
                  (29,-72,29,-65,36,-56),(45,-34,47,-3,57,34),
                  (44,41,31,38,23,39),(12,47,-2,39,-13,42),
                  (-25,38,-39,45,-58,35),(-46,11,-45,-20,-38,-46),(-32,-62,-28,-74,-29,-86)],CAPE)
        panel([(-43,-79),(-24,-87,-12,-86,0,-82),(13,-87,28,-87,43,-79),
                  (27,-75,16,-63,0,-60),(-17,-65,-28,-75,-43,-79)],'#5b4647')
        panel([(-33,-79),(-18,-75,20,-74,35,-79)],None,'#765957',1.55)
        panel([(-21,-59),(-22,-32,-30,6,-41,34)],None,'#3e2e34',1.65)
        panel([(17,-59),(25,-29,31,9,42,33)],None,'#3e2e34',1.65)
        panel([(-3,-54),(-1,-32,-4,1,1,39)],None,'#60494a',1.5)
        return

    offset=10 if side else 0
    front_edge=43 if side else 57
    opening=min(1,trail/22) if side else 0
    hem_lift=trail*.35
    if trail:
        # The lower edge turns back past the shoulder as the panel lifts.
        front_edge-=94*opening
        art.path([(-31,-86),(-21,-85,-6,-72,offset,-68),
                  (offset+11,-73,22,-84,31,-86),(29,-72,31,-61,36,-48),
                  (42-71*opening,-25,front_edge+5,13-hem_lift,front_edge,36-hem_lift-9*opening),
                  (front_edge-12,44-hem_lift-9*opening,25-81*opening,38-hem_lift-9*opening,
                   13-77*opening,42-hem_lift-9*opening),
                  (-70*opening,46-hem_lift-12*opening,-15-trail*.22-45*opening,
                   40-trail*.20-11*opening,-27-trail*.42-25*opening,43-trail*.34-8*opening),
                  (-39-trail*.48,45-trail*.55,-51-trail*.75,41-trail*.90,-60-trail,36-trail*.98),
                  (-48-trail*.67,17-trail*.76,-46-trail*.14,-31,-36,-50),
                  (-30,-63,-28,-73,-31,-86)],CAPE)
        art.path([(-31,-61),(-35-trail*.17,-28,-43-trail*.68,14-trail*.8,-52-trail*.89,35-trail*.93),
                  (-42-trail*.61,38-trail*.76),(-34-trail*.40,23-trail*.46,-26-trail*.14,-24,-26,-55)],
                 '#6b504e',None)
        art.path([(25,-58),(33-59*opening,-30,front_edge-10,15-9*opening,
                   front_edge-6,34-hem_lift-9*opening),(front_edge-13,37-hem_lift-9*opening),
                  (front_edge-17,19-8*opening,24-53*opening,-20,21,-55)],'#674c49',None)
        art.path([(offset-1,-54),(offset-4-35*opening,-28,offset+7-60*opening,8,
                                  offset+5-79*opening,40-hem_lift-9*opening)],None,'#32252a',2.1)
        art.path([(offset+3,-53),(offset+1-35*opening,-31,offset+11-60*opening,8,
                                  offset+10-79*opening,37-hem_lift-9*opening)],None,'#705350',1.4)
    else:
        resting_cloak(art,side,flare)
    collar_right=43 if side else 49
    art.path([(-49,-75),(-35,-83,-26,-83,-14,-79),(offset,-67),(offset-5,-59),
              (-22,-63,-37,-70,-49,-75)],LINING)
    art.path([(collar_right,-76),(33,-84,23,-83,14,-79),(offset,-67),
              (offset+6,-59),(22,-63,37,-70,collar_right,-76)],'#8c6862')
    art.path([(-44,-75),(-27,-79,-16,-74,offset-3,-65)],None,'#a68274',1.3)
    art.path([(-25,-47),(-20,-42,-17,-40,-15,-34)],None,'#8b6860',1.4)
    if side:
        shoulder=-42-3*opening
        art.path([(offset,-62),(-4,-63,-17,-72,-27,-76),
                  (-36,-76,shoulder,-68,shoulder,-60),
                  (shoulder-2,-55,shoulder-3,-51,shoulder-5,-49),
                  (-31,-49,-12,-52,offset,-62)],'#61494b',width=1.65)
        art.path([(shoulder-1,-52),(-29,-51,-10,-56,offset-2,-61)],None,'#8c6764',1.45)
    bow(art,offset+3 if side else offset,-60,1 if side else 1.22,'#927068','#bd9483',profile=side)


def leg_joints(number):
    return (
        ((-5,-11),(-7,13),(-9,35), -7,7),
        ((-4,-10),(-5,15),(-5,38), 0,11),
        ((0,-8),(0,16),(1,40), 0,11),
        ((-5,-7),(-5,15),(-5,39), 0,6),
        ((2,-9),(-5,10),(-12,19), -28,8),
        ((-4,-9),(-3,17),(-1,39), 0,10),
        ((1,-9),(-11,9),(-23,19), -36,7),
        ((-5,-9),(-14,11),(-4,21), 24,7),
        ((0,-5),(3,20),(7,44), 9,8),
    )[number]


def uniform_leg(number):
    """Keep each loafer on its calf's frame so it cannot swing on the foot joint."""
    return draw_leg(*leg_joints(number), bounds=(-41,-21,28,56))


def draw_leg(hip, knee, ankle, angle, toe, bounds):
    hip, knee, ankle = (np.array(point,dtype=float) for point in (hip,knee,ankle))

    def cross_section(center, direction, radius):
        normal=np.array((-direction[1],direction[0]))
        normal *= radius/np.linalg.norm(normal)
        return tuple(center+normal),tuple(center-normal)

    thigh=knee-hip
    calf=ankle-knee
    top_left,top_right=cross_section(hip,thigh,6.3)
    bend_left,bend_right=cross_section(knee,ankle-hip,5.8)
    sock_center=knee+calf*.25
    sock_left,sock_right=cross_section(sock_center,calf,5.5)
    heel_left,heel_right=cross_section(ankle,calf,4.5)

    art=Art(bounds)
    art.path([top_left,bend_left,sock_left,heel_left,heel_right,
              sock_right,bend_right,top_right],'#edc4a0',width=1.8)
    art.path([sock_left,heel_left,heel_right,sock_right],'#38435d',width=1.55)
    art.path([sock_left,sock_right],None,'#596984',1.2)

    # Side poses show the rounded toe. Bent poses use a compact toe cap.
    theta=np.deg2rad(angle)
    cos,sin=np.cos(theta),np.sin(theta)
    def shoe_path(nodes, color, stroke=INK, width=1.6):
        transformed=[]
        for node in nodes:
            points=[]
            for x,y in zip(node[::2],node[1::2]):
                points.extend((ankle[0]+cos*x-sin*y,ankle[1]+sin*x+cos*y))
            transformed.append(tuple(points))
        art.path(transformed,color,stroke,width)

    shoe_path([(-5,-4),(0,-6,4,-4,4,-1),(5,0,toe,0,toe,3),
               (toe,7,toe-3,8,toe-6,8),(0,9,-5,8,-6,6),(-7,4,-6,-1,-5,-4)],'#62443a')
    shoe_path([(-5,5),(-2,7,toe-4,7,toe-1,5)],None,'#312329',1.7)
    shoe_path([(-2,1),(0,2,3,3,5,2)],None,'#ab8067',1.25)
    return art.result(),art.bounds



def uniform_body(number, style, trail=0, flare=0):
    bounds=(-65-trail-flare,-91,65+flare,48) if style=='cloak' else (-36,-85,36,10)
    art=Art(bounds)
    if style=='cloak' and number<6:
        # The skirt sits between the lining and the open front panels.
        if trail:
            opening=min(1,trail/22)
            art.path([(12,-59),(29-47*opening,-26,-12-49*opening,14,-28-37*opening,39-9*opening),
                      (-49,35,-60,27,-76-trail*.46,30-trail*.57),
                      (-55-trail*.35,1,-28,-51,-7,-67)],'#3d2d35')
        elif number>=3:
            # The far panel drops behind the side of the uniform.
            art.path([(11,-72),(33,-62,33,-44,29,-30),
                      (22,-12,23,13,36,34),(23,40,-15,37,-28,35),
                      (-19,9,-22,-29,-10,-59)],'#3d2d35')
        cloth,skirt_bounds=skirt(0,False,profile=number>=3)
        art.image.alpha_composite(cloth.resize((cloth.width*art.scale,cloth.height*art.scale),
                                                Image.Resampling.BICUBIC),
                                  ((skirt_bounds[0]-bounds[0])*art.scale,
                                   (skirt_bounds[1]-bounds[1]+1)*art.scale))
    art.shirt_scale=.85
    shirt(art,number,'summer' if style=='cloak' else style)
    art.shirt_scale=1
    if style=='cloak':
        cloak(art,number,trail,flare)
    image=art.result()
    return (cloth_texture(image) if style=='cloak' else image),bounds


def ghost_wisp(number, bounds):
    left, top, right, bottom = bounds
    art = Art(bounds)
    center = (left + right) / 2
    start = top + (bottom - top) * 0.36
    length = bottom - start
    sway = 13 * np.sin(2 * np.pi * number / 16)

    def path(nodes, fill, stroke='#42354f', width=3):
        projected = [tuple(v for x, y in zip(node[::2], node[1::2])
                           for v in (center + x + sway * y**2, start + length * y))
                     for node in nodes]
        art.path(projected, fill, stroke, width)

    path([(-48, 0.02), (-25, -0.02, 23, -0.02, 47, 0.02),
          (50, 0.27, 75, 0.55, 45, 0.72), (29, 0.81, 12, 0.81, 20, 0.91),
          (23, 0.97, 9, 0.99, -13, 0.99), (1, 0.96, 1, 0.92, -10, 0.89),
          (-26, 0.84, -31, 0.78, -36, 0.73), (-67, 0.65, -65, 0.43, -55, 0.23),
          (-48, 0.12, -49, 0.06, -48, 0.02)], '#bcb6cd')
    path([(-26, 0.02), (1, 0.02, 7, 0.09, 15, 0.23), (20, 0.41, 43, 0.56, 30, 0.68),
          (9, 0.79, -9, 0.78, -8, 0.86), (-37, 0.73, -48, 0.53, -41, 0.30),
          (-37, 0.18, -34, 0.10, -26, 0.02)], '#dad4e8', None)
    path([(-48, 0.46), (-48, 0.57, -43, 0.66, -29, 0.72)], None, '#9286a5', 2.4)
    return art.result()

def guitar_cape_front(number):
    art=Art((-65,-91,65,48))
    cloak(art,number)
    return cloth_texture(art.result()),art.bounds


def outfit_sleeve(symbol, number):
    lower=symbol=='arm_lower'
    if lower:
        wrist=((0,31),(-2,44),(-37,13),(0,30),(-2,44),(0,31),(-37,13))[number]
    else:
        wrist=((-1,38),(-2,36),(0,34),(-1,38),(0,20))[number]
    length=np.hypot(*wrist)
    tangent=np.array(wrist)/length
    across=np.array((tangent[1],-tangent[0]))
    art=Art((-54,-23,31,62))

    def stitch(nodes,fill,stroke=INK,width=2):
        transformed=[]
        for node in nodes:
            points=[]
            for x,y in zip(node[::2],node[1::2]):
                points.extend(across*x+tangent*y)
            transformed.append(tuple(points))
        art.path(transformed,fill,stroke,width)

    shoulder=10 if lower else 13
    cuff=8 if lower else 11
    overlap=11 if lower else 7
    stitch([(-shoulder,1),(-shoulder,-overlap,shoulder,-overlap,shoulder,1),
            (shoulder+2,length*.40,cuff+2,length*.67,cuff,length-5),
            (cuff+1,length-1,cuff,length+3,0,length+4),
            (-cuff,length+3,-cuff-1,length-1,-cuff,length-5),
            (-cuff-2,length*.66,-shoulder-2,length*.35,-shoulder,1)],
           BROWN,INK)
    stitch([(-shoulder+3,3),(-shoulder+4,length*.30,-cuff+3,length*.66,-cuff+2,length-8),
            (-cuff+5,length-9),(-shoulder+7,length*.49,-shoulder+7,length*.28,-shoulder+3,3)],
           '#684c46',None)
    if lower:
        stitch([(-cuff,length-7),(0,length-5,cuff-3,length-6,cuff,length-8),
                (cuff,length+1),(0,length+5,-cuff+2,length+3,-cuff,length+1)],'#382b2a',width=1.5)
        for x in (-5,-2,2,5):
            stitch([(x,length-5),(x,length+1)],None,'#6c5148',1)
    return art.result(),art.bounds


def running_sleeve(shoulder, elbow, wrist, style):
    """Trace one continuous silhouette from shoulder to wrist around the elbow."""
    upper=elbow-shoulder
    lower=wrist-elbow
    before=elbow-upper*.23
    after=elbow+lower*.27
    curve=[(1-t)**2*before+2*t*(1-t)*elbow+t*t*after for t in np.linspace(0,1,9)]
    centers=np.array([shoulder-upper*.12,shoulder+upper*.43,shoulder+upper*.64,
                      *curve,wrist-lower*.23,wrist+lower*.04])
    tangent=np.gradient(centers,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=tangent[:,[1,0]]*[-1,1]
    winter=style=='winter'
    if winter:
        widths=np.interp(np.arange(len(centers)),[0,2,7,11,13],[9.5,10.5,8.6,7.9,6.3])
        fill=BROWN
    else:
        widths=np.interp(np.arange(len(centers)),[0,2,7,11,13],[7,6.7,5.9,5.4,4.8])
        fill='#ebc4a2'
    left=centers-normal*widths[:,None]
    right=centers+normal*widths[:,None]
    points=np.concatenate((left,right))
    low=np.floor(points.min(axis=0)).astype(int)-3
    high=np.ceil(points.max(axis=0)).astype(int)+3
    art=Art((*low,*high))

    def ribbon(a,b,color,stroke=None,width=1.3):
        art.path([tuple(p) for p in np.concatenate((a,b[::-1]))],color,stroke,width)

    if style=='cloak':
        # The mantle supplies the shoulder silhouette; only the bare part
        # below the sleeve opening is visible, even with the arm in front.
        left, right, centers = left[2:], right[2:], centers[2:]
    ribbon(left,right,fill,INK,1.7)
    ribbon(centers+.20*(left-centers),centers+.77*(left-centers),
           '#694e46' if winter else '#d8a584')
    if winter:
        ribbon(left[-2:],right[-2:],'#392c2c',INK)
        for t in (.22,.43,.64,.83):
            rib=left[-2:]+(right[-2:]-left[-2:])*t
            art.path([tuple(p) for p in rib],None,'#6c5148',1)
        fold=centers[6:10]+normal[6:10]*np.array((.9,2.8,3.3,1.4))[:,None]
        art.path([tuple(p) for p in fold],None,'#362b2b',1.2)
    elif style!='cloak':
        sleeve_left=left[:3]-normal[:3]*2.5
        sleeve_right=right[:3]+normal[:3]*2.5
        ribbon(sleeve_left,sleeve_right,SHIRT,INK,1.6)
        cuff_start=.34*sleeve_left[1]+.66*sleeve_left[2]
        cuff_end=.34*sleeve_right[1]+.66*sleeve_right[2]
        ribbon(np.array([cuff_start,sleeve_left[2]]),
               np.array([cuff_end,sleeve_right[2]]),BLUE,INK,1.15)
        art.path([tuple(.5*(cuff_start+sleeve_left[2])),tuple(.5*(cuff_end+sleeve_right[2]))],
                 None,RIBBON,1.2)
    return art.result(),art.bounds


def skirt(number, winter, profile=False):
    # The center hugs the pelvis while the outer hem follows the running pose.
    idle_hem=[(-42,18),(-32,23),(-20,28),(-6,29),(8,29),(22,27),(34,23),(43,17)]
    idle_waist=[(-24,-13),(-17,-11),(-10,-10),(-3,-9),(4,-9),(11,-10),(18,-11),(25,-13)]
    hem=(
        idle_hem,
        idle_hem,
        [(-52,-24),(-36,-15),(-24,-1),(-10,13),(5,18),(20,19),(32,17),(39,11)],
        [(-42,-13),(-28,-5),(-14,3),(0,7),(16,7),(33,2),(48,-7),(61,-22)],
    )[number]
    waist=(
        idle_waist,
        idle_waist,
        [(-23,-22),(-15,-20),(-7,-19),(1,-18),(9,-18),(17,-19),(25,-20),(32,-22)],
        [(-24,-25),(-17,-23),(-9,-22),(-2,-21),(6,-21),(14,-22),(22,-23),(30,-25)],
    )[number]
    waist=[(x,y-10) for x,y in waist]
    hem=[(x,y-5) for x,y in hem]
    if winter:
        shift=6 if number<2 else 3
        waist=[(x,y+shift) for x,y in waist]
    if profile:
        # A side view keeps the hip joint and the skirt length but projects
        # the waistband and the flare into a narrower silhouette.
        waist=[(.77*x+1,y) for x,y in waist]
        hem=[(.68*x+1,y+1.5*(x/42)**2) for x,y in hem]

    art=Art((-62,-41,68,36))
    outline=waist+list(reversed(hem))
    art.path(outline,'#6f93af',None)

    def between(start,end,t):
        return tuple(a+(b-a)*t for a,b in zip(start,end))

    for index,(top,bottom) in enumerate(zip(waist[:-1],hem[:-1])):
        next_top,next_bottom=waist[index+1],hem[index+1]
        fold_top=between(top,next_top,.35)
        fold_bottom=between(bottom,next_bottom,.58)
        curve=between(between(top,bottom,.63),between(next_top,next_bottom,.63),.45)
        art.path([top,fold_top,(*between(fold_top,curve,.5),*curve,*fold_bottom),bottom],
                 '#52748f' if index<4 else '#5a7c99',None)
        art.path([top,between(top,next_top,.12),between(bottom,next_bottom,.25),bottom],
                 '#45617c',None)
        gleam=between(fold_bottom,next_bottom,.42)
        art.path([between(fold_top,next_top,.3),between(gleam,next_bottom,.33),
                  between(gleam,fold_bottom,.18)],'#86a6bd',None)
    art.path([between(w,h,.87) for w,h in zip(waist,hem)],None,'#87a4ba',.9)
    art.path([between(w,h,.94) for w,h in zip(waist,hem)],None,'#496682',1.25)
    pixels=np.array(art.image)
    yy,xx=np.mgrid[:art.image.height,:art.image.width]/art.scale
    px=xx+art.bounds[0]
    py=yy+art.bounds[1]
    top=np.interp(px,[x for x,_ in waist],[y for _,y in waist])
    depth=np.clip(py-top,0,None)
    # The blouse casts a short shadow. A broader highlight gives the
    # pleats volume while the two sides turn away from the light.
    light=-25*np.exp(-depth/9)+7*np.exp(-((px+9)/25)**2)-8*(np.abs(px)/50)**2
    pixels[:,:,:3]=np.clip(pixels[:,:,:3].astype(float)+light[:,:,None],0,255)
    art.image=Image.fromarray(pixels)
    art.draw=ImageDraw.Draw(art.image)
    art.path(outline,None,INK,1.8)
    band_depth=5 if winter else 6
    band_bottom=[(x+(x/23)*1.7,y+band_depth) for x,y in waist]
    art.path(waist+list(reversed(band_bottom)),'#50677d' if winter else '#638399',width=1.35)
    art.path([(x,y+1.6) for x,y in waist[1:-1]],None,'#6e8797' if winter else '#91a9b9',1)
    return art.result(),art.bounds


def clothes(sprite, symbol, number, style):
    living={'torso_pelvis':10,'arm_upper':5,'arm_lower':7}
    if number>=living.get(symbol,0):
        return None
    rgba=np.array(sprite)
    w,h=sprite.size
    y,x=np.mgrid[:h,:w].astype(float)
    x/=max(w-1,1)
    y/=max(h-1,1)
    shade=7*np.sin(x*np.pi)-12*y+np.random.default_rng(230+number).normal(0,1.5,(h,w))
    color={
        'torso_pelvis':(104,137,157),'arm_upper':(224,214,203),'arm_lower':(231,188,153),
    }[symbol]
    if symbol=='arm_upper' and style=='summer' and number<4:
        color=np.where((y>.64)[...,None],(109,146,167),color)
        color=np.where(((y>.73)&(y<.82))[...,None],(120,57,69),color)
    mask=np.asarray(sprite.getchannel('A').filter(ImageFilter.MinFilter(3)))>55
    if symbol in ('arm_upper','arm_lower'):
        mask &= rgba[:,:,:3].astype(np.int16).sum(axis=2)>48
    rgb=np.clip(np.array(color)+shade[...,None],0,255)
    rgba[:,:,:3][mask]=rgb[mask]
    return Image.fromarray(rgba)


def floppy_hat(art, x, y, width, height, slope=.045, view='side', underside=False):
    """The folded crown sits over a brim that projects towards the face."""
    def patch(nodes,fill,stroke=INK,thick=2.5):
        transformed=[]
        for node in nodes:
            points=[]
            for u,v in zip(node[::2],node[1::2]):
                dx=u*width
                points.extend((x+dx,y+v*height+dx*slope))
            transformed.append(tuple(points))
        art.path(transformed,fill,stroke,thick)

    if view=='front':
        lip=[(.51,.23),(.40,.06,.20,-.17,.01,-.20),(-.18,-.21,-.40,.09,-.51,.28)]
        if underside:
            patch(lip+[(-.41,.48,-.19,.51,.01,.50),(.23,.50,.44,.43,.51,.23)],'#32262e')
            patch([(-.46,.29),(-.34,.39,-.18,.44,0,.44),
                   (.18,.44,.36,.38,.46,.28)],None,'#584043',1.6)
            return
        patch([(-.51,.28),(-.45,.15,-.36,.05,-.27,-.10),
               (-.26,-.25,-.21,-.39,-.19,-.53),(-.22,-.58,-.28,-.53,-.31,-.43),
               (-.34,-.35,-.38,-.34,-.39,-.27),(-.42,-.34,-.39,-.46,-.37,-.53),
               (-.35,-.64,-.35,-.74,-.29,-.79),(-.20,-.85,-.13,-.98,-.08,-1.01),
               (-.03,-1.04,.04,-.98,.09,-.94),(.16,-.88,.19,-.83,.20,-.75),
               (.20,-.62,.23,-.54,.29,-.47),(.36,-.36,.38,-.22,.40,-.11),
               (.45,.00,.50,.12,.51,.23)]+lip[1:],'#966f69')
        patch([(-.39,-.30),(-.33,-.47,-.30,-.63,-.25,-.72),
               (-.19,-.79,-.14,-.83,-.10,-.85),(-.07,-.83,-.04,-.80,.01,-.79),
               (-.03,-.72,-.06,-.62,-.09,-.56),(-.04,-.61,.03,-.63,.08,-.61),
               (.01,-.55,-.09,-.45,-.17,-.35),(-.11,-.39,.03,-.45,.15,-.45),
               (.19,-.43,.23,-.41,.26,-.38),(.10,-.39,-.05,-.27,-.18,-.19),
               (-.22,-.15,-.25,-.12,-.27,-.10),(-.27,-.20,-.23,-.30,-.19,-.42),
               (-.23,-.50,-.28,-.52,-.31,-.43),(-.34,-.35,-.38,-.34,-.39,-.30)],
              '#49343a',None)
        patch([(-.32,-.75),(-.22,-.82,-.15,-.94,-.08,-.98),
               (-.03,-.98,.03,-.95,.06,-.92),(.00,-.92,-.05,-.91,-.08,-.88),
               (-.20,-.87,-.23,-.76,-.32,-.75)],'#b68b7b',None)
        patch([(.18,-.31),(.25,-.30,.33,-.24,.39,-.13)],None,'#664a49',1.7)
        return

    if view=='back':
        # The game mirrors the rear-facing head symbol.
        patch([(-.52,.20),(-.48,.08,-.34,-.03,-.24,-.09),(-.11,-.18,.13,-.17,.25,-.08),
               (.39,-.02,.49,.08,.52,.20),(.46,.34,.21,.49,0,.50),
               (-.22,.49,-.45,.34,-.52,.20)],'#a47b70')
        patch([(-.33,-.02),(-.28,-.13,-.24,-.24,-.20,-.38),
               (-.20,-.49,-.17,-.53,-.19,-.60),(-.22,-.67,-.26,-.71,-.30,-.66),
               (-.33,-.59,-.36,-.56,-.37,-.48),(-.41,-.54,-.39,-.64,-.37,-.71),
               (-.36,-.85,-.27,-.87,-.21,-.92),(-.16,-.96,-.11,-1.02,-.08,-1.02),
               (-.01,-1.00,.05,-.91,.12,-.87),(.19,-.82,.23,-.81,.24,-.73),
               (.25,-.57,.29,-.48,.34,-.37),(.34,-.26,.36,-.22,.38,-.14),
               (.35,-.06,.30,.03,.25,.09),(.08,.18,-.15,.18,-.33,-.02)],'#916a65')
        patch([(-.38,-.59),(-.34,-.64,-.32,-.76,-.28,-.80),
               (-.27,-.76,-.23,-.74,-.18,-.74),(-.16,-.70,-.15,-.63,-.11,-.60),
               (-.08,-.59,-.06,-.59,-.03,-.57),(-.10,-.50,-.14,-.43,-.18,-.41),
               (-.16,-.49,-.17,-.53,-.19,-.60),(-.23,-.70,-.27,-.72,-.30,-.66),
               (-.33,-.59,-.36,-.56,-.37,-.48)],'#49363b',None)
        patch([(-.19,-.36),(-.11,-.29,.00,-.25,.17,-.26),(.13,-.21,.05,-.17,-.02,-.15),
               (-.06,-.14,-.10,-.14,-.13,-.13),(-.02,-.08,.17,-.08,.32,-.18),
               (.28,-.08,.20,-.02,.12,.02),(.04,.06,-.04,.08,-.12,.09),
               (-.09,.13,-.02,.15,.06,.18),(-.08,.20,-.24,.14,-.33,-.02),
               (-.26,-.13,-.23,-.24,-.19,-.36)],'#533c40',None)
        patch([(-.48,.20),(-.36,.33,-.16,.45,.02,.46),(.22,.44,.40,.33,.48,.20)],
              None,'#c0917f',1.65)
        return

    crown=[(-.29,.06),(-.25,-.08,-.19,-.24,-.19,-.40),
           (-.24,-.49,-.28,-.54,-.32,-.48),(-.37,-.43,-.36,-.31,-.42,-.29),
           (-.44,-.36,-.40,-.48,-.39,-.59),(-.38,-.74,-.26,-.80,-.15,-.88),
           (-.03,-.96,.06,-.90,.13,-.83),(.21,-.74,.25,-.68,.26,-.55),
           (.27,-.40,.30,-.29,.35,-.20),(.40,-.13,.42,-.06,.39,.02)]
    patch(crown,'#6b5152')
    patch([(-.39,-.59),(-.36,-.72,-.26,-.77,-.15,-.84),(-.06,-.91,.04,-.88,.10,-.82),
           (.02,-.77,-.04,-.72,-.10,-.67),(-.12,-.61,-.10,-.54,-.10,-.49),
           (-.16,-.53,-.18,-.58,-.21,-.63),(-.29,-.66,-.33,-.58,-.37,-.54)],
          '#9a746d',None)
    patch([(-.34,-.60),(-.29,-.67,-.23,-.62,-.20,-.55),(-.16,-.46,-.13,-.40,-.09,-.36),
           (-.03,-.40,.04,-.48,.13,-.50),(.06,-.38,-.07,-.22,-.22,-.14),
           (-.18,-.29,-.19,-.43,-.23,-.51),(-.30,-.54,-.34,-.50,-.37,-.45)],
          '#49373d',None)
    patch([(-.25,-.13),(-.13,-.29,.09,-.35,.25,-.42),
           (.27,-.34,.32,-.25,.35,-.20),(.23,-.20,.08,-.15,-.05,-.07),
           (-.11,-.03,-.19,.00,-.29,.03)],'#4c393d')
    patch([(-.44,.15),(-.43,.09,-.35,.03,-.25,.01),(-.08,-.02,.09,-.02,.26,.03),
           (.39,.03,.52,.07,.59,.15),(.56,.25,.41,.32,.24,.31),
           (.06,.29,-.08,.20,-.20,.18),(-.31,.18,-.40,.19,-.44,.15)],'#795a57')
    patch([(-.41,.14),(-.28,.12,-.14,.16,-.02,.21),(.16,.29,.40,.32,.55,.17)],
          None,'#b28b79',2.1)

def headgear(head, style, direction, spectral_hat=False, include_head=True):
    w,h=head.size
    if style=='hat':
        pad=round(w*.19)
        rise=round(w*.43)
        full_width=w+2*pad
        bounds=(0,0,full_width,h+rise)
        view={1:'side',2:'back'}.get(direction,'front')
        slope={'side':.045,'front':-.025,'back':.015}[view]
        y=rise+h*.235
        crown_row=head.getchannel('A').crop((0,round(h*.19),w,round(h*.23))).getbbox()
        width=w*1.23
        mid=np.clip(pad+(crown_row[0]+crown_row[2])/2,width*.53,full_width-width*(.61 if view=='side' else .53))

        def finish_hat(layer):
            textured=cloth_texture(layer.result())
            if not spectral_hat:
                return textured
            shaded=ImageOps.colorize(ImageOps.grayscale(textured),'#221b2e','#e4d9ef',mid='#85758f').convert('RGBA')
            shaded.putalpha(textured.getchannel('A'))
            return shaded

        lower=Art(bounds)
        if view=='front':
            floppy_hat(lower,mid,y,width,rise*1.15,slope,view,underside=True)
        elif view=='side':
            underside=[(-.44,.14),(-.31,.03,-.15,-.04,0,-.02),
                       (.22,-.01,.48,.03,.59,.15),(.57,.30,.42,.45,.24,.43),
                       (.06,.41,-.23,.31,-.44,.14)]
            lower.path([tuple(v for u,k in zip(node[::2],node[1::2])
                              for v in (mid+u*width,y+k*rise+u*width*slope))
                        for node in underside],'#3f3035',width=2.3)
        art=finish_hat(lower)
        # The crown and the rear half of the brim occlude the top hair.
        # Let the fringe overlap the opening, with a soft shadow on the hair.
        yy,xx=np.ogrid[:h,:w]
        dx=xx+pad-mid
        if view=='front':
            pixels=np.array(head)
            brim=y-rise+dx*slope
            underside_alpha=np.asarray(art.getchannel('A'))[rise:rise+h,pad:pad+w]/255
            shade=underside_alpha*np.clip((brim+.43*rise-yy)/(.44*rise),0,1)*.28
            pixels[:,:,:3]=np.rint(pixels[:,:,:3]*(1-shade[:,:,None]*np.array((1,1,.85))))
            pixels[:,:,3]=pixels[:,:,3]*np.clip(yy-(brim-.14*rise),0,1)
            head=Image.fromarray(pixels)
        else:
            cutoff=y-rise+dx*slope+.055*rise
            head=head.copy()
            alpha=np.asarray(head.getchannel('A'))*np.clip(yy-cutoff,0,1)
            head.putalpha(Image.fromarray(alpha.astype(np.uint8)))
        if include_head:
            art.alpha_composite(head,(pad,rise))
        upper=Art(bounds)
        floppy_hat(upper,mid,y,width,rise*1.15,slope,view)
        art.alpha_composite(finish_hat(upper))
        return art,(-pad,-rise,pad,0)
    out=head.copy() if include_head else Image.new('RGBA',head.size)
    d=ImageDraw.Draw(out)
    stroke=max(2,round(w*.010))
    y=round(h*.64)
    if direction==1:
        x=round(w*.79)
        d.rounded_rectangle((x-w*.087,y-h*.068,x+w*.085,y+h*.105),radius=w*.035,outline=INK,width=stroke)
        d.line([(x-w*.09,y-h*.028),(x-w*.26,y-h*.055)],fill=INK,width=stroke)
    elif direction!=2:
        for x in (.284,.548):
            d.rounded_rectangle((w*x,y-h*.065,w*(x+.18),y+h*.115),
                                radius=w*.037,outline=INK,width=stroke)
            d.line([(w*(x+.025),y-h*.043),(w*(x+.074),y-h*.043)],fill='#bba9af',width=1)
        d.arc((w*.46,y-h*.024,w*.55,y+h*.035),190,350,fill=INK,width=stroke)
    return out,(0,0,0,0)


def equipment_icon(style):
    art=Art((0,0,124,110))
    if style=='winter':
        art.path([(41,14),(53,11),(61,23),(72,11),(83,15),(101,29),(118,77),
                  (97,89),(87,67),(90,100),(34,100),(37,68),(27,88),(6,77),(23,29)],BROWN,width=3.2)
        art.path([(39,18),(61,40),(83,18),(72,11),(61,24),(53,11)],BLUE)
        art.path([(61,40),(62,93)],None,INK,2.8)
        art.path([(39,80),(48,83)],None,'#986d62',2.7)
        art.path([(74,83),(84,80)],None,'#986d62',2.7)
        for y in (49,61,73):
            art.dot(66,y,2,'#c79f80')
    elif style=='cloak':
        art.path([(35,14),(52,17),(62,32),(79,16),(90,12),(86,25),
                  (95,44,100,72,116,96),(100,104,82,100,66,104),
                  (50,106,23,105,8,96),(23,79,29,48,38,27)],CAPE,width=3)
        art.path([(35,14),(52,17),(62,32),(48,31)],LINING)
        art.path([(90,12),(79,16),(62,32),(75,31)],LINING)
        bow(art,62,36,.88,'#927068','#bd9483')
        art.path([(62,47),(58,63,67,84,63,100)],None,'#211d28',2.1)
    elif style=='hat':
        floppy_hat(art,58,75,106,73)
    else:
        d=art.draw
        for x in (10,70):
            d.rounded_rectangle((art.point((x,37)),art.point((x+44,69))),radius=31,
                                fill='#c3cedb70',outline=INK,width=11)
        art.path([(54,48),(58,42,66,42,70,48)],None,INK,3.5)
    return art.result()


def star_staff(x=0, y=0, turn=0, tucked_grip=False):
    # The grip sits at the swap symbol's origin so the hand stays on the wrap.
    art=Art((x-105,y-132,x+151,y+112) if tucked_grip else (x-85,y-132,x+85,y+112))
    rotation=np.deg2rad(turn)
    cos,sin=np.cos(rotation),np.sin(rotation)

    grip_angle=np.deg2rad(16)

    def shape(nodes, fill, stroke=INK, width=2, grip=False):
        c,s=(np.cos(grip_angle),np.sin(grip_angle)) if grip else (cos,sin)
        transformed=[]
        for node in nodes:
            points=[]
            for u,v in zip(node[::2],node[1::2]):
                if tucked_grip and not grip:
                    # Extend only the shaft between the wrap and the star.
                    v-=22*min(1,max(0,(-v-22)/43))
                points.extend((x+c*u-s*v,y+s*u+c*v))
            transformed.append(tuple(points))
        art.path(transformed,fill,stroke,width)

    shape([(-6,-81),(3,-82),(5,-36,3,15,4,89),
           (4,97,-3,99,-6,93),(-10,58,-8,-11,-6,-81)],'#573541')
    shape([(-3,-77),(-2,-19,-5,50,-3,89)],None,'#aa7480',1.8)
    shape([(-8,-22),(4,-22),(5,15),(-8,15)],'#39303b')
    for band in range(-19,15,7):
        shape([(-7,band),(4,band+4)],None,'#8b6575',1.35)
    shape([(-7,-83),(6,-83),(9,-69),(-9,-69)],'#ba8849')
    star=[(-1,-126),(9,-106),(32,-103),(16,-88),(20,-65),
          (0,-77),(-21,-66),(-17,-89),(-33,-103),(-10,-107)]
    shape(star,'#efbe62','#553628',2.65)
    shape([(-1,-122),(-1,-97),(-28,-102),(-9,-106)],'#fff0a6',None)
    shape([(-1,-97),(28,-102),(14,-89),(17,-70),(0,-80)],'#cb8f47',None)
    shape([(-1,-97),(-16,-88),(-19,-70),(0,-80)],'#f7cc76',None)
    if tucked_grip:
        # Keep the exposed forearm aligned when the staff tilts around the grip.
        # The cloak and shoulder sit in front of the inner end of this piece.
        shape([(-37,-3),(-25,-5,-17,-6,-9,-8),(-4,-9,0,-8,1,-4),
               (5,-3,7,2,4,5),(7,7,5,11,2,12),(-1,15,-8,15,-14,11),
               (-21,11,-27,13,-34,14)],'#e5b89a',width=2.4,grip=True)
        shape([(-39,-4),(-34,-6,-28,-6,-23,-6),(-24,0,-22,8,-21,12),
               (-28,13,-32,15,-37,15)],BLUE,width=1.8,grip=True)
        shape([(-28,-5),(-29,0,-28,8,-26,12)],None,RIBBON,2.0,grip=True)
        shape([(-12,7),(-9,9,-3,11,2,10)],None,'#935f56',1.45,grip=True)
    return art.result(),art.bounds


def electric_guitar(x=0, y=0, turn=0):
    art=Art((x-104,y-108,x+104,y+108))
    angle=np.deg2rad(turn)
    cos,sin=np.cos(angle),np.sin(angle)

    def shape(nodes,fill,stroke=INK,width=1.7):
        transformed=[]
        for node in nodes:
            points=[]
            for u,v in zip(node[::2],node[1::2]):
                points.extend((x+cos*u-sin*v,y+sin*u+cos*v))
            transformed.append(tuple(points))
        art.path(transformed,fill,stroke,width)

    # Cream double-cut body, dark pickguard and a six-string neck.
    shape([(-8,-2),(-19,-9,-27,-10,-27,-2),(-26,8,-17,9,-19,16),
           (-21,23,-35,24,-34,40),(-34,57,-19,66,-1,65),
           (17,65,33,56,32,40),(32,26,17,24,19,15),
           (20,7,26,4,24,-4),(21,-10,13,-7,7,-1)],'#e6d3af',width=2.5)
    shape([(-27,43),(-24,54,-12,59,-1,59),(14,60,24,52,26,44)],
          None,'#ab896e',2.3)
    shape([(7,1),(18,4,13,13,21,20),(26,23,28,29,24,39),
           (22,46,13,49,3,46),(-3,38,-1,21,0,10)],'#37333d')
    shape([(-6,19),(-5,-65),(5,-65),(7,19)],'#513c35')
    shape([(-6,-62),(-10,-69),(-10,-89),(7,-94),(11,-86),(7,-63)],'#725144',width=2.1)
    for fret in (-59,-51,-43,-35,-28,-21,-15,-9,-4,1,7,13):
        shape([(-5,fret),(5,fret)],None,'#aa9680',1)
    for peg in (-86,-79,-72):
        for side in (-1,1):
            shape([(side*7,peg),(side*13,peg-1),(side*13,peg+3),(side*7,peg+3)],
                  '#c6b4a1',width=1)
    for pickup in (21,33):
        shape([(-10,pickup-3),(10,pickup-3),(10,pickup+3),(-10,pickup+3)],
              '#b9ada4',width=1.4)
    shape([(-10,43),(10,43),(10,47),(-10,47)],'#baa68d',width=1.3)
    for string in (-4,-2.4,-.8,.8,2.4,4):
        shape([(string*.65,-85),(string,44)],None,'#c7b7a0',.65)
    for cx,cy in ((17,46),(21,39),(11,53)):
        shape([(cx-2,cy),(cx,cy-2),(cx+2,cy),(cx,cy+2)],'#c9a675',width=1)
    image=art.result()
    crop=image.getbbox()
    return image.crop(crop),tuple(edge+art.bounds[i%2] for i,edge in enumerate(crop))


def guitar_hand(fretting):
    """Draw the wrist and finger contact in the guitar's local coordinates."""
    art=Art((-12,-12,13,17))
    skin='#ecc5a3'
    if fretting:
        art.path([(-2,11),(3,12,7,12,8,9),(8,5,7,1,4,-1),
                  (4,-4,1,-8,-2,-7),(-4,-8,-6,-6,-4,-4),
                  (-8,-4,-9,-1,-6,1),(-9,2,-8,5,-4,6),
                  (-3,8,-3,10,-2,11)],skin,width=1.45)
        art.path([(-6,1),(-4,2,-2,2,0,0)],None,'#996b60',1.05)
        art.path([(-4,-4),(-2,-3,0,-2,1,-1)],None,'#996b60',1.05)
        art.path([(4,-1),(7,1,6,4,5,5)],None,'#996b60',1.05)
    else:
        art.path([(-7,9),(-7,5,-6,1,-4,0),(-4,-3,-2,-6,0,-5),
                  (2,-5,3,-4,3,-2),(6,-3,7,0,5,2),
                  (4,3,3,3,1,4),(3,6,0,10,-2,11),
                  (-4,12,-7,12,-7,9)],skin,width=1.45)
        art.path([(-1,6),(1,5,2,2,2,1)],None,'#986c60',1.05)
        art.path([(0,-2),(2,-2,3,-1,3,0)],None,'#986c60',1.05)
    return art.result(),art.bounds


def flower_tea():
    art=Art((-86,-147,93,10))
    art.path([(-69,-15),(-50,-27,48,-26,68,-14),(63,1,-59,4,-69,-15)],'#c6a082',width=3.1)
    art.path([(-56,-14),(-36,-9,34,-8,56,-14)],None,'#e7c9a0',2.5)
    art.path([(43,-69),(77,-88,91,-62,79,-43),(70,-28,55,-27,43,-38),
              (49,-47),(58,-38,69,-45,70,-54),(71,-66,61,-65,46,-57)],'#d8b58e',width=3.3)
    art.path([(-58,-76),(48,-75),(55,-42,39,-22,11,-19),
              (-21,-12,-48,-29,-54,-51),(-56,-60,-59,-69,-58,-76)],'#ebd1aa',width=3.5)
    art.path([(-53,-59),(-48,-40,-27,-20,6,-22),(-12,-18,-33,-23,-44,-34),
              (-49,-40,-53,-51,-53,-59)],'#b68e71',None)
    art.path([(-56,-76),(-52,-96,40,-96,50,-77),(49,-60,-55,-57,-56,-76)],'#694636',width=3.6)
    art.path([(-49,-76),(-33,-86,30,-87,43,-77),(31,-69,-35,-66,-49,-76)],'#ae624b',None)
    art.path([(-26,-77),(-13,-72,6,-73,19,-78)],None,'#d99b60',1.75)
    art.path([(-5,-48),(-12,-51,-16,-43,-8,-39),(-4,-38,-1,-41,-4,-45),
              (2,-50,10,-48,9,-42),(6,-38,1,-38,-4,-36)],'#9b655c','#82524e',1.3)
    art.path([(-7,-36),(-3,-35,1,-31,3,-30)],None,'#815a51',1.55)
    for x,y in ((-22,-111),(4,-118),(25,-108)):
        art.path([(x,y),(x-11,y-11,x+10,y-16,x+2,y-25)],None,'#b9a592',2.8)
    return art.result(),art.bounds


def snowflake(art,x,y,radius,ink):
    center=np.array((x,y))
    for angle in np.arange(6)*np.pi/3:
        direction=np.array((np.cos(angle),np.sin(angle)))
        cross=np.array((-direction[1],direction[0]))
        art.path([tuple(center),tuple(center+direction*radius)],None,ink,2.1)
        for scale in (.55,.78):
            tip=center+direction*radius*scale
            art.path([tuple(tip-direction*radius*.17+cross*radius*.17),tuple(tip),
                      tuple(tip-direction*radius*.17-cross*radius*.17)],None,ink,1.5)


def disappearance_book(opened=False):
    if opened:
        art=Art((0,0,185,83))
        art.path([(6,16),(32,9,68,17,91,22),(117,17,148,8,178,16),(180,69),
                  (148,66,119,70,92,76),(62,70,32,66,6,70)],'#593a3e',width=3)
        art.path([(9,12),(34,6,67,13,91,18),(116,12,148,6,176,12),(176,63),
                  (144,59,118,65,92,71),(68,65,33,61,9,64)],'#ebd2a4',width=2)
        art.path([(91,18),(93,38,92,57,92,70)],None,'#a68167',2)
        for row in (27,35,43,51):
            art.path([(23,row),(41,row-1,61,row+2,76,row+6)],None,'#ae9275',1.35)
        snowflake(art,135,39,13,'#ad7669')
    else:
        art=Art((0,0,138,153))
        art.path([(27,17),(112,8),(123,19),(105,124),(16,140),(15,130)],'#5a363b',width=3.8)
        art.path([(24,23),(116,14),(119,24),(101,122),(18,135)],'#e3c498',width=2.5)
        art.path([(24,12),(113,5),(117,13),(99,116),(14,131),(9,122)],'#69464b',width=4)
        art.path([(24,19),(106,11),(91,108),(18,120)],None,'#b58270',2)
        art.path([(25,14),(13,122)],None,'#3f2a32',3.6)
        art.path([(47,123),(51,140),(44,136),(40,142),(40,124)],'#8a3f51',width=1.5)
        snowflake(art,63,63,25,'#edc68e')
        for x,y in ((34,26),(96,21),(25,107),(86,99)):
            art.dot(x,y,1.7,'#c69374')
    image=art.result()
    return image.crop(image.getbbox())


def bookmark(returning=False):
    art=Art((0,0,100,125))
    border, paper, ink, cord = (
        ('#57496c','#9b8cbd','#f1d399','#c8a169') if returning else
        ('#bc826b','#e1bd8f','#946052','#813b4f')
    )
    art.path([(55,12),(79,27),(38,108),(30,94),(14,96)],border,width=2.6)
    art.path([(59,20),(72,29),(37,99),(33,88),(22,89)],paper,width=1.4)
    snowflake(art,49,55,10,ink)
    art.path([(61,20),(67,8,81,9,87,16),(93,25,85,29,77,28)],None,cord,2.7)
    art.dot(61,21,2.3,'#56313b')
    image=art.result()
    return image.crop(image.getbbox())


def literature_bookcase():
    art = Art((-101,-211,100,9))
    art.path([(-82,-184),(61,-181),(85,-192),(86,-17),(62,-3),(-83,-3)],'#4c3434',width=4)
    art.path([(59,-177),(85,-190),(85,-17),(61,-5)],'#6f4940',width=3)
    art.path([(-74,-172),(52,-171),(52,-18),(-74,-17)],'#352832',width=3)
    art.path([(-89,-190),(67,-190),(92,-201),(-64,-201)],'#b48360',width=3)
    art.path([(-89,-190),(67,-190),(67,-180),(-89,-179)],'#936447',width=3)
    art.path([(67,-190),(92,-201),(91,-191),(67,-180)],'#755047',width=3)

    rows = (
        (-126, ((-64,14,29,'#90625d'),(-49,16,32,'#7d8195'),(-31,15,24,'#a47d59'),
                (-13,14,31,'#575c79'),(4,18,29,'#88718b'),(24,19,26,'#ad955f'))),
        (-77, ((-65,18,30,'#777f70'),(-46,14,26,'#a5855a'),(-26,15,33,'#79637d'),
               (-10,18,28,'#925e57'),(9,14,23,'#687888'),(26,18,32,'#947860'))),
        (-23, ((-65,16,32,'#6b6d96'),(-47,19,27,'#936c60'),(-26,19,31,'#8f875d'),
               (-5,15,25,'#7e688e'),(13,14,31,'#694e64'),(30,15,22,'#8b6752'))),
    )
    for base, books in rows:
        for x, width, height, colour in books:
            top = base-height
            art.path([(x,base),(x,top),(x+width,top-1),(x+width,base)],colour,width=1.65)
            art.path([(x+3,top+6),(x+width-3,top+6)],None,'#d6af80',1.3)
            art.path([(x+3,base-5),(x+width-3,base-5)],None,'#4d3c43',1.3)
        art.path([(-80,base),(55,base-1),(55,base+6),(-80,base+7)],'#966644',width=2.4)

    for x in (-82, 51):
        art.path([(x,-177),(x+11,-179),(x+10,-8),(x,-3)],'#8c5c46',width=2.7)
        art.path([(x+4,-169),(x+4,-21)],None,'#bd8a62',1.55)
    art.path([(-27,-89),(3,-89),(3,-72),(-27,-72)],'#594765',width=2.3)
    snowflake(art,-12,-80.5,6,'#e0b277')
    art.path([(-83,-12),(62,-13),(61,0),(-83,0)],'#694537',width=3)
    return art.result(), art.bounds


def chest_book(frame):
    art=Art((-43,-31,44,32))
    if frame==0:
        cover=disappearance_book().resize((52,57),Image.Resampling.LANCZOS)
        art.image.alpha_composite(cover.resize((156,171),Image.Resampling.LANCZOS),
                                  (16*art.scale,2*art.scale))
    else:
        width=29 if frame==1 else 39
        art.path([(-width,-19),(-width+10,-24,-11,-13,0,-7),
                  (11,-13,width-10,-24,width,-19),(width-4,19),
                  (width-16,16,8,21,0,26),(-8,21,-width+16,16,-width+4,19)],
                 '#69464b',width=2.25)
        art.path([(-width+2,-23),(-width+16,-26,-9,-19,0,-9),
                  (10,-19,width-16,-26,width-2,-23),(width-2,-10),
                  (width-17,-15,10,-7,0,0),(-10,-7,-width+17,-15,-width+2,-10)],
                 '#ead1a1',width=1.7)
        art.path([(0,-8),(0,7,1,16,0,25)],None,'#352630',1.55)
        snowflake(art,width*.48,9,9 if frame!=1 else 6,'#dbb582')
        if frame==3:
            art.path([(0,-5),(9,-14,12,-26,18,-28),(24,-23,30,-20,31,-16),
                      (19,-15,8,-5,0,-5)],'#f5dfb5',width=1.3)
            art.path([(13,-14),(17,-19,21,-21,24,-20)],None,'#b59378',1)
    return art.result(),art.bounds


def reading_hand():
    art=Art((-11,-11,12,12))
    art.path([(-8,-5),(-6,-8,-3,-8,-1,-6),(-1,-8,3,-8,3,-5),
              (4,-4,7,-4,7,-1),(9,3,7,7,3,8),
              (-3,9,-7,8,-8,4)],'#ecc5a3',width=1.45)
    art.path([(-2,-6),(0,-4,2,-3,3,-3)],None,'#9f7064',1)
    art.path([(2,-3),(2,-1,5,0,6,0)],None,'#9f7064',1)
    return art.result(),art.bounds
