# Visualizador de botella 3D

## Instalaci?n y ejecuci?n (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Para otro OBJ: `.\.venv\Scripts\python.exe main.py "ruta/modelo.obj"`.
Para regenerar la botella: `.\.venv\Scripts\python.exe generate_bottle.py`.
Para verificar: `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.

Botones o teclas 1?5 seleccionan el modo. Espacio pausa/reanuda, L activa/desactiva iluminaci?n, R reinicia y Escape sale. Los modos son alternativas mutuamente excluyentes. Wireframe muestra tambi?n aristas traseras.

## Archivos, en orden de estudio

1. `math3d.py`: normalizaci?n, rotaciones, vista, perspectiva y transformaci?n de normales.
2. `obj_loader.py`: lectura OBJ, triangulaci?n en abanico y normales suaves de respaldo.
3. `lighting/common.py`, `lambert.py`, `gouraud.py`, `phong.py`, `blinn_phong.py`: material y modelos.
4. `animation.py`: 120 matrices de pose.
5. `renderer.py`: recorte, rasterizaci?n, interpolaci?n y profundidad.
6. `generate_bottle.py`: superficie de revoluci?n cerrada; genera `models/botella.obj`.
7. `main.py`: interfaz y eventos, independiente del c?lculo 3D.

## Pipeline para la presentaci?n

- **Objeto:** coordenadas locales de la malla. El lector centra el modelo y normaliza su extensi?n m?xima a 2 unidades.
- **Mundo:** la matriz M aplica la pose del objeto. Las rotaciones se aplican X, Y, Z: M = Rz Ry Rx.
- **C?mara:** V transforma mundo a coordenadas del observador. La c?mara mira hacia ?Z; calculamos posiciones, normales y luz en este mismo espacio. Las normales usan la inversa transpuesta.
- **Recorte:** P produce coordenadas homog?neas. Se recorta contra las seis desigualdades ?w ? x,y,z ? w antes de dividir por w.
- **Proyecci?n y pantalla:** dividimos por w para obtener NDC y convertimos a p?xeles, invirtiendo Y porque la pantalla crece hacia abajo.
- **Rasterizaci?n:** coordenadas baric?ntricas determinan los p?xeles de cada tri?ngulo. El z-buffer conserva la superficie m?s cercana. Los atributos se interpolan con correcci?n de perspectiva.

Convenciones: vectores columna, sistema de mano derecha, caras CCW vistas desde fuera. La ecuaci?n completa es p_clip = P V M p_objeto. Los arrays guardan puntos en filas solo por comodidad de almacenamiento.

## Iluminaci?n y sombreado

- **Wireframe:** dibuja las aristas sin rellenar.
- **Plano Lambert:** una normal geom?trica y un color por tri?ngulo. Difusa = max(N?L, 0), m?s ambiente. Permite apreciar las facetas.
- **Gouraud:** eval?a iluminaci?n Phong en cada v?rtice e interpola los colores; puede perder brillos que caen dentro de un tri?ngulo.
- **Phong:** interpola normales y posiciones, renormaliza y calcula iluminaci?n por p?xel. El brillo depende de max(R?V, 0)^32, donde R refleja L alrededor de N.
- **Blinn-Phong:** calcula por p?xel el brillo usando H = normalizar(L+V), con max(N?H, 0)^64. Los exponentes elegidos aproximan tama?os de brillo comparables, sin ser equivalentes exactos.

Gouraud y Phong describen m?todos de sombreado; Lambert, Phong y Blinn-Phong tambi?n nombran modelos de reflexi?n. La luz puntual est? fija en espacio de c?mara. No se implementan sombras ni transparencia, pues no las exige el enunciado.

## Animaci?n y l?mites

120 poses uniformes cubren 5 segundos a 24 FPS; cada eje completa una vuelta. No se duplica la pose final: el m?dulo 120 vuelve al inicio. El reloj conserva la duraci?n real y puede saltar poses si la computadora no alcanza 24 FPS; la interfaz muestra los FPS reales. El rendimiento depende de la malla y del equipo.

OBJ simple: v?rtices, normales opcionales, caras convexas e ?ndices positivos o negativos. Se ignoran UV, materiales y grupos. No admite triangulaci?n correcta de pol?gonos c?ncavos. Mallas grandes pueden ser lentas. Las normales generadas suavizan tambi?n la tapa. Si falla la carga, se genera un archivo de respaldo sin sobrescribir el modelo solicitado.

Solo se usan NumPy para matem?ticas y Pygame para presentaci?n 2D y eventos. Todo el renderizado 3D se realiza en CPU sin OpenGL ni motores 3D.
