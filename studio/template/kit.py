import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler, noise
R=math.radians; HERE=os.path.dirname(os.path.abspath(__file__))
def reset():
    bpy.ops.wm.read_homefile(use_empty=True)
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
IMG={}
def img(n):
    if n not in IMG: IMG[n]=bpy.data.images.load(f"{HERE}/tex/{n}.png")
    return IMG[n]
_M={}
def mat(col=None,rough=.6,emit=0,tex=None,quilt=False,metal=0,name=None,box=None,emit_light=False):
    key=(col,rough,emit,tex,quilt,metal,name,box)
    if key in _M: return _M[key]
    m=bpy.data.materials.new(name or 'm'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=.35
    if col: b.inputs['Base Color'].default_value=lin(col)
    L=nt.links.new
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(tex); L(t.outputs[0],b.inputs['Base Color'])
        if box:
            tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(box,)*3; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0])
        if emit: L(t.outputs[0],b.inputs['Emission Color'])
    if quilt:
        tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.95,.95,.95)
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img('quilt'); t.image.colorspace_settings.name='Non-Color'; t.projection='BOX'; t.projection_blend=.05
        L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0])
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=tuple(x*.35 for x in lin(col)[:3])+(1,); mx.inputs[7].default_value=lin(col); L(t.outputs[0],mx.inputs[0]); L(mx.outputs[2],b.inputs['Base Color'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.12; L(t.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    if emit:
        b.inputs['Emission Strength'].default_value=emit
        if col and not tex: b.inputs['Emission Color'].default_value=lin(col)
        if not emit_light: m.cycles.emission_sampling='NONE'
    _M[key]=m; return m
def obj(name,me,mats,parent=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): 
        if len(me.materials)<len(mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    o.parent=parent; o.location=loc; o.rotation_euler=rot; return o
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o.parent=parent; o.location=loc; return o
def addbox(bm,size,loc=(0,0,0),rot=None,mi=0,bev=0):
    r=bmesh.ops.create_cube(bm,size=1); v=r['verts']; M=Matrix.Translation(loc)@(Euler(rot).to_matrix().to_4x4() if rot else Matrix())@Matrix.Diagonal((*size,1))
    bmesh.ops.transform(bm,matrix=M,verts=v); fs={f for x in v for f in x.link_faces}
    for f in fs: f.material_index=mi
    if bev:
        es={e for f in fs for e in f.edges}; q=bmesh.ops.bevel(bm,geom=list(es),offset=bev,segments=3,profile=.5,affect='EDGES')
        for f in q['faces']: f.material_index=mi; f.smooth=True
    return v
def addsph(bm,r,loc,sc=(1,1,1),mi=0,u=20,v=12):
    q=bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r); vs=q['verts']
    bmesh.ops.transform(bm,matrix=Matrix.Translation(loc)@Matrix.Diagonal((*sc,1)),verts=vs)
    for f in {f for x in vs for f in x.link_faces}: f.material_index=mi; f.smooth=True
    return vs
def addcyl(bm,r1,r2,h,loc,mi=0,seg=20,rot=None):
    q=bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=h); vs=q['verts']
    bmesh.ops.transform(bm,matrix=Matrix.Translation(loc)@(Euler(rot).to_matrix().to_4x4() if rot else Matrix()),verts=vs)
    for f in {f for x in vs for f in x.link_faces}: f.material_index=mi; f.smooth=len(f.verts)==4
    return vs
def mesh(bm,name='me'):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me
def box(name,size,loc,m,parent=None,bev=.07,off=(0,0,0)):
    bm=bmesh.new(); addbox(bm,size,off,bev=bev); return obj(name,mesh(bm),m,parent,loc)
def plane(name,w,h,m,parent,loc,rot=(R(90),0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    return obj(name,me,m,parent,loc,rot)
# ---------------------------------------------------------------- numbers
FONT={}
def font(n='LilitaOne'):
    if n not in FONT: FONT[n]=bpy.data.fonts.load(f"{HERE}/fonts/{n}.ttf")
    return FONT[n]
def text3d(name,body,size,m,ext=.06,bev=.02,offset=0,parent=None,loc=(0,0,0)):
    c=bpy.data.curves.new(name,'FONT'); c.body=body; c.font=font(); c.size=size; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=2; c.offset=offset; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(m)
    o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); o.parent=parent; o.location=loc; return o
class Num:
    """glowing word-counter that always faces the camera"""
    def __init__(s,size=1.15):
        s.root=empty('num'); s.mat=mat('#ffc21f',emit=1.0,name=f'num{id(s)}'); s.front=text3d('nf','10',size,s.mat,.07,.02,0,s.root,(0,0,.06)); s.back=text3d('nb','10',size,mat('#1a1008',rough=.9),.03,.055*size+.0,.0,s.root,(0,0,-.10)); s.val=None; s.col=None
    def set(s,val,pos,cam,scale=1,col=None,tilt=0):
        body=f"{val:,}" if isinstance(val,int) else val
        if body!=s.val: s.front.data.body=body; s.back.data.body=body; s.val=body
        col=col or ('#ff2a1c' if val==0 else '#ffc21f')
        if col!=s.col:
            b=s.mat.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col); b.inputs['Emission Color'].default_value=lin(col); s.col=col
        s.root.location=pos; s.root.scale=(max(scale,.001),)*3; s.root.rotation_euler=(cam.matrix_world.to_quaternion().to_matrix()@Matrix.Rotation(tilt,3,'Z')).to_euler()
        show(s.root,True)
def kids(o):
    yield o
    for c in o.children: yield from kids(c)
def show(o,v):
    for k in kids(o):
        if 'faceof' in k: continue
        if k.hide_render==v: k.hide_render=not v
# ---------------------------------------------------------------- people
SK={"hero":"#f3c79c","girl":"#f6cfa8","uncle":"#e6b487","grandma":"#f4d0ae","grandpa":"#e9bb90","v1":"#eec096","v2":"#dfab7e"}
class Char:
    H=4.05
    def __init__(s,who,jacket,pants,clasp='#f4f0e4',scale=1.0,hair='#17120f'):
        s.who=who; s.scale=scale; s.num=Num(); s.visible=True
        sk=mat(SK[who],rough=.62); J=mat(jacket,rough=.7,quilt=True); P=mat(pants,rough=.8); C=mat(clasp,rough=.4); K=mat('#17120f',rough=.5); HR=mat(hair,rough=.55); W=mat('#f2efe8',rough=.7)
        s.root=empty(who); s.hip=empty('hip',s.root,(0,0,2.0)); s.body=empty('body',s.hip)
        box('torso',(2,1.02,2),(0,0,1),J,s.body); box('hem',(2.06,1.08,.16),(0,0,.1),mat(jacket,rough=.8),s.body,.05); box('collar',(1.0,.84,.24),(0,0,2.08),mat(jacket,rough=.8),s.body,.06)
        bm=bmesh.new()
        for i in range(4):
            z=.45+i*.42; addbox(bm,(.62,.07,.075),(0,-.535,z),bev=.02); [addsph(bm,.085,(x,-.55,z)) for x in (-.33,0,.33)]
        obj('clasp',mesh(bm),C,s.body)
        s.arm={}; s.leg={}
        for sd,x in (('L',1),('R',-1)):
            a=empty('arm'+sd,s.body,(x*1.5,0,1.72)); box('sl',(.98,.98,1.5),(0,0,-.48),J,a); box('cuff',(1.03,1.03,.16),(0,0,-1.2),W,a,.04); box('hand',(.86,.86,.5),(0,0,-1.5),sk,a,.09); s.arm[sd]=a
            l=empty('leg'+sd,s.root,(x*.51,0,2.0)); box('lg',(.97,.97,1.62),(0,0,-.84),P,l); box('shoe',(1.0,1.16,.38),(0,-.08,-1.81),K,l,.07); s.leg[sd]=l
        s.head=empty('head',s.body,(0,0,2.16)); box('hd',(1.5,1.3,1.34),(0,0,.69),sk,s.head,.13)
        s.faces={}
        for fn in os.listdir(f'{HERE}/tex'):
            if fn.startswith(f'face_{who}_'):
                ex=fn[len(f'face_{who}_'):-4]; p=plane('f_'+ex,1.2,1.2*456/512,mat(tex=fn[:-4],rough=.62),s.head,(0,-.6512,.68)); p['faceof']=1; p.visible_shadow=False; p.hide_render=True; s.faces[ex]=p
        s.cur=None; bm=bmesh.new()
        if who=='hero':
            O=mat('#f08a1d',rough=.75); addbox(bm,(1.66,1.5,.62),(0,.02,1.42),mi=1,bev=.1); addbox(bm,(1.62,.34,.9),(0,.62,.95),mi=1,bev=.08)
            for x in (-1,1):
                addbox(bm,(.2,.9,.72),(x*.78,.28,.92),mi=1,bev=.07); addbox(bm,(.42,.26,.42),(x*.56,0,1.88),mi=1,bev=.09); addbox(bm,(.24,.1,.24),(x*.56,-.11,1.88),mi=2,bev=.04); addbox(bm,(.13,.2,.46),(x*.74,-.56,.98),mi=0,bev=.04)
            for i,x in enumerate((-.56,-.28,0,.28,.56)): addbox(bm,(.29,.16,.2+.06*(i%2)),(x,-.67,1.1),(0,R((-8,6,-4,7,-6)[i]),0),mi=0,bev=.05)
            obj('hat',mesh(bm),[HR,O,mat('#fbe3c2')],s.head); plane('wang',1.4,.41,mat(tex='hat',rough=.75),s.head,(0,-.7312,1.42)).visible_shadow=False
        elif who in('girl','v1'):
            addbox(bm,(1.62,1.42,.34),(0,.03,1.32),bev=.1); addbox(bm,(1.6,.3,1.1),(0,.58,.85),bev=.08)
            for x in (-1,1): addbox(bm,(.16,.8,.8),(x*.77,.22,.95),bev=.05); addbox(bm,(.5,.16,.22),(x*.4,-.66,1.2),(0,R(x*12),0),bev=.05); addsph(bm,.44,(x*.66,.05,1.78)); addsph(bm,.1,(x*.66,-.02,2.2),mi=1); addcyl(bm,.3,.3,.12,(x*.62,.05,1.48),mi=2)
            obj('hair',mesh(bm),[HR,mat('#f7c948',rough=.3),mat('#e0241f')],s.head)
        elif who in('uncle','v2'):
            if who=='v2': addbox(bm,(1.62,1.42,.36),(0,.03,1.36),bev=.1)
            else: addbox(bm,(1.6,1.4,.2),(0,.02,1.27),bev=.06)
            addbox(bm,(1.6,.3,.8),(0,.58,.92),bev=.08)
            for x in (-1,1): addbox(bm,(.14,.75,.45),(x*.77,.25,1.05),bev=.05)
            if who=='uncle': addcyl(bm,1.2,1.2,.11,(0,0,1.42),mi=1,seg=40); addcyl(bm,.86,.78,.5,(0,0,1.7),mi=1,seg=36); addcyl(bm,.885,.87,.13,(0,0,1.54),mi=2,seg=36)
            obj('hair',mesh(bm),[HR,mat('#2c3846',rough=.8),mat('#b5231d',rough=.7)],s.head)
        elif who=='grandma':
            addbox(bm,(1.66,1.46,.36),(0,.03,1.36),bev=.13); addbox(bm,(1.6,.3,.9),(0,.58,.95),bev=.1); addbox(bm,(.8,.8,.55),(0,.1,1.78),bev=.18)
            for x in (-1,1): addbox(bm,(.16,.8,.6),(x*.77,.22,1.05),bev=.06)
            obj('hair',mesh(bm),[mat('#e9ecee',rough=.8)],s.head)
        elif who=='grandpa':
            addbox(bm,(1.6,1.4,.24),(0,.05,1.34),bev=.1)
            for x in (-1,1): addbox(bm,(.16,.8,.5),(x*.77,.25,1.0),bev=.06); addbox(bm,(.42,.12,.14),(x*.36,-.7,1.02),(0,R(x*-8),0),bev=.04)
            o=obj('hair',mesh(bm),[mat('#e9ecee',rough=.8)],s.head); bm=bmesh.new(); addbox(bm,(1.0,.3,.85),(0,-.74,-.12),bev=.1); addbox(bm,(.6,.26,.5),(0,-.74,-.62),bev=.1); obj('beard',mesh(bm),[mat('#c8201c',rough=.85)],s.head)
        s.expr('smile')
    def expr(s,e):
        if s.cur!=e:
            for k,p in s.faces.items(): p.hide_render=(k!=e) or not s.visible
            s.cur=e
    def vis(s,v):
        s.visible=v; show(s.root,v); s.num.root and show(s.num.root,False)
        for k,p in s.faces.items(): p.hide_render=(k!=s.cur) or not v
    def pose(s,x=0,y=0,z=0,ry=0,lean=0,side=0,aL=(0,0),aR=(0,0),lL=0,lR=0,head=(0,0,0),sq=1.0,crouch=0,pitch=0):
        """angles in degrees. aL/aR=(forward raise, sideways raise). ry turns the body (0 faces camera)."""
        s.root.location=(x,y,z-crouch); s.root.rotation_euler=(R(pitch),R(side),R(ry)); s.root.scale=(s.scale/math.sqrt(sq),s.scale/math.sqrt(sq),s.scale*sq)
        s.body.rotation_euler=(R(lean),0,0)
        s.arm['L'].rotation_euler=(R(-aL[0]),R(-aL[1]),R(-aL[2] if len(aL)>2 else 0)); s.arm['R'].rotation_euler=(R(-aR[0]),R(aR[1]),R(aR[2] if len(aR)>2 else 0))
        s.leg['L'].rotation_euler=(R(-lL),0,0); s.leg['R'].rotation_euler=(R(-lR),0,0)
        s.head.rotation_euler=(R(head[0]),R(head[2]),R(head[1]))
    def top(s,dz=1.0):
        bpy.context.view_layer.update(); return s.head.matrix_world@Vector((0,0,(2.45 if s.who in('hero','girl','v1','grandma') else 1.95)+dz))
class Duck:
    def __init__(s):
        s.root=empty('duck'); Y=mat('#fbfaf4',rough=.75); O=mat('#ff9416',rough=.5); s.num=Num(.95); s.visible=True
        box('bd',(1.1,1.5,.95),(0,.1,1.0),Y,s.root,.16); box('tail',(.6,.5,.35),(0,.95,1.4),Y,s.root,.1); s.w=[box('wing',(.18,.95,.6),(x*.62,.15,1.05),mat('#ece9dd',rough=.8),s.root,.07) for x in(-1,1)]
        for x in(-.3,.3): box('lg',(.16,.16,.5),(x,.1,.32),O,s.root,.03); box('ft',(.42,.6,.12),(x,-.05,.07),O,s.root,.04)
        s.neck=empty('neck',s.root,(0,-.5,1.4)); box('hd',(.86,.82,.95),(0,0,.45),Y,s.neck,.14); s.bu=box('bill',(.62,.5,.15),(0,-.6,.42),O,s.neck,.05); s.bl=box('bill2',(.56,.44,.1),(0,-.57,.29),mat('#e87d08'),s.neck,.04)
        bm=bmesh.new(); 
        for x in(-1,1): addsph(bm,.12,(x*.27,-.405,.66),(1,.35,1.25)); addsph(bm,.04,(x*.27+.04,-.45,.71),mi=1)
        obj('eyes',mesh(bm),[mat('#17120f',rough=.2),mat('#ffffff',emit=.6)],s.neck); s.scarf=box('scarf',(.98,.94,.24),(0,0,.0),mat('#d81f26',rough=.8),s.neck,.07)
    def pose(s,x,y,ry=0,z=0,nod=0,turn=0,open_=0,bob=0,sc=1):
        s.root.location=(x,y,z+bob); s.root.rotation_euler=(0,0,R(ry)); s.root.scale=(sc,)*3; s.neck.rotation_euler=(R(nod),0,R(turn)); s.bl.rotation_euler=(R(open_*26),0,0); s.bl.location.z=.29-.10*open_
    def vis(s,v): s.visible=v; show(s.root,v); show(s.num.root,False)
    def top(s,dz=.8): bpy.context.view_layer.update(); return s.neck.matrix_world@Vector((0,0,.95+dz))
# ---------------------------------------------------------------- village
def house_mesh():
    bm=bmesh.new(); W,D,H=12,8,6.2 # 0 wall 1 stone 2 wood 3 red 4 tile 5 gold 6 window
    addbox(bm,(W,D,H),(0,0,H/2)); addbox(bm,(W+.3,D+.3,1.1),(0,0,.55),mi=1,bev=.06)
    for x in(-W/2,-2.0,2.0,W/2): addbox(bm,(.45,.45,H),(x,-D/2-.1,H/2),mi=2,bev=.05)
    addbox(bm,(W+.4,.4,.5),(0,-D/2-.1,H-.2),mi=2,bev=.05); addbox(bm,(3.6,.3,.5),(0,-D/2-.12,4.7),mi=2,bev=.05); addbox(bm,(4.4,1.4,.35),(0,-D/2-.7,.17),mi=1,bev=.05)
    for x in(-.88,.88):
        addbox(bm,(1.68,.2,4.1),(x,-D/2-.12,2.4),mi=3,bev=.04)
        for i in range(3):
            for j in range(4): addsph(bm,.07,(x+(i-1)*.45,-D/2-.24,3.9-j*.42),mi=5,u=8,v=6)
    for x in(-4,4):
        addbox(bm,(2.3,.24,2.0),(x,-D/2-.05,3.4),mi=2,bev=.04); addbox(bm,(1.95,.1,1.65),(x,-D/2-.16,3.4),mi=6)
        for k in range(-2,3): addbox(bm,(.07,.08,1.7),(x+k*.39,-D/2-.22,3.4),mi=2); addbox(bm,(2.0,.08,.07),(x,-D/2-.22,3.4+k*.33),mi=2)
    # curved tiled roof with upturned corners
    HW=8.0; HD=5.9; NX=224; NY=14
    def rz(x,y):
        u=min(1,abs(y)/HD); z=H+3.7*(1-u)**1.35+.12; return z+1.5*(abs(x)/HW)**6*u**2
    for sgn in(-1,1):
        g=[]
        for j in range(NY+1):
            row=[]
            for i in range(NX+1):
                x=-HW+2*HW*i/NX; y=sgn*HD*j/NY; ph=(x/.62)%1; rip=.15*math.sqrt(max(0,1-((ph-.5)/.32)**2)) if abs(ph-.5)<.32 else 0
                row.append(bm.verts.new((x,y,rz(x,y)+rip)))
            g.append(row)
        for j in range(NY):
            for i in range(NX):
                q=(g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]); f=bm.faces.new(q if sgn>0 else q[::-1]); f.material_index=4; f.smooth=True
        lo=[bm.verts.new((v.co.x,v.co.y-sgn*.05,v.co.z-.36)) for v in g[-1]]
        for i in range(NX): f=bm.faces.new((g[-1][i],g[-1][i+1],lo[i+1],lo[i])); f.material_index=4
        un=[[bm.verts.new((-HW+2*HW*i/16,sgn*HD*j/6,rz(-HW+2*HW*i/16,sgn*HD*j/6)-.36)) for i in range(17)] for j in range(7)]
        for j in range(6):
            for i in range(16): f=bm.faces.new((un[j][i],un[j][i+1],un[j+1][i+1],un[j+1][i])); f.material_index=2
    def sweep(P,w,h,ax): # continuous beam along a curve, so ridges have no gaps
        rows=[]
        for k,(p,sc) in enumerate(P):
            q=Vector(P[min(k+1,len(P)-1)][0])-Vector(P[max(k-1,0)][0]); up=q.cross(Vector(ax)).normalized(); up=up if up.z>0 else -up; p=Vector(p); A=Vector(ax)*w/2*sc; U=up*h/2*sc
            rows.append([bm.verts.new(p+c) for c in(-A-U,A-U,A+U,-A+U)])
        fs=[]
        for r0,r1 in zip(rows,rows[1:]):
            for k in range(4): fs.append(bm.faces.new((r0[k],r0[(k+1)%4],r1[(k+1)%4],r1[k])))
        fs+=[bm.faces.new(rows[0]),bm.faces.new(rows[-1][::-1])]
        for f in fs: f.material_index=4
        bmesh.ops.recalc_face_normals(bm,faces=fs)
    sweep([((x,0,H+4.05+1.15*max(0,(abs(x)/HW-.62)/.46)**2),1-.35*max(0,(abs(x)/HW-.8)/.28)) for x in [(-1.08+2.16*i/48)*HW for i in range(49)]],.56,.62,(0,1,0))
    for sx in(-1,1):
        for sy in(-1,1): sweep([((sx*(HW+.02),sy*HD*u,rz(HW,HD*min(u,1))+.14+(2.6*max(0,u-.86)**1.5*4)),1-.45*max(0,(u-.9)/.25)) for u in [1.13*i/26 for i in range(27)]],.42,.44,(1,0,0))
    for sx in(-1,1):
        gv=[bm.verts.new((sx*W/2*.999,y,z)) for y,z in((-D/2,H),(D/2,H),(0,H+3.3))]; bm.faces.new(gv).material_index=0
    return mesh(bm,'house')
class Village:
    def __init__(s,seed=3):
        rnd=random.Random(seed); s.all=[]; sc=bpy.context.scene; s.root=empty('village')
        s.win=mat('#ffb54a',emit=.6,name='win'); s.lan=mat('#ff4a1c',rough=.45,emit=.55,name='lantern')
        hm=house_mesh(); mats=[mat('#f3ece0',rough=.85),mat('#8d949c',rough=.9),mat('#5b2a1c',rough=.65),mat('#c01820',rough=.45),mat('#3b4452',rough=.5),mat('#f2c14e',rough=.3,metal=.4),s.win]
        s.houses=[]
        for x,y,r in((-11.6,11,4),(11.6,11,-4),(-17,-5,90),(17,-5,-90),(-13,29,0),(13,29,0),(-9.5,-30,180),(9.5,-30,180),(-29,16,20),(29,16,-20)):
            h=obj('house',hm,mats,s.root,(x,y,0),(0,0,R(r))); s.houses.append(h); plane('fu',1.35,1.35,mat(tex='fu',rough=.6),h,(0,-4.36,2.75),(R(90),R(45),0))
            for sx,t in((-2.42,'cL'),(2.42,'cR')): plane('cp',.62,3.6,mat(tex=t,rough=.6),h,(sx+math.copysign(.32,sx),-4.06,3.25))
        # lantern
        bm=bmesh.new(); q=addsph(bm,.95,(0,0,0),(1,1,.8),u=40,v=16)
        for v in q:
            a=math.atan2(v.co.y,v.co.x); k=1+.035*math.cos(a*10); v.co.x*=k; v.co.y*=k
        addcyl(bm,.42,.42,.2,(0,0,.76),mi=1); addcyl(bm,.42,.42,.2,(0,0,-.76),mi=1); addcyl(bm,.13,.13,.22,(0,0,-.95),mi=1); addcyl(bm,.1,.2,.75,(0,0,-1.4),mi=1); lm=mesh(bm,'lan'); LM=[s.lan,mat('#f2b632',rough=.35)]
        s.lanterns=[]
        s.lines=[]
        def line(a,b,n,sag=1.2):
            g=empty('line',s.root); s.lines.append(g)
            a,b=Vector(a),Vector(b); cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.035; sp=cu.splines.new('POLY'); sp.points.add(20)
            P=lambda t:a.lerp(b,t)-Vector((0,0,sag*4*t*(1-t)))
            for i in range(21): sp.points[i].co=(*P(i/20),1)
            o=bpy.data.objects.new('wire',cu); cu.materials.append(mat('#17120f')); sc.collection.objects.link(o); o.parent=g
            for i in range(n): p=P((i+.5)/n); o=obj('lantern',lm,LM,g,p-Vector((0,0,.78))); o.scale=(.8,)*3; s.lanterns.append(o)
        line((-11,5.6,8.6),(11,5.6,8.6),6); line((-11,22,9),(11,22,9),6)
        for x in(-7.4,7.4): s.lanterns.append(obj('lantern',lm,LM,s.root,(x,5.2,5.3)))
        # ground, snow banks, hill, mountains
        gm=mat(tex='pave',rough=.85,box=.085); me=bpy.data.meshes.new('g'); me.from_pydata([(-60,-70,0),(60,-70,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); s.ground=obj('ground',me,gm,s.root)
        SN=mat('#dfe9f8',rough=.8); bm=bmesh.new()
        for i in range(34):
            sd=rnd.choice((-1,1)); x=sd*rnd.uniform(7.6,13); y=rnd.uniform(-22,32); r=rnd.uniform(.7,1.7); addsph(bm,r,(x,y,-.12),(1.3,1.1,.5),u=18,v=10)
        obj('banks',mesh(bm),SN,s.root)
        bm=bmesh.new(); NX,NY=60,50; g=[]
        for j in range(NY+1):
            y=36+j*2.6; row=[]
            for i in range(NX+1):
                x=-75+150*i/NX; u=max(0,(y-40)/120); z=30*u**1.2+(abs(x)/75)**2*10*min(1,u*6)+noise.noise(Vector((x*.06,y*.06,0)))*2.2*min(1,max(0,(abs(x)-7)/9))*min(1,u*8)-.05; row.append(bm.verts.new((x,y,z)))
            g.append(row)
        for j in range(NY):
            for i in range(NX): f=bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i])); f.smooth=True
        s.hill=obj('hill',mesh(bm),SN,s.root)
        KM=bpy.data.materials.new('karst'); KM.use_nodes=True; nt=KM.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.9; ge=nt.nodes.new('ShaderNodeNewGeometry'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.48; rp.color_ramp.elements[0].color=lin('#8fb6b4'); rp.color_ramp.elements[1].position=.62; rp.color_ramp.elements[1].color=lin('#f2f7ff'); nt.links.new(ge.outputs['Normal'],sx.inputs[0]); nt.links.new(sx.outputs['Z'],rp.inputs[0]); nt.links.new(rp.outputs[0],b.inputs['Base Color'])
        for x,y,r,h in((-18,190,10,56),(19,205,11,66),(-62,125,13,37),(64,130,13,42),(-42,165,10,50),(46,175,11,57),(1,250,14,76),(-95,150,15,48),(98,155,16,54)):
            bm=bmesh.new(); q=addsph(bm,1,(0,0,0),u=36,v=26)
            for v in q:
                z=v.co.z; rr=(1-abs(z)**5)**.35 if abs(z)<1 else 0; a=math.atan2(v.co.y,v.co.x); n=1+.2*noise.noise(Vector((math.cos(a)*1.4+x,math.sin(a)*1.4,z*2.2))); l=math.hypot(v.co.x,v.co.y) or 1
                v.co=Vector((v.co.x/l*rr*r*n,v.co.y/l*rr*r*n,z*h))
            obj('karst',mesh(bm),KM,s.root,(x,y,0))
        # blocky plum-blossom trees
        BK=mat('#4a2c22',rough=.9); PK=[mat('#ff8fb0',rough=.7),mat('#ffc0d2',rough=.7)]; s.trees=[]
        for x,y,k in((-7.6,3,1),(8.2,-1.5,1.1),(-8.6,18,1.2),(7.9,17,1),(-9,-14,1.1),(9.5,-15,1)):
            bm=bmesh.new(); addbox(bm,(.5,.5,3.6),(0,0,1.8),bev=.08)
            for q in range(5):
                a=q*1.26+x; addbox(bm,(.28,.28,2.2),(math.cos(a)*.8,math.sin(a)*.8,3.9),(R(math.sin(a)*-38),R(math.cos(a)*38),0),bev=.05)
            for q in range(46):
                a=rnd.uniform(0,6.28); rr=rnd.uniform(.3,2.1); addbox(bm,(rnd.uniform(.35,.75),)*3,(math.cos(a)*rr,math.sin(a)*rr,rnd.uniform(3.9,6.0)-rr*.35),(rnd.random(),rnd.random(),rnd.random()),mi=rnd.choice((1,1,2)),bev=.05)
            s.trees.append(obj('tree',mesh(bm),[BK,*PK],s.root,(x,y,0))); s.trees[-1].scale=(k,)*3
        # falling snow
        me=bpy.data.meshes.new('fl'); bm=bmesh.new(); addbox(bm,(.085,.085,.085),bev=0); bm.to_mesh(me); bm.free(); fm=mat('#ffffff',emit=.35,name='flake'); s.fl=[]
        for i in range(150): s.fl.append((obj('flake',me,fm,s.root),rnd.uniform(-9,9),rnd.uniform(2.5,26),rnd.uniform(0,13),rnd.uniform(.7,1.5),rnd.uniform(0,6)))
    def snow(s,t,c=(0,0,0),amt=1.0):
        for i,(o,x,y,z,v,p) in enumerate(s.fl):
            on=i<150*amt
            if o.hide_render==on: o.hide_render=not on
            if on: o.location=(c[0]+x+math.sin(t*1.3+p)*.5,c[1]+y,(z-t*v)%13); o.rotation_euler=(t*v+p,t*.7+p,0)
# ---------------------------------------------------------------- light and camera
class Stage:
    def __init__(s):
        sc=bpy.context.scene; s.sc=sc; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; s.bg=nt.nodes['Background']
        tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); s.rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs['Z'],s.rp.inputs[0]); nt.links.new(s.rp.outputs[0],s.bg.inputs[0]); s.rp.color_ramp.elements.new(.35)
        l=bpy.data.lights.new('sun','SUN'); s.sun=bpy.data.objects.new('sun',l); sc.collection.objects.link(s.sun)
        l=bpy.data.lights.new('key','AREA'); l.shape='DISK'; l.size=6; s.key=bpy.data.objects.new('key',l); sc.collection.objects.link(s.key)
        s.pts=[]
        for i in range(3): l=bpy.data.lights.new('pt','POINT'); l.shadow_soft_size=.9; o=bpy.data.objects.new('pt',l); sc.collection.objects.link(o); s.pts.append(o)
        c=bpy.data.cameras.new('cam'); c.sensor_fit='VERTICAL'; c.sensor_height=24; c.clip_end=600; s.cam=bpy.data.objects.new('cam',c); sc.collection.objects.link(s.cam); sc.camera=s.cam
    def look(s,pos,tgt,lens=32,roll=0):
        s.cam.location=pos; q=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y'); s.cam.rotation_euler=(q.to_matrix()@Matrix.Rotation(R(roll),3,'Z')).to_euler(); s.cam.data.lens=lens; bpy.context.view_layer.update()
    def fill(s,pos,tgt,energy,size=6,col='#fff1de'):
        s.key.location=pos; s.key.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); s.key.data.energy=energy; s.key.data.size=size; s.key.data.color=lin(col)[:3]; s.key.hide_render=energy<=0
    def light(s,mode,V=None):
        P={'day':(('#d6ecff','#6db8f2','#2c7fd6'),.8,'#fff0d6',3.5,(57,0,-32),0,0,.5,.45),
           'dusk':(('#ffc58f','#f08a7a','#5b4aa0'),.62,'#ffb877',2.8,(62,0,-48),0,0,1.1,1.2),
           'morning':(('#ffe9c4','#a9d6f5','#4f9be6'),.66,'#ffe2b0',3.5,(58,0,38),0,0,.5,.45),
           'night':(('#4a64a8','#243a7c','#0b1440'),.75,'#c2d4ff',1.5,(46,0,-34),0,560,1.5,1.6)}[mode]
        e=s.rp.color_ramp.elements; e[0].position=0.0; e[1].position=.22; e[2].position=.75
        for k in range(3): e[k].color=lin(P[0][k])
        s.bg.inputs[1].default_value=P[1]; s.sun.data.color=lin(P[2])[:3]; s.sun.data.energy=P[3]; s.sun.data.angle=R(4); s.sun.rotation_euler=tuple(R(a) for a in P[4])
        s.key.data.energy=P[5]; s.key.hide_render=P[5]==0
        for o,p in zip(s.pts,((-6,3,6.5),(6,3,6.5),(0,-7,8))): o.location=p; o.data.energy=P[6]; o.data.color=lin('#ffbf86')[:3]; o.hide_render=P[6]==0
        if V: V.lan.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=P[7]; V.win.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=P[8]
