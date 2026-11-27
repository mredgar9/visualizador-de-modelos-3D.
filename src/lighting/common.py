"""Material y componentes compartidos por los modelos de iluminaci?n."""
import numpy as np
from math3d import normalize
BASE = np.array([0.12, 0.56, 0.88])
LIGHT = np.array([3., 4., 4.])

def components(position, normal):
    n = normalize(normal)
    l = normalize(LIGHT-position)
    v = normalize(-position)
    diffuse = np.maximum(np.sum(n*l, axis=-1), 0)
    return n, l, v, diffuse

def color(diffuse, specular=0):
    return np.clip(BASE * (0.16 + 0.72*np.asarray(diffuse)[...,None]) + 0.5*np.asarray(specular)[...,None], 0, 1)
