"""Renderizador por software: transformación, recorte y rasterización."""
import numpy as np
from raster_batch import draw
from math3d import transform_points, transform_normals, normalize
from lighting import lambert, phong, blinn_phong, gouraud
MODES = ['Wireframe','Lambert','Gouraud','Phong','Blinn-Phong']


def clip_polygon(data):
    """Recorta un polígono contra los seis planos del volumen de vista.

    Las columnas extra viajan junto con cada vértice para que posición,
    normales y color se interpolen en los nuevos vértices de intersección.
    """
    # Columnas: clip xyzw, posición cámara xyz, normal xyz, color rgb.
    polygon = list(data)
    planes = [(0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)]
    for axis, sign in planes:
        result = []
        if not polygon:
            break
        previous = polygon[-1]
        dp = previous[3] + sign * previous[axis]
        for current in polygon:
            dc = current[3] + sign * current[axis]
            # Un cambio de dentro a fuera (o viceversa) cruza el plano.
            if (dp >= 0) != (dc >= 0):
                amount = dp / (dp - dc)
                result.append(previous + (current - previous) * amount)
            if dc >= 0:
                result.append(current)
            previous, dp = current, dc
        polygon = result
    return polygon


def _draw_clipped_wireframe(frame, polygon):
    """Dibuja los bordes de un polígono ya recortado al volumen visible."""
    height, width = frame.shape[:2]
    vertices = np.asarray(polygon)
    ndc = vertices[:, :3] / vertices[:, 3, None]
    xy = (ndc[:, :2] * [0.5, -0.5] + 0.5) * [width, height]

    for start, end in zip(xy, np.roll(xy, -1, axis=0)):
        count = int(np.max(np.abs(end - start))) + 1
        line = np.rint(np.linspace(start, end, count)).astype(int)
        inside = (
            (line[:, 0] >= 0) & (line[:, 0] < width)
            & (line[:, 1] >= 0) & (line[:, 1] < height)
        )
        frame[line[inside, 1], line[inside, 0]] = [90, 210, 240]


def _rasterize_clipped_triangle(frame, depth, triangle, mode, lit, flat_color):
    """Rasteriza un triángulo recortado con Z-buffer y atributos perspectivos."""
    height, width = frame.shape[:2]
    inv_w = 1 / triangle[:, 3]
    ndc = triangle[:, :3] * inv_w[:, None]
    xy = (ndc[:, :2] * [0.5, -0.5] + 0.5) * [width, height]
    low = np.maximum(np.floor(xy.min(axis=0)).astype(int), 0)
    high = np.minimum(np.ceil(xy.max(axis=0)).astype(int), [width - 1, height - 1])
    if np.any(low > high):
        return

    x, y = np.meshgrid(
        np.arange(low[0], high[0] + 1) + 0.5,
        np.arange(low[1], high[1] + 1) + 0.5,
    )
    a, b, c = xy
    denominator = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(denominator) < 1e-10:
        return

    # Las coordenadas baricéntricas determinan cobertura y profundidad.
    u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / denominator
    v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / denominator
    barycentric = np.stack([u, v, 1 - u - v], axis=-1)
    z = barycentric @ ndc[:, 2]
    depth_region = depth[low[1]:high[1] + 1, low[0]:high[0] + 1]
    visible = (barycentric.min(axis=-1) >= -1e-9) & (z < depth_region)
    if not visible.any():
        return

    # La división por W corrige la interpolación de posición, normal y color.
    weights = barycentric[visible] * inv_w
    weights /= weights.sum(axis=-1, keepdims=True)
    attributes = weights @ triangle[:, 4:]
    if not lit:
        color = np.array([0.12, 0.56, 0.88])
    elif mode == 'Lambert':
        color = flat_color
    elif mode == 'Gouraud':
        color = attributes[:, 6:9]
    elif mode == 'Phong':
        color = phong.shade(attributes[:, :3], attributes[:, 3:6])
    else:
        color = blinn_phong.shade(attributes[:, :3], attributes[:, 3:6])

    depth_region[visible] = z[visible]
    frame_region = frame[low[1]:high[1] + 1, low[0]:high[0] + 1]
    frame_region[visible] = (np.clip(color, 0, 1) * 255).astype(np.uint8)


class Renderer:
    def __init__(self, width=640, height=480):
        self.width, self.height = width, height

    def render(self, mesh, model, view, projection, mode='Phong', lit=True):
        """Genera un cuadro usando la resolución y el sombreado solicitados."""
        return self._draw(mesh, model, view, projection, mode, lit)

    def _draw(self, mesh, model, view, projection, mode, lit):
        """Ejecuta transformación, recorte y rasterización de una imagen."""
        width, height = self.width, self.height
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        model_view = view @ model
        camera = transform_points(model_view, mesh.vertices)[:, :3]
        clip = transform_points(projection, camera)
        # Si todos los vértices están dentro, se evita recortar cara por cara.
        if np.all(clip[:, 3] > 0) and np.all(abs(clip[:, :3]) <= clip[:, 3, None]):
            draw(frame, mesh, model_view, camera, clip, mode, lit)
            return frame
        depth = np.full((height, width), np.inf)
        normals = transform_normals(model_view, mesh.normals.reshape(-1, 3)).reshape(-1, 3, 3)

        for face, vertex_normals in zip(mesh.faces, normals):
            positions = camera[face]
            face_normal = normalize(np.cross(positions[1] - positions[0], positions[2] - positions[0]))
            if np.linalg.norm(face_normal) < 1e-10:
                continue

            # Rechaza las caras traseras antes del recorte y rasterizado.
            if mode != 'Wireframe' and np.dot(face_normal, -positions.mean(axis=0)) <= 0:
                continue

            flat_color = lambert.shade(positions.mean(axis=0), face_normal)
            vertex_colors = gouraud.vertex_colors(positions, vertex_normals)
            attributes = np.column_stack([clip[face], positions, vertex_normals, vertex_colors])
            polygon = clip_polygon(attributes)
            if len(polygon) < 3:
                continue
            if mode == 'Wireframe':
                _draw_clipped_wireframe(frame, polygon)
                continue

            # El recorte puede convertir una cara en polígono; se triangula en abanico.
            for index in range(1, len(polygon) - 1):
                triangle = np.array([polygon[0], polygon[index], polygon[index + 1]])
                _rasterize_clipped_triangle(frame, depth, triangle, mode, lit, flat_color)
        return frame
