"""Interfaz 2D; toda la geometr?a e iluminaci?n se calcula fuera de ella."""
import argparse
from pathlib import Path
import numpy as np
import pygame
from obj_loader import load_obj
from generate_bottle import generate
from renderer import Renderer, MODES
from math3d import look_at, perspective
from animation import pose

MODE_DESCRIPTIONS = {
    'Wireframe': 'Dibuja las aristas de la malla.',
    'Lambert': 'Ilumina cada cara de forma plana.',
    'Gouraud': 'Interpola el color de los vértices.',
    'Phong': 'Calcula el brillo por píxel.',
    'Blinn-Phong': 'Usa un vector medio para el brillo.',
}

def draw_information(screen, font, heading_font, back_button, close_button):
    foreground = (225, 235, 245)
    pygame.draw.rect(screen, (33, 42, 57), (15, 80, 870, 445), border_radius=8)
    sections = [
        ('Información del programa', heading_font, 105),
        ('Visualizador de archivos OBJ con cinco modos de visualización.', font, 144),
        ('Renderizado por software en Python con NumPy y Pygame.', font, 174),
        ('Desarrollo', heading_font, 230),
        ('UNAM', font, 272),
        ('Facultad de Ingeniería', font, 305),
        ('Semestre 2027-1', font, 338),
        ('Grupo 5', font, 371),
        ('Integrantes:', font, 404),
        ('Edgar Mendoza Rebollar', font, 437),
        ('Jose Eduardo Martinez Garcia', font, 470),
    ]
    for label, text_font, y in sections:
        screen.blit(text_font.render(label, True, foreground), (40, y))
    for rect, label, color in (
        (back_button, 'Volver', (48, 58, 75)),
        (close_button, 'Terminar programa [Esc]', (111, 47, 55)),
    ):
        pygame.draw.rect(screen, color, rect, border_radius=5)
        text = font.render(label, True, foreground)
        screen.blit(text, text.get_rect(center=rect.center))

def main():
    parser=argparse.ArgumentParser(description='Visualizador 3D por software')
    parser.add_argument('model',nargs='?',type=Path,default=Path(__file__).resolve().parent.parent/'models'/'botella.obj')
    args=parser.parse_args()
    try:
        mesh=load_obj(args.model)
    except (OSError,ValueError) as exc:
        print(f'No se pudo cargar el modelo: {exc}. Usando botella de respaldo.')
        mesh=load_obj(generate(Path(__file__).resolve().parent.parent/'models'/'botella_respaldo.obj'))
    pygame.init()
    screen=pygame.display.set_mode((900,600))
    pygame.display.set_caption('Visualizador de modelos 3D')
    font=pygame.font.SysFont('Arial',18)
    detail_font=pygame.font.SysFont('Arial',14)
    heading_font = pygame.font.SysFont(['Georgia', 'DejaVu Serif', 'serif'], 30, bold=True)
    header_title = heading_font.render('Visualizador de modelos 3D', True, (240, 245, 250))
    subtitle = font.render('Proyecto Final CGeIHC', True, (190, 205, 220))
    renderer=Renderer(640,480, cache_bytes=64 * 1024 * 1024)
    view=look_at([0,0,3.5],[0,0,0])
    projection=perspective(np.radians(45),640/480,.1,100)
    clock=pygame.time.Clock()
    mode=3; active=True; lit=True; elapsed=0.; running=True
    showing_information = False
    back_button = pygame.Rect(15, 545, 145, 35)
    close_button = pygame.Rect(660, 545, 225, 35)
    buttons = [pygame.Rect(660, 88 + i * 51, 225, 46) for i in range(len(MODES))]
    buttons += [pygame.Rect(660, 368 + i * 42, 225, 35) for i in range(5)]
    while running:
        dt=clock.tick(24)/1000
        if showing_information:
            dt = 0
        for event in pygame.event.get():
            action=None
            if event.type==pygame.QUIT or (
                event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE
            ):
                running=False
                break
            if showing_information:
                if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                    if close_button.collidepoint(event.pos):
                        running = False
                        break
                    if back_button.collidepoint(event.pos):
                        showing_information = False
                continue
            if event.type==pygame.KEYDOWN:
                if pygame.K_1<=event.key<=pygame.K_5: action=event.key-pygame.K_1
                elif event.key==pygame.K_SPACE: action=5
                elif event.key==pygame.K_l: action=6
                elif event.key==pygame.K_r: action=7
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                for i,rect in enumerate(buttons):
                    if rect.collidepoint(event.pos): action=i
            if action is not None:
                if action<5: mode=action
                elif action==5: active=not active
                elif action==6: lit=not lit
                elif action==7: elapsed=0
                elif action==8: showing_information=True
                elif action==9: running=False
        if not running:
            break
        screen.fill((24,30,42))
        screen.blit(header_title, (15, 8))
        screen.blit(subtitle, (15, 46))
        if showing_information:
            draw_information(screen, font, heading_font, back_button, close_button)
            pygame.display.flip()
            continue
        if active: elapsed=(elapsed+dt)%5
        pixels=renderer.render(mesh,pose(elapsed),view,projection,MODES[mode],lit)
        pygame.surfarray.blit_array(screen.subsurface((10,76,640,480)),pixels.transpose(1,0,2))
        screen.blit(font.render('Formas de visualización',True,(225,235,245)),(660,60))
        screen.blit(font.render('Controles',True,(225,235,245)),(660,343))
        animation_state = 'activa' if active else 'pausada'
        lighting_state = 'activa' if lit else 'desactivada'
        labels = [
            *(f'{label} [{i}]' for i, label in enumerate(MODES, 1)),
            f'Animación {animation_state} [Espacio]',
            f'Luz {lighting_state} [L]',
            'Reiniciar animación [R]',
            'Información',
            'Terminar programa [Esc]',
        ]
        for i,(rect,label) in enumerate(zip(buttons, labels)):
            selected=i==mode or (i==5 and active) or (i==6 and lit)
            background = (35, 110, 140) if selected else (48, 58, 75)
            if i == 9:
                background = (111, 47, 55)
            pygame.draw.rect(screen, background, rect, border_radius=5)
            button_label = font.render(label, True, (240, 245, 250))
            y = rect.y + 4 if i < len(MODES) else rect.centery - button_label.get_height() // 2
            screen.blit(button_label, (rect.x + 8, y))
            if i < len(MODES):
                description = detail_font.render(MODE_DESCRIPTIONS[MODES[i]], True, (225, 235, 245))
                screen.blit(description, (rect.x + 8, rect.y + 25))
        status=f'{MODES[mode]} | Cuadro {int(elapsed*24)%120+1}/120 | FPS reales: {clock.get_fps():.1f}'
        screen.blit(font.render(status,True,(190,205,220)),(15,568))
        pygame.display.flip()
    pygame.quit()

if __name__=='__main__':
    main()
