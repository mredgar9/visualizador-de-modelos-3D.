"""Pruebas de convenciones, carga, recorte, animaci?n y renderizado."""
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from math3d import *
from obj_loader import load_obj
from generate_bottle import generate
from renderer import Renderer, MODES, clip_polygon
from animation import pose, KEYFRAMES

class CoreTests(unittest.TestCase):
    def test_conventions(self):
        np.testing.assert_allclose(rotation_xyz(0,0,np.pi/2) @ [1,0,0,1],[0,1,0,1],atol=1e-12)
        np.testing.assert_allclose(look_at([0,0,3],[0,0,0]) @ [0,0,0,1],[0,0,-3,1])
        p=perspective(np.pi/2,1,.1,10)
        for z,expected in [(-.1,-1),(-10,1)]:
            q=p @ [0,0,z,1]
            self.assertAlmostEqual(q[2]/q[3],expected)
    def test_obj_negative_indices(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'quad.obj'
            p.write_text('v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\nf -4 -3 -2 -1\n')
            mesh=load_obj(p)
            self.assertEqual(mesh.faces.shape,(2,3))
            np.testing.assert_allclose(mesh.normals,np.tile([0,0,1],(2,3,1)))
    def test_animation(self):
        self.assertEqual(len(KEYFRAMES),120)
        np.testing.assert_allclose(pose(0),pose(5))
        for m in KEYFRAMES:
            np.testing.assert_allclose(m[:3,:3].T @ m[:3,:3],np.eye(3),atol=1e-12)
    def test_clipping(self):
        data=np.zeros((3,13)); data[:,:4]=[[-2,0,0,1],[0,1,0,1],[0,-1,0,1]]
        poly=np.array(clip_polygon(data))
        self.assertGreaterEqual(len(poly),3)
        self.assertTrue((abs(poly[:,:3])<=poly[:,3,None]+1e-10).all())
    def test_bottle_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            mesh=load_obj(generate(Path(tmp)/'bottle.obj',16))
            p=perspective(np.radians(45),1,.1,100)
            v=look_at([0,0,3.5],[0,0,0])
            frames=[]
            for mode in MODES:
                frame=Renderer(96,96).render(mesh,pose(.5),v,p,mode)
                self.assertGreater(np.count_nonzero(np.any(frame!=[18,23,32],axis=-1)),50)
                frames.append(frame)
            self.assertFalse(np.array_equal(frames[1],frames[3]))

if __name__=='__main__': unittest.main()