def setup(samples=10,w=720,h=1280):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=0; c.transparent_max_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False; c.seed=7; c.use_light_tree=False; c.debug_use_spatial_splits=True; c.debug_use_compact_bvh=False
    sc.render.use_persistent_data=True; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.compression=10

# ================================================================ growing houses
FW,FD,FH=7.0,5.6,4.0
def _skirt(bm,ix,iy,ox,oy,z0,h,up=.8,mi=4,und=2,n=72,nv=7):
    """curved tile eave (or whole roof) on four sides with lifted corners"""
    for k in range(4):
        fr=k%2==0; a0,a1=(ix,ox) if fr else (iy,oy); b0,b1=(iy,oy) if fr else (ix,ox); sg=-1 if k in(0,3) else 1; N=n if fr else int(n*.8); g=[];u=[]
        for j in range(nv+1):
            v=j/nv; A=a0+(a1-a0)*v; B=b0+(b1-b0)*v; z=z0-h*(1-(1-v)**1.75); r=[];q=[]
            for i in range(N+1):
                sx=-1+2*i/N; e=sx*A; c=up*abs(sx)**7*v*v; ph=(sx*a1/.5)%1; rip=.10*math.sqrt(max(0,1-((ph-.5)/.33)**2)) if abs(ph-.5)<.33 else 0
                p=(e,sg*B) if fr else (sg*B,e); r.append(bm.verts.new((p[0],p[1],z+c+rip))); q.append(bm.verts.new((p[0],p[1],z+c-.24)))
            g.append(r);u.append(q)
        for j in range(nv):
            for i in range(N):
                f=bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i])); f.material_index=mi; f.smooth=True
                f=bm.faces.new((u[j][i],u[j+1][i],u[j+1][i+1],u[j][i+1])); f.material_index=und
        for i in range(N): f=bm.faces.new((g[-1][i],g[-1][i+1],u[-1][i+1],u[-1][i])); f.material_index=mi
    for sx in(-1,1):
        for sy in(-1,1):
            P=[]
            for j in range(13):
                v=j/11; w=min(v,1); P.append(Vector((sx*(ix+(ox-ix)*v),sy*(iy+(oy-iy)*v),z0-h*(1-(1-w)**1.75)+up*w*w+.12+2.2*max(0,v-.88)**1.1)))
            rows=[]
            for j,p in enumerate(P):
                side=Vector((sx,-sy,0)).normalized()*.15*(1-.4*max(0,j/12-.7)); rows.append([bm.verts.new(p+c) for c in(-side-Vector((0,0,.14)),side-Vector((0,0,.14)),side+Vector((0,0,.14)),-side+Vector((0,0,.14)))])
            fs=[bm.faces.new((r0[q],r0[(q+1)%4],r1[(q+1)%4],r1[q])) for r0,r1 in zip(rows,rows[1:]) for q in range(4)]+[bm.faces.new(rows[0]),bm.faces.new(rows[-1][::-1])]
            for f in fs: f.material_index=mi
            bmesh.ops.recalc_face_normals(bm,faces=fs)
