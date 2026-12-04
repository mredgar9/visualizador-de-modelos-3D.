"""Conecta la interfaz con el visualizador sin mezclar la lógica 3D."""
import argparse
from pathlib import Path

import numpy as np
import pygame

from animation import pose
from generate_bottle import generate
from math3d import look_at, perspective
from obj_loader import load_obj
from renderer import MODES, Renderer
from user_interface import VisualizerUI


def main():
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Visualizador 3D por software")
    parser.add_argument("model", nargs="?", type=Path, default=root / "models" / "botella.obj")
    args = parser.parse_args()
    try:
        model_path = args.model.resolve()
        mesh = load_obj(model_path)
    except (OSError, ValueError) as exc:
        print(f"No se pudo cargar el modelo: {exc}. Usando botella de respaldo.")
        model_path = generate(root / "models" / "botella_respaldo.obj")
        mesh = load_obj(model_path)

    pygame.init()
    # Mantener la resolución completa del área de render para conservar detalle.
    renderer = Renderer(640, 480)
    ui = VisualizerUI(root / "models", model_path)
    view = look_at([0, 0, 3.5], [0, 0, 0])
    projection = perspective(np.radians(45), 640 / 480, 0.1, 100)
    clock = pygame.time.Clock()
    mode, playing, lighting, elapsed = MODES.index("Phong"), True, True, 0.0
    last_render_key = None
    rendered_surface = None
    running = True

    while running:
        dt = clock.tick(24) / 1000
        if ui.page == "viewer" and playing:
            elapsed = (elapsed + dt) % 5

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            action = ui.handle_event(event)
            if action == "quit":
                running = False
            elif action == "toggle_animation":
                playing = not playing
            elif action == "reset":
                elapsed = 0.0
            elif action == "toggle_lighting":
                lighting = not lighting
            elif action == "load_model":
                try:
                    candidate = load_obj(ui.pending_model)
                except (OSError, ValueError) as exc:
                    ui.error_message = f"No se pudo cargar: {exc}"
                    ui.page = "models"
                else:
                    mesh = candidate
                    ui.model_path = ui.pending_model
                    ui.pending_model = None
                    ui.page = "viewer"
            elif isinstance(action, str) and action.startswith("mode:"):
                mode = int(action.split(":")[1])

        if not running:
            break
        screen = ui.draw(mode, playing, lighting)
        if ui.page == "viewer":
            render_key = (id(mesh), elapsed, mode, lighting)
            if render_key != last_render_key:
                pixels = renderer.render(
                    mesh, pose(elapsed), view, projection, MODES[mode], lighting
                )
                rendered_surface = pygame.surfarray.make_surface(pixels.transpose(1, 0, 2))
                last_render_key = render_key
            if ui.viewport.size != rendered_surface.get_size():
                display_surface = pygame.transform.smoothscale(rendered_surface, ui.viewport.size)
            else:
                display_surface = rendered_surface
            screen.blit(display_surface, ui.viewport)
            ui.draw_tooltip_overlay()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
