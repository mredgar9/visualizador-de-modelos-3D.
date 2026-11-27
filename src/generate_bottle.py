"""Genera una botella cerrada por revoluci?n alrededor del eje Y."""
from pathlib import Path
import math

def generate(path=None, segments=32):
    path = Path(path) if path else Path(__file__).resolve().parent.parent/'models'/'botella.obj'
    if segments < 3: raise ValueError('Se requieren al menos tres segmentos')
    # Perfil (altura, radio): fondo, cuerpo, hombro, cuello y tapa.
    profile = [(0,.34),(.06,.39),(.15,.40),(.35,.40),(.55,.38),(.75,.40),(1.05,.40),(1.35,.40),(1.5,.36),(1.67,.22),(1.75,.15),(1.9,.15),(1.91,.18),(2.04,.18)]
    vertices = [(r*math.cos(2*math.pi*j/segments),y,r*math.sin(2*math.pi*j/segments)) for y,r in profile for j in range(segments)]
    faces=[]
    for k in range(len(profile)-1):
        for j in range(segments):
            a=k*segments+j; b=k*segments+(j+1)%segments; c=a+segments; d=b+segments
            faces.extend([(a,c,b),(b,c,d)])
    bottom=len(vertices); vertices.append((0,profile[0][0],0))
    top=len(vertices); vertices.append((0,profile[-1][0],0))
    offset=(len(profile)-1)*segments
    for j in range(segments):
        nxt=(j+1)%segments
        faces.extend([(bottom,j,nxt),(top,offset+nxt,offset+j)])
    path.parent.mkdir(parents=True,exist_ok=True)
    lines=['# Botella procedural: unidades arbitrarias, eje vertical Y']
    lines += ['v '+' '.join(f'{x:.8f}' for x in v) for v in vertices]
    lines += ['f '+' '.join(str(x+1) for x in f) for f in faces]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return path

if __name__ == '__main__':
    print(generate())
