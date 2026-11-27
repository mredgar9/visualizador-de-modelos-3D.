"""Reflexi?n de Phong, evaluada por p?xel en el modo Phong."""
import numpy as np
from .common import components, color

def shade(position, normal):
    n,l,v,d = components(position, normal)
    reflected = 2*np.sum(n*l, axis=-1)[...,None]*n-l
    spec = np.maximum(np.sum(reflected*v, axis=-1),0)**32
    return color(d, np.where(d>0,spec,0))
