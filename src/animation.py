"""120 poses a 24 FPS: cinco segundos y repetici?n sin cuadro duplicado."""
import numpy as np
from math3d import rotation_xyz
FPS = 24
KEYFRAMES = np.array([rotation_xyz(t, t, t) for t in np.arange(120)*2*np.pi/120])

def pose(seconds):
    return KEYFRAMES[int(seconds*FPS) % 120]
