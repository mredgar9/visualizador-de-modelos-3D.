"""Lector OBJ simple: v, vn, caras trianguladas e ?ndices negativos."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from math3d import normalize

@dataclass
class Mesh:
    vertices: np.ndarray
    faces: np.ndarray
    normals: np.ndarray  # Una normal por esquina de cada tri?ngulo.

def load_obj(path):
    vertices, normals, faces, normal_ids = [], [], [], []
    def index(token, count):
        n = int(token)
        i = n-1 if n > 0 else count+n
        if n == 0 or not 0 <= i < count:
            raise ValueError('?ndice OBJ fuera de rango')
        return i
    for line_no, raw in enumerate(Path(path).read_text(encoding='utf-8-sig').splitlines(), 1):
        parts = raw.split('#', 1)[0].split()
        if not parts:
            continue
        try:
            if parts[0] == 'v':
                vertices.append([float(x) for x in parts[1:4]])
                if len(vertices[-1]) != 3: raise ValueError('V?rtice incompleto')
            elif parts[0] == 'vn':
                normals.append([float(x) for x in parts[1:4]])
                if len(normals[-1]) != 3: raise ValueError('Normal incompleta')
            elif parts[0] == 'f':
                corners = []
                for token in parts[1:]:
                    fields = token.split('/')
                    vi = index(fields[0], len(vertices))
                    ni = index(fields[2], len(normals)) if len(fields)>2 and fields[2] else None
                    corners.append((vi, ni))
                if len(corners)<3: raise ValueError('Cara incompleta')
                # Abanico: se admiten pol?gonos convexos simples.
                for j in range(1,len(corners)-1):
                    tri = [corners[0], corners[j], corners[j+1]]
                    faces.append([p[0] for p in tri])
                    normal_ids.append([p[1] for p in tri])
        except (ValueError, IndexError) as exc:
            raise ValueError(f'{path}, l?nea {line_no}: {exc}') from exc
    v, f = np.asarray(vertices, float), np.asarray(faces, int)
    if not len(v) or not len(f) or not np.isfinite(v).all():
        raise ValueError('OBJ vac?o o con coordenadas inv?lidas')
    # Centrar y ajustar a una altura/tama?o m?ximo de 2 unidades.
    span = np.ptp(v, axis=0).max()
    if span < 1e-12: raise ValueError('Modelo sin extensi?n')
    v = (v - (v.min(0)+v.max(0))/2) * (2/span)
    area = np.cross(v[f[:,1]]-v[f[:,0]], v[f[:,2]]-v[f[:,0]])
    smooth = np.zeros_like(v)
    for k in range(3): np.add.at(smooth, f[:,k], area)
    smooth = normalize(smooth)
    supplied = normalize(np.asarray(normals, float)) if normals else []
    result = np.array([[supplied[n] if n is not None else smooth[i] for i,n in zip(face, ids)] for face,ids in zip(f,normal_ids)])
    if not np.isfinite(result).all(): raise ValueError('Normales inv?lidas')
    return Mesh(v, f, result)
