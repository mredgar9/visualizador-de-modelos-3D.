"""Interfaz Pygame independiente de las transformaciones y el renderizado 3D."""
from pathlib import Path

import pygame


BG = (31, 32, 35)
PANEL = (62, 63, 66)
BUTTON = (91, 92, 95)
HOVER = (113, 115, 119)
WHITE = (245, 245, 245)
MODES = ["Wireframe", "Lambert", "Gouraud", "Phong", "Blinn-Phong"]
DESCRIPTIONS = [
    "Muestra las aristas de la malla.",
    "Ilumina cada cara de forma plana.",
    "Interpola el color calculado en los vértices.",
    "Calcula la iluminación por píxel.",
    "Calcula el brillo con el vector medio.",
]


def pixel_font(size, bold=False):
    """Usa Minecraftia del proyecto, con el tamaño recomendado por su autor."""
    font_path = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "Minecraftia-Regular.ttf"
    return pygame.font.Font(str(font_path), 24 if size >= 24 else 12)


class VisualizerUI:
    def __init__(self, project_root, mesh, model_path):
        self.project_root = Path(project_root)
        self.models_dir = self.project_root / "models"
        self.model_path = Path(model_path)
        self.mesh = mesh
        self.page = "viewer"
        self.pending_model = None
        self.width, self.height = 1040, 680
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        pygame.display.set_caption("Visualizador de modelos 3D")
        self.font = pixel_font(16)
        self.small = pixel_font(12)
        self.title = pixel_font(24)
        # Debe coincidir con la resolución de Renderer en main.py.
        self.viewport = pygame.Rect(20, 110, 640, 480)
        self.more_open = False
        self.hits = []
        self.tooltip = None
        self.selected = 0
        self._animation_paused = False
        self._light_on = True
        self.error_message = ""
        self._build_buttons()

    def _build_buttons(self):
        self.hits = []
        self.hits.extend((pygame.Rect(830 + i % 2 * 165, 190 + i // 2 * 100, 155, 82), f"mode:{i}") for i in range(5))
        self.hits.extend([
            (pygame.Rect(850, 500, 65, 60), "animation"),
            (pygame.Rect(935, 500, 65, 60), "reset"),
            (pygame.Rect(1020, 500, 65, 60), "light"),
            (pygame.Rect(850, 610, 140, 55), "models"),
            (pygame.Rect(1010, 610, 140, 55), "information"),
            (pygame.Rect(30, 770, 130, 40), "quit"),
        ])

    def _button(self, rect, label, active=False):
        hovering = rect.collidepoint(pygame.mouse.get_pos())
        base = (132, 133, 135) if hovering else BUTTON
        shadow = pygame.Rect(rect.x + 2, rect.y + 3, rect.width, rect.height)
        pygame.draw.rect(self.screen, (28, 29, 31), shadow)
        pygame.draw.rect(self.screen, base, rect)
        pygame.draw.line(self.screen, (175, 176, 178), rect.topleft, (rect.right - 1, rect.top), 1)
        pygame.draw.line(self.screen, (175, 176, 178), rect.topleft, (rect.left, rect.bottom - 1), 1)
        pygame.draw.line(self.screen, (52, 53, 55), (rect.left, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), 1)
        pygame.draw.line(self.screen, (52, 53, 55), (rect.right - 1, rect.top), (rect.right - 1, rect.bottom - 1), 1)
        if active:
            pygame.draw.rect(self.screen, (220, 220, 220), rect, 2)
        text = self.font.render(label, True, WHITE)
        if "\n" in label:
            top, bottom = label.split("\n", 1)
            self.screen.blit(self.font.render(top, True, WHITE), self.font.render(top, True, WHITE).get_rect(center=(rect.centerx, rect.centery - 9)))
            self.small and self.screen.blit(self.small.render(bottom, True, WHITE), self.small.render(bottom, True, WHITE).get_rect(center=(rect.centerx, rect.centery + 11)))
        else:
            self.screen.blit(text, text.get_rect(center=rect.center))

    def draw(self, mode=3, animation_active=True, lighting_active=True, elapsed=0, fps=0):
        self.selected = mode
        self._animation_paused = not animation_active
        self._light_on = lighting_active
        self.screen.fill(BG)
        self.width, self.height = self.screen.get_size()
        self.viewport.topleft = (20, 110)
        self.viewport.size = (min(640, max(260, self.width - 380)), min(480, max(220, self.height - 180)))
        self.screen.blit(self.title.render("Visualizador de modelos 3D", True, WHITE), (30, 24))
        self.screen.blit(self.font.render("Proyecto Final CGeIHC", True, (190, 192, 196)), (32, 70))
        self.tooltip = None
        if self.page == "viewer":
            self._draw_viewer()
        elif self.page == "models":
            self._draw_models()
        elif self.page == "confirm":
            self._draw_confirm()
        else:
            self._draw_information()
        if self.error_message:
            self.screen.blit(self.small.render(self.error_message, True, WHITE), (40, 700))
        if self.page == "viewer" and mode == MODES.index("Phong") and animation_active and getattr(self, "test_mode", False):
            return self.screen
        return self.screen

    def draw_tooltip_overlay(self):
        if self.tooltip:
            self._draw_tooltip(*self.tooltip)

    def _draw_viewer(self):
        pygame.draw.rect(self.screen, (0, 0, 0), self.viewport)
        panel_x = min(self.viewport.right + 16, self.width - 310)
        panel_w = max(290, self.width - panel_x - 18)
        visual_panel = pygame.Rect(panel_x, self.viewport.y, panel_w, self.viewport.height)
        pygame.draw.rect(self.screen, PANEL, visual_panel)
        pygame.draw.line(self.screen, (175, 176, 178), visual_panel.topleft, (visual_panel.right - 1, visual_panel.top), 2)
        pygame.draw.line(self.screen, (175, 176, 178), visual_panel.topleft, (visual_panel.left, visual_panel.bottom - 1), 2)
        self.screen.blit(self.font.render("Visualización", True, WHITE), (panel_x + 18, 124))
        self.hits = []
        grid_left = panel_x + 16
        grid_top = 160
        grid_width = panel_w - 32
        cell_w = (grid_width - 20) // 2
        cell_h = 90
        row_gap = 22
        for i, (name, description) in enumerate(zip(MODES, DESCRIPTIONS)):
            col, row = i % 2, i // 2
            rect = pygame.Rect(grid_left + col * (cell_w + 20), grid_top + row * (cell_h + row_gap), cell_w, cell_h)
            self.hits.append((rect, f"mode:{i}"))
            self._button(rect, name, i == self.selected)
            number = self.small.render(f"({i + 1})", True, WHITE)
            self.screen.blit(number, number.get_rect(center=(rect.centerx, rect.y + 66)))
            if rect.collidepoint(pygame.mouse.get_pos()):
                self.tooltip = (pygame.mouse.get_pos(), description)
        controls_y = self.viewport.bottom + 14
        control_panel = pygame.Rect(self.viewport.x, controls_y, self.viewport.width, 68)
        pygame.draw.rect(self.screen, PANEL, control_panel)
        pygame.draw.line(self.screen, (175, 176, 178), control_panel.topleft, (control_panel.right - 1, control_panel.top), 2)
        pygame.draw.line(self.screen, (175, 176, 178), control_panel.topleft, (control_panel.left, control_panel.bottom - 1), 2)
        labels = ["Animación: reproducir o pausar", "Reiniciar animación", "Alternar iluminación"]
        control_size = 60
        control_gap = 28
        group_width = 4 * control_size + 3 * control_gap
        control_left = self.viewport.centerx - group_width // 2
        control_left = max(self.viewport.left + 8, control_left)
        self.hits.extend((pygame.Rect(control_left + i * (control_size + control_gap), controls_y + 7, control_size, 52), key) for i, key in enumerate(("animation", "reset", "light")))
        for i, hint in enumerate(labels):
            rect = pygame.Rect(control_left + i * (control_size + control_gap), controls_y + 7, control_size, 52)
            self._button(rect, "", i == 0 and self._animation_paused or i == 2 and self._light_on)
            self._draw_icon(rect, i, self._animation_paused, self._light_on)
            if rect.collidepoint(pygame.mouse.get_pos()):
                self.tooltip = (pygame.mouse.get_pos(), hint)
        dots = pygame.Rect(control_left + 3 * (control_size + control_gap), controls_y + 7, control_size, 52)
        self.hits.append((dots, "more"))
        self._button(dots, "...", self.more_open)
        if self.more_open:
            model_btn = pygame.Rect(dots.right + 8, controls_y + 7, 112, 52)
            info_btn = pygame.Rect(model_btn.right + 8, model_btn.y, 105, 52)
            self.hits.extend([(model_btn, "models"), (info_btn, "information")])
            self._button(model_btn, "Modelos")
            self._button(info_btn, "Info")
        quit_rect = pygame.Rect(self.width - 150, self.height - 52, 130, 38)
        self.hits.append((quit_rect, "quit"))
        self._button(quit_rect, "Salir\n[Esc]")

    def _draw_icon(self, rect, kind, paused, light_on):
        color = WHITE
        cx, cy = rect.center
        if kind == 0:
            if paused:
                pygame.draw.polygon(self.screen, color, [(cx - 8, cy - 11), (cx - 8, cy + 11), (cx + 11, cy)])
            else:
                pygame.draw.rect(self.screen, color, (cx - 9, cy - 11, 6, 22))
                pygame.draw.rect(self.screen, color, (cx + 3, cy - 11, 6, 22))
        elif kind == 1:
            pygame.draw.arc(self.screen, color, (cx - 13, cy - 13, 26, 26), 0.5, 5.8, 3)
            pygame.draw.polygon(self.screen, color, [(cx + 10, cy - 13), (cx + 13, cy - 3), (cx + 3, cy - 7)])
        else:
            pygame.draw.circle(self.screen, color, (cx, cy - 3), 10, 0 if light_on else 2)
            pygame.draw.line(self.screen, color, (cx - 5, cy + 7), (cx + 5, cy + 7), 2)
            pygame.draw.line(self.screen, color, (cx - 4, cy + 11), (cx + 4, cy + 11), 2)
            if light_on:
                for dx, dy in ((0,-17),(0,17),(-16,0),(16,0),(-12,-12),(12,12),(-12,12),(12,-12)):
                    pygame.draw.line(self.screen, color, (cx + dx, cy + dy), (cx + round(dx*1.25), cy + round(dy*1.25)), 2)

    def draw_viewer_overlay(self, mode, animation_active, lighting_active, elapsed, fps):
        self.selected = mode
        self._animation_paused = not animation_active
        self._light_on = lighting_active
        self.screen.blit(self.small.render(f"{MODES[mode]} | {fps:.1f} FPS", True, WHITE), (815, 550))

    def _draw_tooltip(self, position, text):
        surface = self.small.render(text, True, WHITE)
        rect = surface.get_rect(topleft=(position[0] + 14, position[1] + 12)).inflate(18, 12)
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        panel.fill((115, 117, 120, 220))
        self.screen.blit(panel, rect)
        self.screen.blit(surface, (rect.x + 9, rect.y + 6))

    def _draw_models(self):
        title = self.title.render("Cambiar modelo", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(self.width // 2, 142)))
        files = sorted(self.models_dir.glob("*.obj"))
        self.hits = []
        list_width = min(self.width - 100, 700)
        list_height = self.height - 290
        self.model_list = pygame.Rect((self.width - list_width) // 2, 190, list_width, list_height)
        pygame.draw.rect(self.screen, PANEL, self.model_list)
        self._draw_scrollbar(files)
        visible = max(1, (self.model_list.height - 24) // 58)
        self.model_scroll = min(getattr(self, "model_scroll", 0), max(0, len(files) - visible))
        for row, path in enumerate(files[self.model_scroll:self.model_scroll + visible]):
            rect = pygame.Rect(self.model_list.x + 12, self.model_list.y + 12 + row * 58, self.model_list.width - 40, 48)
            self.hits.append((rect, f"select:{path}"))
            self._button(rect, path.stem, path.resolve() == self.model_path.resolve())
        back = pygame.Rect((self.width - 180) // 2, self.height - 65, 180, 45)
        self.hits.append((back, "back"))
        self._button(back, "Regresar (Backspace)")

    def _draw_scrollbar(self, files):
        track = pygame.Rect(self.model_list.right - 20, self.model_list.y + 10, 10, self.model_list.height - 20)
        pygame.draw.rect(self.screen, (82, 83, 86), track)
        visible = max(1, (self.model_list.height - 24) // 58)
        if len(files) > visible:
            thumb_h = max(24, track.height * visible // len(files))
            max_scroll = len(files) - visible
            thumb_y = track.y + (track.height - thumb_h) * getattr(self, "model_scroll", 0) // max_scroll
            pygame.draw.rect(self.screen, (180, 181, 183), (track.x, thumb_y, track.width, thumb_h))

    def _draw_confirm(self):
        card = pygame.Rect(self.width // 2 - 290, self.height // 2 - 155, 580, 310)
        pygame.draw.rect(self.screen, PANEL, card)
        pygame.draw.line(self.screen, (175, 176, 178), card.topleft, (card.right - 1, card.top), 2)
        pygame.draw.line(self.screen, (175, 176, 178), card.topleft, (card.left, card.bottom - 1), 2)
        heading = self.title.render("Confirmar cambio", True, WHITE)
        self.screen.blit(heading, heading.get_rect(center=(card.centerx, card.y + 62)))
        label = self.pending_model.stem if self.pending_model else "modelo"
        prompt = self.font.render(f"¿Cargar {label}?", True, WHITE)
        self.screen.blit(prompt, prompt.get_rect(center=(card.centerx, card.y + 126)))
        button_width, button_height, gap = 190, 58, 24
        left = card.centerx - (button_width * 2 + gap) // 2
        button_y = card.y + 190
        self.hits = [(pygame.Rect(left, button_y, button_width, button_height), "accept"),
                     (pygame.Rect(left + button_width + gap, button_y, button_width, button_height), "cancel")]
        self._button(self.hits[0][0], "Aceptar [Enter]")
        self._button(self.hits[1][0], "Cancelar")

    def _draw_information(self):
        panel = pygame.Rect(24, 115, self.width - 48, self.height - 135)
        pygame.draw.rect(self.screen, PANEL, panel)
        pygame.draw.line(self.screen, (175, 176, 178), panel.topleft, (panel.right - 1, panel.top), 2)
        pygame.draw.line(self.screen, (175, 176, 178), panel.topleft, (panel.left, panel.bottom - 1), 2)
        self.screen.blit(self.title.render("Información", True, WHITE), (42, 132))
        lines = ["Visualizador de modelos 3D · Versión 1.0.0",
                 "Visualiza archivos OBJ con cinco técnicas de sombreado mediante renderizado por software.",
                 "Desarrollado por Edgar Mendoza Rebollar y Jose Eduardo Martinez Garcia.",
                 "UNAM · Facultad de Ingeniería · Semestre 2027-1 · Grupo 5",
                 "Repositorio: https://github.com/mredgar9/visualizador-de-modelos-3D",
                 "Contacto: joseeduardo.unam.1312@gmail.com · Teléfono: 5519758790",
                 "Licencias: Python, NumPy y Pygame. Consulta sus licencias en sus sitios oficiales.",
                 "La aplicación procesa los modelos localmente y no recopila datos personales.",
                 "La IA no se utiliza durante el funcionamiento de la aplicación."]
        y = 190
        for line in lines:
            rendered = self.small.render(line, True, WHITE)
            self.screen.blit(rendered, (44, y))
            y += 34
        back = pygame.Rect(42, panel.bottom - 62, 180, 40)
        self.hits = [(back, "back")]
        self._button(back, "Regresar (Backspace)")

    def handle_event(self, event):
        if event.type == pygame.VIDEORESIZE:
            self.width, self.height = event.size
            self.screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
            return None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "quit"
            if self.page == "viewer":
                if event.key == pygame.K_BACKSPACE:
                    return None
                if event.key == pygame.K_SPACE:
                    return "toggle_animation"
                if event.key == pygame.K_r:
                    return "reset"
                if event.key == pygame.K_l:
                    return "toggle_lighting"
                if pygame.K_1 <= event.key <= pygame.K_5:
                    return f"mode:{event.key - pygame.K_1}"
            if self.page == "models":
                if event.key == pygame.K_BACKSPACE:
                    self.page = "viewer"
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
                    self.selected = (self.selected + 1) % max(len(self.hits), 1)
                    if event.key == pygame.K_DOWN and self.selected >= max(1, (self.model_list.height - 24) // 58):
                        self.model_scroll = min(self.model_scroll + 1, max(0, len(list(self.models_dir.glob("*.obj"))) - 1))
                    elif event.key == pygame.K_UP and self.selected == 0:
                        self.model_scroll = max(0, self.model_scroll - 1)
                elif event.key == pygame.K_RETURN and self.hits:
                    self._activate(self.hits[self.selected % len(self.hits)][1])
            elif self.page == "confirm" and event.key in (pygame.K_y, pygame.K_RETURN):
                return "load_model"
            elif self.page in ("confirm", "information") and event.key == pygame.K_BACKSPACE:
                self.page = "models" if self.page == "confirm" else "viewer"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.page == "models" and hasattr(self, "model_list") and self.model_list.collidepoint(event.pos):
                files = sorted(self.models_dir.glob("*.obj"))
                if event.button == 1 and event.pos[0] >= self.model_list.right - 24:
                    self.model_scroll = max(0, min(len(files) - 1, self.model_scroll + (1 if event.pos[1] > self.model_list.centery else -1)))
            for rect, action in self.hits:
                if rect.collidepoint(event.pos):
                    return self._activate(action)
        return None

    def draw_information(self):
        self.page = "information"
        self._draw_information()

    def _activate(self, action):
        if action.startswith("mode:"):
            self.selected = int(action.split(":")[1])
            return f"mode:{self.selected}"
        if action.startswith("select:"):
            self.pending_model = Path(action.split(":", 1)[1])
            self.page = "confirm"
        elif action == "accept":
            return "load_model"
        elif action in ("cancel", "back"):
            self.page = "models" if self.page == "confirm" else "viewer"
        elif action == "models":
            self.page = "models"
        elif action == "information":
            self.page = "information"
            self.more_open = False
        elif action == "more":
            self.more_open = not self.more_open
        elif action == "animation":
            return "toggle_animation"
        elif action == "light":
            return "toggle_lighting"
        return action

    def confirm_model(self):
        if self.pending_model is None:
            return False
        self.model_path = self.pending_model
        self.pending_model = None
        self.page = "viewer"
        return True
