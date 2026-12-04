"""Exercise the real Pygame event loop using SDL's headless driver."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pygame
import main as app
from generate_bottle import generate
from renderer import Renderer, MODES


class ApplicationTests(unittest.TestCase):
    def tearDown(self):
        pygame.quit()

    def test_modes_pause_light_reset_information_and_exit(self):
        def key(code):
            return [pygame.event.Event(pygame.KEYDOWN, key=code)]
        def click(position):
            return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)]
        events = [[], *(key(k) for k in range(pygame.K_1, pygame.K_5 + 1)),
                  key(pygame.K_SPACE), [], key(pygame.K_l), key(pygame.K_r),
                  click((472, 637)), click((700, 637)), key(pygame.K_BACKSPACE),
                  key(pygame.K_ESCAPE)]
        calls = []
        information_draws = []
        original = Renderer.render
        original_information = app.VisualizerUI._draw_information
        def record(renderer, mesh, model, view, projection, mode, lit):
            calls.append((mode, lit, model.copy()))
            return original(renderer, mesh, model, view, projection, mode, lit)
        def record_information(ui):
            information_draws.append(ui.page)
            return original_information(ui)
        clock = SimpleNamespace(tick=lambda fps: 42, get_fps=lambda: 24.)
        with tempfile.TemporaryDirectory() as tmp:
            model = generate(Path(tmp) / 'bottle.obj', 8)
            with patch.object(sys, 'argv', ['main.py', str(model)]), \
                 patch.object(pygame.event, 'get', side_effect=events), \
                 patch.object(pygame.time, 'Clock', return_value=clock), \
                 patch.object(Renderer, 'render', record), \
                 patch.object(app.VisualizerUI, '_draw_information', record_information):
                app.main()
        self.assertEqual([call[0] for call in calls[1:6]], MODES)
        self.assertEqual(len(calls), 9)
        self.assertTrue(calls[6][1])
        self.assertFalse(calls[7][1])
        np.testing.assert_array_equal(calls[8][2], app.pose(0))
        self.assertEqual(information_draws, ["information"])
        self.assertFalse(pygame.get_init())


if __name__ == '__main__':
    unittest.main()
