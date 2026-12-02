"""Regression coverage for the documented software-rendering pipeline."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generate_bottle import generate
from math3d import look_at, perspective, transform_normals
from obj_loader import Mesh, load_obj
from renderer import Renderer, MODES, clip_polygon


class PipelineTests(unittest.TestCase):
    def test_normal_stays_perpendicular_after_nonuniform_scale(self):
        transform = np.diag([2., 3., .5, 1.])
        tangent = np.array([1., -1., 0.])
        normal = transform_normals(transform, np.array([[1., 1., 0.]]))[0]
        self.assertAlmostEqual(np.dot(normal, transform[:3, :3] @ tangent), 0.)
        self.assertAlmostEqual(np.linalg.norm(normal), 1.)

    def test_all_six_clip_planes(self):
        for axis in range(3):
            for sign in (-1, 1):
                with self.subTest(axis=axis, sign=sign):
                    data = np.zeros((3, 13))
                    data[:, 3] = 1
                    data[0, axis] = 2 * sign
                    data[1, (axis + 1) % 3] = .5
                    data[2, (axis + 1) % 3] = -.5
                    clipped = np.asarray(clip_polygon(data))
                    self.assertGreaterEqual(len(clipped), 3)
                    self.assertTrue(np.isfinite(clipped).all())
                    self.assertTrue((abs(clipped[:, :3]) <= clipped[:, 3, None] + 1e-10).all())
                    data[:, axis] = 2 * sign
                    self.assertEqual(clip_polygon(data), [])

    def test_depth_is_independent_of_face_order(self):
        vertices = np.array([[-.4, -.4, .3], [.4, -.4, .3], [0, .4, .3],
                             [-.4, -.4, -.3], [.4, -.4, -.3], [0, .4, -.3]])
        faces = np.array([[0, 1, 2], [3, 4, 5]])
        normals = np.tile([0., 0., 1.], (2, 3, 1))
        renderer = Renderer(96, 96)
        view = look_at([0, 0, 3.5], [0, 0, 0])
        projection = perspective(np.radians(45), 1, .1, 100)
        def render(ids):
            return renderer.render(Mesh(vertices, faces[ids], normals[ids]),
                                   np.eye(4), view, projection, 'Phong')
        np.testing.assert_array_equal(render([0, 1]), render([1, 0]))
        np.testing.assert_array_equal(render([0, 1]), render([0]))
        self.assertFalse(np.array_equal(render([0]), render([1])))

    def test_unlit_filled_modes_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            mesh = load_obj(generate(Path(tmp) / 'bottle.obj', 8))
        renderer = Renderer(96, 96)
        view = look_at([0, 0, 3.5], [0, 0, 0])
        projection = perspective(np.radians(45), 1, .1, 100)
        frames = [renderer.render(mesh, np.eye(4), view, projection, mode, False)
                  for mode in MODES[1:]]
        for frame in frames[1:]:
            np.testing.assert_array_equal(frame, frames[0])

    def test_invalid_obj_is_rejected(self):
        cases = ['', 'v nan 0 0\nf 1 1 1\n',
                 'v 0 0 0\nf 0 1 1\n', 'v 0 0 0\nf 1 1 1\n']
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'invalid.obj'
            for content in cases:
                with self.subTest(content=content):
                    path.write_text(content, encoding='utf-8')
                    with self.assertRaises(ValueError):
                        load_obj(path)


if __name__ == '__main__':
    unittest.main()
