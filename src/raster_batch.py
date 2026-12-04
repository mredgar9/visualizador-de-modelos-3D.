"""Rasterización CPU por lotes de triángulos y píxeles."""
import numpy as np

from lighting import blinn_phong, gouraud, lambert, phong
from lighting.common import BASE
from math3d import normalize, transform_normals, transform_points


def wireframe(frame, xy):
    height, width = frame.shape[:2]
    a = xy.reshape(-1, 2)
    b = np.roll(xy, -1, axis=1).reshape(-1, 2)
    counts = np.max(np.abs(b-a), axis=1).astype(int) + 1
    edges = np.repeat(np.arange(len(a)), counts)
    offsets = np.arange(len(edges)) - np.repeat(counts.cumsum()-counts, counts)
    steps = (b-a) / np.maximum(counts-1, 1)[:, None]
    points = a[edges] + steps[edges] * offsets[:, None]
    last = (offsets == counts[edges]-1) & (counts[edges] > 1)
    points[last] = b[edges[last]]
    x, y = np.rint(points).astype(int).T
    valid = (x >= 0) & (x < width) & (y >= 0) & (y < height)
    frame[y[valid], x[valid]] = (90, 210, 240)


def fragments(xy, z, width, height):
    """Rasteriza triángulos con coordenadas baricéntricas y búfer Z.

    Cada triángulo aporta candidatos dentro de su caja delimitadora. Las
    coordenadas baricéntricas descartan los píxeles externos e interpolan Z;
    para cada píxel se conserva la cara con menor profundidad. El trabajo se
    procesa en bloques para limitar el uso temporal de memoria.
    """
    lo = np.maximum(np.floor(xy.min(axis=1)).astype(int), 0)
    hi = np.minimum(np.ceil(xy.max(axis=1)).astype(int), [width-1, height-1])
    sizes = np.maximum(hi-lo+1, 0)
    counts = sizes.prod(axis=1)
    ends = counts.cumsum()
    # Coeficientes de las funciones baricéntricas de cada triángulo.
    a, b, c = xy.transpose(1, 0, 2)
    ux, uy = b[:, 1]-c[:, 1], c[:, 0]-b[:, 0]
    vx, vy = c[:, 1]-a[:, 1], a[:, 0]-c[:, 0]
    den = ux*(a[:, 0]-c[:, 0]) + uy*(a[:, 1]-c[:, 1])
    valid_tri = np.abs(den) >= 1e-10
    den = np.where(valid_tri, den, 1.)
    depth = np.full(width*height, np.inf)
    owner = np.full(width*height, -1)
    weights = np.empty((width*height, 3))
    starts = ends-counts
    for start in range(0, int(ends[-1]), 131072):
        stop = min(start+131072, ends[-1])
        first = ends.searchsorted(start, side='right')
        last = ends.searchsorted(stop, side='left') + 1
        ids = np.arange(first, last)
        lengths = np.minimum(ends[ids], stop) - np.maximum(starts[ids], start)
        tri = np.repeat(ids, lengths)
        local = np.arange(start, stop) - starts[tri]
        x = lo[tri, 0] + local % sizes[tri, 0]
        y = lo[tri, 1] + local // sizes[tri, 0]
        dx, dy = x+.5-c[tri, 0], y+.5-c[tri, 1]
        u = (ux[tri]*dx + uy[tri]*dy)/den[tri]
        v = (vx[tri]*dx + vy[tri]*dy)/den[tri]
        w = 1-u-v
        inside = valid_tri[tri] & (u >= -1e-9) & (v >= -1e-9) & (w >= -1e-9)
        bary = np.column_stack((u[inside], v[inside], w[inside]))
        tri = tri[inside]
        pixel = y[inside]*width + x[inside]
        # En espacio de pantalla, la profundidad NDC se interpola linealmente.
        distance = np.einsum('ij,ij->i', bary, z[tri])
        nearer = distance < depth[pixel]
        pixel, tri, bary, distance = pixel[nearer], tri[nearer], bary[nearer], distance[nearer]
        np.minimum.at(depth, pixel, distance)
        # En empate conserva la primera cara, igual que la prueba estricta de Z.
        hit = np.flatnonzero(distance == depth[pixel])[::-1]
        owner[pixel[hit]] = tri[hit]
        weights[pixel[hit]] = bary[hit]
    pixels = np.flatnonzero(owner >= 0)
    return pixels, owner[pixels], weights[pixels]


def draw(frame, mesh, matrix, camera, clip, mode, lit):
    """Aplica culling, proyección y sombreado al grupo de caras de la malla."""
    height, width = frame.shape[:2]
    faces = mesh.faces
    pos = camera[faces]
    normal = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
    center = pos.mean(axis=1)
    keep = np.linalg.norm(normal, axis=1) > 1e-12
    if mode != 'Wireframe':
        keep &= np.einsum('ij,ij->i', normal, -center) > 0
    if not keep.any():
        return
    faces = faces[keep]
    invw = 1/clip[:, 3]
    ndc = clip[:, :3]*invw[:, None]
    xy = ((ndc[:, :2]*[.5, -.5]+.5)*[width, height])[faces]
    if mode == 'Wireframe':
        wireframe(frame, xy)
        return
    pixels, tri, bary = fragments(xy, ndc[faces, 2], width, height)
    if not lit:
        color = BASE
    elif mode == 'Lambert':
        color = lambert.shade(center[keep], normalize(normal[keep]))[tri]
    else:
        # Corrección de perspectiva para atributos distintos de la profundidad.
        weights = bary*invw[faces[tri]]
        weights /= weights.sum(axis=1, keepdims=True)
        ns = transform_normals(matrix, mesh.normals[keep].reshape(-1, 3)).reshape(-1, 3, 3)
        pos = pos[keep]
        if mode == 'Gouraud':
            # Gouraud ilumina vértices y luego interpola sus colores.
            colors = gouraud.vertex_colors(pos, ns)
            color = np.einsum('ij,ijk->ik', weights, colors[tri])
        else:
            # Phong y Blinn-Phong interpolan posición y normal, y sombrean
            # cada fragmento con su propio vector normalizado.
            position = np.einsum('ij,ijk->ik', weights, pos[tri])
            normal = np.einsum('ij,ijk->ik', weights, ns[tri])
            shader = phong if mode == 'Phong' else blinn_phong
            color = shader.shade(position, normal)
    frame.reshape(-1, 3)[pixels] = (np.clip(color, 0, 1)*255).astype(np.uint8)
