"""Matrices con vectores columna, mano derecha y c?mara hacia -Z."""
import numpy as np

def normalize(v):
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-12)

def translation(x, y, z):
    m = np.eye(4)
    m[:3, 3] = [x, y, z]
    return m

def rotation_xyz(x, y, z):
    # ?ngulos en radianes: primero X, despu?s Y, finalmente Z.
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    rx = np.array([[1,0,0,0],[0,cx,-sx,0],[0,sx,cx,0],[0,0,0,1]])
    ry = np.array([[cy,0,sy,0],[0,1,0,0],[-sy,0,cy,0],[0,0,0,1]])
    rz = np.array([[cz,-sz,0,0],[sz,cz,0,0],[0,0,1,0],[0,0,0,1]])
    return rz @ ry @ rx

def look_at(eye, target, up=(0,1,0)):
    eye = np.asarray(eye, dtype=float)
    backward = normalize(eye - np.asarray(target))
    right = normalize(np.cross(up, backward))
    if np.linalg.norm(right) < 1e-10:
        raise ValueError('C?mara degenerada: revisar eye, target y up')
    m = np.eye(4)
    m[:3,:3] = np.array([right, np.cross(backward, right), backward])
    m[:3,3] = -m[:3,:3] @ eye
    return m

def perspective(fovy, aspect, near, far):
    if not (0 < fovy < np.pi and aspect > 0 and 0 < near < far):
        raise ValueError('Par?metros de perspectiva inv?lidos')
    f = 1 / np.tan(fovy / 2)
    return np.array([[f/aspect,0,0,0],[0,f,0,0],[0,0,(far+near)/(near-far),2*far*near/(near-far)],[0,0,-1,0]])

def transform_points(matrix, points):
    # Cada fila almacena un punto; algebraicamente multiplicamos columnas.
    h = np.column_stack([points, np.ones(len(points))])
    return (matrix @ h.T).T

def transform_normals(matrix, normals):
    return normalize((np.linalg.inv(matrix[:3,:3]).T @ normals.T).T)
