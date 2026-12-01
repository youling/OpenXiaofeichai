"""Build a detachable vocal microphone. Local +Z points from handle to basket."""
from pathlib import Path
import sys
import math

import bpy
import numpy as np

R = 0.020
SEGMENTS = 96

def material(name, color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*color, 1)
    return mat

def basket_material(tmp):
    mat = material("Basket • woven graphite steel", (.16,.19,.20), .57, .42)
    width, height = 768, 384
    y, x = np.mgrid[0:height,0:width]
    u = (x + .5) / width
    v = (y + .5) / height
    a, b = (30*u+12*v)*np.pi, (30*u-12*v)*np.pi
    wire_a = np.exp(-7*np.sin(a)**2)
    wire_b = np.exp(-7*np.sin(b)**2)
    weave = .5+.5*np.cos(a)*np.cos(b)
    depth = np.maximum(wire_a*(.73+.27*weave),wire_b*(1-.27*weave))
    shade = np.minimum(1,.10+.90*depth)
    slope_u = (np.roll(depth,-1,axis=1)-np.roll(depth,1,axis=1)) * 1.9
    slope_v = (np.roll(depth,-1,axis=0)-np.roll(depth,1,axis=0)) * 1.9
    normals = np.dstack((-slope_u,-slope_v,np.ones_like(depth)))
    normals /= np.linalg.norm(normals,axis=2)[...,None]
    def image_map(label,pixels,space):
        rgba=np.ones((height,width,4),np.float32)
        rgba[:,:,:3] = pixels
        img = bpy.data.images.new(label,width=width,height=height,alpha=False)
        img.colorspace_settings.name=space
        img.pixels.foreach_set(rgba.ravel())
        img.file_format="PNG"
        img.filepath_raw=str(tmp/(label+".png"))
        img.save()
        img.pack()
        img.filepath="//"+label+".png"
        node=mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image=img
        return node
    bs=mat.node_tree.nodes.get("Principled BSDF")
    base=image_map("Woven steel albedo",np.dstack((shade*.27,shade*.30,shade*.315)),"sRGB")
    normal=image_map("Woven steel relief",normals*.5+.5,"Non-Color")
    n=mat.node_tree.nodes.new("ShaderNodeNormalMap");n.inputs["Strength"].default_value=.65
    mat.node_tree.links.new(base.outputs["Color"],bs.inputs["Base Color"])
    mat.node_tree.links.new(normal.outputs["Color"],n.inputs["Color"])
    mat.node_tree.links.new(n.outputs["Normal"],bs.inputs["Normal"])
    return mat

def lathe(name, profile, mat, parent):
    # Stations in handle radii; seam UVs are loop-local while the surface is welded.
    verts, faces, uv = [], [], []
    cumulative = [0.]
    for (az,ar),(bz,br) in zip(profile,profile[1:]):
        cumulative.append(cumulative[-1] + math.hypot(bz-az,br-ar))
    for z,radius in profile:
        for n in range(SEGMENTS):
            a=2*math.pi*n/SEGMENTS
            verts.append((radius*math.cos(a)*R,radius*math.sin(a)*R,z*R))
    for i in range(len(profile)-1):
        for n in range(SEGMENTS):
            m=(n+1)%SEGMENTS
            faces.append((i*SEGMENTS+n,i*SEGMENTS+m,(i+1)*SEGMENTS+m,(i+1)*SEGMENTS+n))
            u0,u1 = n/SEGMENTS,(n+1)/SEGMENTS
            v0,v1 = cumulative[i]/cumulative[-1],cumulative[i+1]/cumulative[-1]
            uv.extend(((u0,v0),(u1,v0),(u1,v1),(u0,v1)))
    for i,order in [(0,list(range(SEGMENTS-1,-1,-1))), (len(profile)-1,list(range(SEGMENTS)))]:
        faces.append([i*SEGMENTS+n for n in order])
        uv.extend((.5+.48*math.cos(2*math.pi*n/SEGMENTS),.5+.48*math.sin(2*math.pi*n/SEGMENTS)) for n in order)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv_map=mesh.uv_layers.new(name="BasketUV")
    uv_map.data.foreach_set("uv",np.array(uv,dtype='f').ravel())
    for face in mesh.polygons: face.use_smooth=len(face.vertices)==4
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    mesh.materials.append(mat)
    return obj

def main(directory):
    import tempfile
    bpy.ops.wm.read_factory_settings(use_empty=True)
    directory.mkdir(parents=True,exist_ok=True)
    root=bpy.data.objects.new("Microphone | grip anchor",None)
    bpy.context.collection.objects.link(root)
    root.empty_display_size=R*1.5
    root["grip_radius_BU"]=R
    root["straight_grip_z_BU"]=[-4.4*R,2.9*R]
    root["axis"]="+Z"
    handle=material("Handle • satin graphite",(.032,.044,.052),.32,.43)
    rubber=material("Foot • soft rubber",(.011,.013,.014),.02,.78)
    ring=material("Collar • dark brushed alloy",(.092,.108,.112),.63,.34)
    with tempfile.TemporaryDirectory() as tmp:
        grille=basket_material(Path(tmp))
        lathe("Microphone | barrel", [(-5.72,.72),(-5.69,.78),(-5.59,.80),(-4.52,.982),(-4.40,1),(2.9,1),(3.12,1.02),(3.9,1.23),(4.37,1.43),(4.52,1.39)],handle,root)
        lathe("Microphone | foot", [(-5.87,.64),(-5.84,.73),(-5.77,.77),(-5.68,.77)],rubber,root)
        lathe("Microphone | ferrule",[(4.15,1.33),(4.20,1.45),(4.31,1.51),(4.54,1.51),(4.61,1.44)],ring,root)
        profile=[(4.50,1.34),(4.62,1.45),(4.96,1.63),(5.35,1.74),(5.84,1.79),(6.40,1.79)]
        # Round the top continuously into a small flat cap.
        for a in np.linspace(.09,math.pi/2-.025,23):
            profile.append((6.4+1.60*math.sin(a),1.79*math.cos(a)))
        lathe("Microphone | grille",profile,grille,root)
        lathe("Microphone | basket hoop",[(5.86,1.78),(5.89,1.834),(5.95,1.85),(6.02,1.85),(6.08,1.80),(6.10,1.78)],ring,root)
        bpy.ops.object.select_all(action="SELECT")
        bpy.context.view_layer.objects.active=root
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(directory/"microphone.blend"),compress=True)
        bpy.ops.export_scene.gltf(filepath=str(directory/"microphone.glb"),export_format="GLB",use_selection=True,export_extras=True,export_texcoords=True,export_animations=False)
if __name__=="__main__":main(Path(sys.argv[sys.argv.index("--")+1]).resolve())
