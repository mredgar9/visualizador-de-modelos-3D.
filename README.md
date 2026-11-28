# Visualizador de Modelos 3D

Se deberá implementar en Python un visualizador de modelos 3D. El modelo 3D de prueba será una botella de agua de uso diario.

## Instalación y ejecución

El visualizador puede ejecutarse en Windows, Linux y macOS. Usa Python 3.12 para seguir estos pasos. Ejecuta los comandos desde la raíz del repositorio, donde están `requirements.txt` y `src/`, en una sesión gráfica que permita a Pygame abrir una ventana.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/main.py
```

Para otro OBJ: `.\.venv\Scripts\python.exe src/main.py "ruta/modelo.obj"`.
Para regenerar la botella: `.\.venv\Scripts\python.exe src/generate_bottle.py`.
Para verificar: `.\.venv\Scripts\python.exe -m unittest discover -s src/tests -v`.

### Linux y macOS (terminal)

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python src/main.py
```

Para abrir otro OBJ:

```bash
./.venv/bin/python src/main.py "ruta/modelo.obj"
```

Para regenerar la botella y ejecutar las pruebas:

```bash
./.venv/bin/python src/generate_bottle.py
./.venv/bin/python -m unittest discover -s src/tests -v
```

## Controles

Botones o teclas 1–5 seleccionan el modo. Espacio pausa/reanuda, L activa/desactiva iluminación, R reinicia y Escape sale. Los modos son alternativas mutuamente excluyentes. Wireframe muestra también aristas traseras.

## Organización

El código y las pruebas se encuentran en `src/`. Los modelos permanecen en `models/`; el README y `requirements.txt` están en la raíz. Ejecuta los comandos desde la raíz del proyecto.

## Archivos, en orden de estudio

1. `src/math3d.py`: normalización, rotaciones, vista, perspectiva y transformación de normales.
2. `src/obj_loader.py`: lectura OBJ, triangulación en abanico y normales suaves de respaldo.
3. `src/lighting/common.py`, `lambert.py`, `gouraud.py`, `phong.py`, `blinn_phong.py`: material y modelos.
4. `src/animation.py`: 120 matrices de pose.
5. `src/renderer.py`: recorte, rasterización, interpolación y profundidad.
6. `src/generate_bottle.py`: superficie de revolución cerrada; genera `models/botella.obj`.
7. `src/main.py`: interfaz y eventos, independiente del cálculo 3D.

## Pipeline para la presentación

- **Objeto:** coordenadas locales de la malla. El lector centra el modelo y normaliza su extensión máxima a 2 unidades.
- **Mundo:** la matriz M aplica la pose del objeto. Las rotaciones se aplican X, Y, Z: M = Rz Ry Rx.
- **Cámara:** V transforma mundo a coordenadas del observador. La cámara mira hacia -Z; calculamos posiciones, normales y luz en este mismo espacio. Las normales usan la inversa transpuesta.
- **Recorte:** P produce coordenadas homogéneas. Se recorta contra las seis desigualdades -w <= x,y,z <= w antes de dividir por w.
- **Proyección y pantalla:** dividimos por w para obtener NDC y convertimos a píxeles, invirtiendo Y porque la pantalla crece hacia abajo.
- **Rasterización:** coordenadas baricéntricas determinan los píxeles de cada triángulo. El z-buffer conserva la superficie más cercana. Los atributos se interpolan con corrección de perspectiva.

Convenciones: vectores columna, sistema de mano derecha, caras CCW vistas desde fuera. La ecuación completa es p_clip = P V M p_objeto. Los arrays guardan puntos en filas solo por comodidad de almacenamiento.

## Iluminación y sombreado

- **Wireframe:** dibuja las aristas sin rellenar.
- **Plano Lambert:** una normal geométrica y un color por triángulo. Difusa = max(N·L, 0), más ambiente. Permite apreciar las facetas.
- **Gouraud:** evalúa iluminación Phong en cada vértice e interpola los colores; puede perder brillos que caen dentro de un triángulo.
- **Phong:** interpola normales y posiciones, renormaliza y calcula iluminación por píxel. El brillo depende de max(R·V, 0)^32, donde R refleja L alrededor de N.
- **Blinn-Phong:** calcula por píxel el brillo usando H = normalizar(L+V), con max(N·H, 0)^64. Los exponentes elegidos aproximan tamaños de brillo comparables, sin ser equivalentes exactos.

Gouraud y Phong describen métodos de sombreado; Lambert, Phong y Blinn-Phong también nombran modelos de reflexión. La luz puntual está fija en espacio de cámara. No se implementan sombras ni transparencia, pues no las exige el enunciado.

## Animación y límites

120 poses uniformes cubren 5 segundos a 24 FPS; cada eje completa una vuelta. No se duplica la pose final: el módulo 120 vuelve al inicio. El reloj conserva la duración real y puede saltar poses si la computadora no alcanza 24 FPS; la interfaz muestra los FPS reales. El rendimiento depende de la malla y del equipo.

OBJ simple: vértices, normales opcionales, caras convexas e índices positivos o negativos. Se ignoran UV, materiales y grupos. No admite triangulación correcta de polígonos cóncavos. Mallas grandes pueden ser lentas. Las normales generadas suavizan también la tapa. Si falla la carga, se genera un archivo de respaldo sin sobrescribir el modelo solicitado.

Solo se usan NumPy para matemáticas y Pygame para presentación 2D y eventos. Todo el renderizado 3D se realiza en CPU sin OpenGL ni motores 3D.
