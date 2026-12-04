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


def draw_information(screen, font=None, heading_font=None, back_button=None, close_button=None):
    """Dibuja la vista informativa, conservando un punto de entrada comprobable."""
    foreground = (245, 245, 245)
    font = font or pygame.font.SysFont("Tahoma", 12)
    heading_font = heading_font or pygame.font.SysFont("Tahoma", 22, bold=True)
    width, height = screen.get_size()
    panel = pygame.Rect(24, 112, width - 48, height - 182)
    pygame.draw.rect(screen, (62, 63, 66), panel)
    pygame.draw.line(screen, (175, 176, 178), panel.topleft, (panel.right - 1, panel.top), 2)
    pygame.draw.line(screen, (175, 176, 178), panel.topleft, (panel.left, panel.bottom - 1), 2)
    lines = ["Visualizador de modelos 3D · Versión 1.0.0",
             "Visualiza archivos OBJ y sus técnicas de sombreado mediante renderizado por software.",
             "Desarrollo de software académico para Computación Gráfica e Interacción Humano-Computadora.",
             "UNAM · Facultad de Ingeniería · Semestre 2027-1 · Grupo 5",
             "Integrantes · Edgar Mendoza Rebollar · Jose Eduardo Martinez Garcia",
             "Repositorio · https://github.com/mredgar9/visualizador-de-modelos-3D",
             "Contacto · joseeduardo.unam.1312@gmail.com · 5519758790",
             "Licencias · Python, NumPy y Pygame. Revisar sus licencias oficiales para distribución.",
             "Privacidad · Los modelos se procesan localmente; la aplicación no recopila ni envía datos.",
             "IA · No se utiliza IA durante el funcionamiento del programa."]
    y = panel.y + 62
    for line in lines:
        screen.blit(font.render(line, True, foreground), (panel.x + 22, y))
        y += max(24, font.get_linesize() + 7)
    back_button = pygame.Rect(panel.x + 18, panel.bottom - 52, 190, 34)
    pygame.draw.rect(screen, (91, 92, 95), back_button)
    pygame.draw.line(screen, (175, 176, 178), back_button.topleft, (back_button.right - 1, back_button.top), 1)
    pygame.draw.line(screen, (52, 53, 55), back_button.bottomleft, back_button.bottomright, 1)
    back = font.render("Regresar (Backspace)", True, foreground)
    screen.blit(back, back.get_rect(center=back_button.center))
    return back_button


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
    renderer = Renderer(640, 480, cache_bytes=64 * 1024 * 1024)
    ui = VisualizerUI(root, mesh, model_path)
    view = look_at([0, 0, 3.5], [0, 0, 0])
    projection = perspective(np.radians(45), 640 / 480, 0.1, 100)
    clock = pygame.time.Clock()
    mode, playing, lighting, elapsed = MODES.index("Phong"), True, True, 0.0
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
                    renderer.clear_cache()
            elif isinstance(action, str) and action.startswith("mode:"):
                mode = int(action.split(":")[1])

        if not running:
            break
        screen = ui.draw(mode, playing, lighting, elapsed, clock.get_fps())
        if ui.page == "viewer":
            pixels = renderer.render(mesh, pose(elapsed), view, projection, MODES[mode], lighting)
            if ui.viewport.size == (renderer.width, renderer.height):
                pygame.surfarray.blit_array(screen.subsurface(ui.viewport), pixels.transpose(1, 0, 2))
            else:
                scaled = pygame.transform.smoothscale(pygame.surfarray.make_surface(pixels.transpose(1, 0, 2)), ui.viewport.size)
                screen.blit(scaled, ui.viewport)
            ui.draw_tooltip_overlay()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
