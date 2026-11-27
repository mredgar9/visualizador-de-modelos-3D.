"""Blinn-Phong usa el vector intermedio entre luz y observador."""
import numpy as np
from math3d import normalize
from .common import components, color

def shade(position, normal):
    n,l,v,d = components(position, normal)
    halfway = normalize(l+v)
    spec = np.maximum(np.sum(n*halfway, axis=-1),0)**64
    return color(d, np.where(d>0,spec,0))
