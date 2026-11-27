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
    pygame.display.set_caption('Botella 3D | Renderizado por software')
    font=pygame.font.SysFont('Arial',18)
    renderer=Renderer(640,480)
    view=look_at([0,0,3.5],[0,0,0])
    projection=perspective(np.radians(45),640/480,.1,100)
    clock=pygame.time.Clock()
    mode=3; active=True; lit=True; elapsed=0.; running=True
    buttons=[(pygame.Rect(660,70+i*44,225,34),label) for i,label in enumerate(MODES)]
    buttons += [(pygame.Rect(660,310,225,34),'Animacion [Espacio]'),(pygame.Rect(660,354,225,34),'Iluminacion [L]'),(pygame.Rect(660,398,225,34),'Reiniciar [R]')]
    while running:
        dt=clock.tick(24)/1000
        for event in pygame.event.get():
            action=None
            if event.type==pygame.QUIT: running=False
            elif event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: running=False
                elif pygame.K_1<=event.key<=pygame.K_5: action=event.key-pygame.K_1
                elif event.key==pygame.K_SPACE: action=5
                elif event.key==pygame.K_l: action=6
                elif event.key==pygame.K_r: action=7
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                for i,(rect,_) in enumerate(buttons):
                    if rect.collidepoint(event.pos): action=i
            if action is not None:
                if action<5: mode=action
                elif action==5: active=not active
                elif action==6: lit=not lit
                elif action==7: elapsed=0
        if active: elapsed=(elapsed+dt)%5
        pixels=renderer.render(mesh,pose(elapsed),view,projection,MODES[mode],lit)
        screen.fill((24,30,42))
        pygame.surfarray.blit_array(screen.subsurface((10,60,640,480)),pixels.transpose(1,0,2))
        screen.blit(font.render('VISUALIZADOR 3D | Botella | Python + NumPy + Pygame',True,(225,235,245)),(15,18))
        for i,(rect,label) in enumerate(buttons):
            selected=i==mode or (i==5 and active) or (i==6 and lit)
            pygame.draw.rect(screen,(35,110,140) if selected else (48,58,75),rect,border_radius=5)
            screen.blit(font.render(label,True,(240,245,250)),(rect.x+8,rect.y+6))
        status=f'{MODES[mode]} | Cuadro {int(elapsed*24)%120+1}/120 | FPS reales: {clock.get_fps():.1f}'
        screen.blit(font.render(status,True,(190,205,220)),(15,560))
        pygame.display.flip()
    pygame.quit()

if __name__=='__main__':
    main()