def _win(bm,x,y,z,w,h,face):
    def B(sz,o,mi,bev=0):
        if face=='y': addbox(bm,sz,(x+o[0],y+o[1],z+o[2]),mi=mi,bev=bev)
        else: addbox(bm,(sz[1],sz[0],sz[2]),(x+o[1],y+o[0],z+o[2]),mi=mi,bev=bev)
    s=-1 if (face=='y' and y<0) or (face=='x' and x<0) else 1
    B((w,.22,h),(0,0,0),2,.04); B((w-.3,.1,h-.3),(0,s*.1,0),6)
    for k in(-1,0,1): B((.07,.08,h-.28),(k*(w-.3)/4,s*.16,0),2); B((w-.28,.08,.07),(0,s*.16,k*(h-.3)/4),2)
def storey_mesh(ground):
    bm=bmesh.new(); W,D,H=FW,FD,FH; addbox(bm,(W,D,H),(0,0,H/2))
    for x in(-1,1):
        for y in(-1,1): addbox(bm,(.36,.36,H),(x*W/2,y*D/2,H/2),mi=3,bev=.05)
    addbox(bm,(W+.2,D+.2,.3),(0,0,H-.85),mi=3,bev=.04)
    if ground:
        addbox(bm,(W+.3,D+.3,.6),(0,0,.3),mi=1,bev=.06); addbox(bm,(3.2,1.1,.28),(0,-D/2-.6,.14),mi=1,bev=.04)
        for x in(-.62,.62):
            addbox(bm,(1.18,.18,2.55),(x,-D/2-.1,1.55),mi=3,bev=.04)
            for i in range(2):
                for j in range(3): addsph(bm,.07,(x+(i-.5)*.5,-D/2-.21,2.4-j*.5),mi=5,u=8,v=6)
        addbox(bm,(2.8,.26,.28),(0,-D/2-.1,2.95),mi=5,bev=.04)
        for x in(-2.45,2.45): _win(bm,x,-D/2-.03,1.9,1.45,1.5,'y')
    else:
        addbox(bm,(W+1.1,D+1.1,.2),(0,0,.1),mi=2,bev=.04)
        for sy in(-1,1):
            addbox(bm,(W+1.0,.1,.1),(0,sy*(D/2+.48),1.02),mi=3,bev=.03)
            for k in range(13): addbox(bm,(.09,.09,.85),(-W/2-.45+k*(W+.9)/12,sy*(D/2+.48),.6),mi=3)
        for sx in(-1,1):
            addbox(bm,(.1,D+1.0,.1),(sx*(W/2+.48),0,1.02),mi=3,bev=.03)
            for k in range(1,10): addbox(bm,(.09,.09,.85),(sx*(W/2+.48),-D/2-.45+k*(D+.9)/10,.6),mi=3)
        for x in(-2.2,0,2.2): _win(bm,x,-D/2-.03,1.95,1.5,1.7,'y')
    for x in(-1,1): _win(bm,x*(W/2+.03),0,1.95,1.7,1.6,'x')
    _skirt(bm,W/2-.05,D/2-.05,W/2+1.15,D/2+1.15,H+.12,.85)
    return mesh(bm,'storey')
