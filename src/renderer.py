"""Renderizador por software: recorte homog?neo, profundidad e interpolaci?n."""
from collections import OrderedDict
import zlib

import numpy as np
from raster_batch import draw
from math3d import transform_points, transform_normals, normalize
from lighting import lambert, phong, blinn_phong, gouraud
MODES = ['Wireframe','Lambert','Gouraud','Phong','Blinn-Phong']

def clip_polygon(data):
    # Columnas: clip xyzw, posici?n c?mara xyz, normal xyz, color rgb.
    polygon = list(data)
    for axis, sign in [(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]:
        result=[]
        if not polygon: break
        previous=polygon[-1]; dp=previous[3]+sign*previous[axis]
        for current in polygon:
            dc=current[3]+sign*current[axis]
            if (dp>=0) != (dc>=0):
                result.append(previous+(current-previous)*(dp/(dp-dc)))
            if dc>=0: result.append(current)
            previous,dp=current,dc
        polygon=result
    return polygon

class Renderer:
    def __init__(self,width=640,height=480, cache_bytes=0):
        self.width,self.height=width,height
        self.cache_bytes = cache_bytes
        self._frames = OrderedDict()
        self._bytes_used = 0
        self._mesh = None

    def clear_cache(self):
        self._frames.clear()
        self._bytes_used = 0
        self._mesh = None

    def render(self,mesh,model,view,projection,mode='Phong',lit=True):
        # Activar la cach? solo cuando la malla no se modifica entre cuadros.
        if not self.cache_bytes:
            return self._draw(mesh, model, view, projection, mode, lit)
        if mesh is not self._mesh:
            self._frames.clear()
            self._bytes_used = 0
            self._mesh = mesh
        style = mode if lit or mode == 'Wireframe' else 'unlit'
        key = (self.width, self.height, model.tobytes(), view.tobytes(), projection.tobytes(), style)
        if key in self._frames:
            self._frames.move_to_end(key)
            return np.frombuffer(zlib.decompress(self._frames[key]), dtype=np.uint8).reshape(
                self.height, self.width, 3)
        pixels = self._draw(mesh, model, view, projection, mode, lit)
        data = zlib.compress(pixels, level=1)
        while self._frames and self._bytes_used + len(data) > self.cache_bytes:
            _, oldest = self._frames.popitem(last=False)
            self._bytes_used -= len(oldest)
        if len(data) <= self.cache_bytes:
            self._frames[key] = data
            self._bytes_used += len(data)
        return pixels

    def _draw(self, mesh, model, view, projection, mode, lit):
        w,h=self.width,self.height
        frame=np.empty((h,w,3),dtype=np.uint8); frame[:]=[0,0,0]
        camera=transform_points(view @ model,mesh.vertices)[:,:3]
        clip=transform_points(projection,camera)
        # El recorte general solo es necesario si la malla cruza el frustum.
        if np.all(clip[:, 3] > 0) and np.all(abs(clip[:, :3]) <= clip[:, 3, None]):
            draw(frame, mesh, view @ model, camera, clip, mode, lit)
            return frame
        depth=np.full((h,w),np.inf)
        normals=transform_normals(view @ model,mesh.normals.reshape(-1,3)).reshape(-1,3,3)
        for ids,ns in zip(mesh.faces,normals):
            positions=camera[ids]
            face_normal=normalize(np.cross(positions[1]-positions[0],positions[2]-positions[0]))
            if np.linalg.norm(face_normal)<1e-10: continue
            # Malla cerrada con caras CCW vistas desde el exterior.
            if mode!='Wireframe' and np.dot(face_normal,-positions.mean(0))<=0: continue
            flat=lambert.shade(positions.mean(0),face_normal)
            colors=gouraud.vertex_colors(positions,ns)
            polygon=clip_polygon(np.column_stack([clip[ids],positions,ns,colors]))
            if len(polygon)<3: continue
            if mode=='Wireframe':
                p=np.asarray(polygon)
                xy=p[:,:2]/p[:,3,None]
                xy=(xy*[.5,-.5]+.5)*[w,h]
                for a,b in zip(xy,np.roll(xy,-1,axis=0)):
                    count=int(np.max(np.abs(b-a)))+1
                    line=np.rint(np.linspace(a,b,count)).astype(int)
                    valid=(line[:,0]>=0)&(line[:,0]<w)&(line[:,1]>=0)&(line[:,1]<h)
                    line=line[valid]; frame[line[:,1],line[:,0]]=[90,210,240]
                continue
            for i in range(1,len(polygon)-1):
                tri=np.array([polygon[0],polygon[i],polygon[i+1]])
                invw=1/tri[:,3]; ndc=tri[:,:3]*invw[:,None]
                xy=(ndc[:,:2]*[.5,-.5]+.5)*[w,h]
                lo=np.maximum(np.floor(xy.min(0)).astype(int),0)
                hi=np.minimum(np.ceil(xy.max(0)).astype(int),[w-1,h-1])
                if np.any(lo>hi): continue
                xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
                a,b,c=xy
                denominator=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
                if abs(denominator)<1e-10: continue
                u=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/denominator
                v=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/denominator
                bary=np.stack([u,v,1-u-v],axis=-1)
                z=bary @ ndc[:,2]
                region=depth[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
                mask=(bary.min(-1)>=-1e-9)&(z<region)
                if not mask.any(): continue
                # Z NDC es lineal en pantalla; los atributos requieren correcci?n perspectiva.
                weights=bary[mask]*invw
                weights/=weights.sum(-1,keepdims=True)
                attrs=weights @ tri[:,4:]
                if not lit: color=np.array([.12,.56,.88])
                elif mode=='Lambert': color=flat
                elif mode=='Gouraud': color=attrs[:,6:9]
                elif mode=='Phong': color=phong.shade(attrs[:,:3],attrs[:,3:6])
                else: color=blinn_phong.shade(attrs[:,:3],attrs[:,3:6])
                region[mask]=z[mask]
                pixels=frame[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
                pixels[mask]=(np.clip(color,0,1)*255).astype(np.uint8)
        return frame