def roof_mesh():
    bm=bmesh.new(); _skirt(bm,.35,.2,FW/2+1.2,FD/2+1.2,2.9,2.8,1.0,n=84,nv=12); addbox(bm,(.95,.7,.4),(0,0,2.95),mi=4,bev=.08); addbox(bm,(FW,FD,.12),(0,0,.12),mi=2); addsph(bm,.34,(0,0,3.4),mi=5); addcyl(bm,.16,.02,.9,(0,0,4.0),mi=5); return mesh(bm,'roof')
class Tower:
    M=None
    def __init__(s,V,maxn,flag):
        if Tower.M is None:
            Tower.M=(storey_mesh(True),storey_mesh(False),roof_mesh()); Tower.mats=[mat('#f3ece0',rough=.85),mat('#8d949c',rough=.9),mat('#6b3420',rough=.65),mat('#c01820',rough=.45),mat('#35507a',rough=.45),mat('#f2c14e',rough=.3,metal=.4),V.win]
        s.root=empty('tower'); s.mx=maxn; s.fl=[obj('fl',Tower.M[0 if i==0 else 1],Tower.mats,s.root,(0,0,i*FH)) for i in range(maxn)]; s.roof=obj('rf',Tower.M[2],Tower.mats,s.root)
        f=mat(flag,rough=.7); s.ban=[box('ban',(.62,.06,2.3),(x*(FW/2-.72+.1),-FD/2-.2,1.95),f,s.fl[0],.03) for x in()]; s.sign=box('sign',(2.5,.16,.62),(0,-FD/2-.22,3.42),f,s.fl[0],.05); plane('fu',.95,.95,mat(tex='fu',rough=.6),s.fl[0],(0,-FD/2-.205,1.75),(R(90),R(45),0))
        for x in(-1,1): q=obj('lantern',V.lanterns[0].data,[],s.fl[0],(x*(FW/2+.55),-FD/2-.7,2.35)); q.scale=(.55,)*3
        s.num=Num(1.15); s.n=0
    def vis(s,v): show(s.root,v); show(s.num.root,False)
    def set(s,n,pos=(0,0,0),sc=1.0,ry=0,sway=0,t=0,sq=1):
        """n floors (a fraction pops the newest one in)"""
        s.root.location=pos; s.root.rotation_euler=(0,0,R(ry)); s.root.scale=(sc/math.sqrt(sq),sc/math.sqrt(sq),sc*sq); k=int(math.ceil(n-1e-6)); fr=n-(k-1); z=0; s.n=n
        for i,o in enumerate(s.fl):
            on=i<k and i<s.mx; show(o,on)
            if not on: continue
            f=fr if i==k-1 else 1; pp=max(.02,1+2.2*(f-1)**3+1.2*(f-1)**2) if f<1 else 1; dx=sway*(i/6)**1.5*math.sin(t*3.1-i*.13); o.location=(dx,0,z); o.rotation_euler=(0,R(sway*2.2*(i/6)**.5*math.cos(t*3.1-i*.13)),0); o.scale=(1,1,pp) if i!=k-1 or f>=1 else (1+.12*math.sin(f*3.14),1+.12*math.sin(f*3.14),pp); z+=FH*pp
        top=sway*(min(k,s.mx)/6)**1.5*math.sin(t*3.1-k*.13); s.roof.location=(top,0,z); s.roof.rotation_euler=(0,R(sway*2.2*(k/6)**.5*math.cos(t*3.1-k*.13)),0); s.roof.scale=(1,1,1); show(s.roof,True); s.h=(z+4.2)*sc; s.topx=top*sc
    def number(s,val,cam,scale,dz=1.6,off=(0,0,0),col=None): s.num.set(val,Vector(s.root.location)+Vector((s.topx+off[0],off[1],s.h+dz*scale+off[2])),cam,scale,col)
