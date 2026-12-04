# Visualizador de modelos 3D

**Versión:** 1.0.0  

**Proyecto:** Proyecto Final CGeIHC, Grupo 5

**Institución:** UNAM, Facultad de Ingeniería

**Repositorio:** [mredgar9/visualizador-de-modelos-3D](https://github.com/mredgar9/visualizador-de-modelos-3D)

Aplicación de escritorio para cargar modelos OBJ y observarlos con renderizado 3D por software. Está dirigida a estudiantes que quieran explorar las etapas del pipeline gráfico y comparar técnicas básicas de sombreado.

El programa implementa transformaciones de objeto, mundo, cámara y recorte, rasterización por CPU a 640×480, z-buffer, cinco modos de visualización y animación en bucle. Al pausar, conserva el último cuadro y evita volver a calcular el modelo. No usa OpenGL ni motores gráficos 3D. No carga texturas ni materiales MTL, no representa transparencia ni sombras, y no triangula correctamente polígonos cóncavos.

## Manual de usuario

La guía ilustrada de instalación, navegación, controles, cambio de modelos y solución de problemas está en [docs/MANUAL_USUARIO.md](docs/MANUAL_USUARIO.md). Incluye capturas de la ventana principal, selector y confirmación de modelos, y pantalla de información.

## Requisitos y ejecución

Se requiere Python 3.12 y una sesión de escritorio con soporte para abrir ventanas Pygame. Hay paquetes para Windows, Linux y macOS. No se necesita cuenta, registro ni conexión a internet para ejecutar el visualizador. Internet solo puede ser necesario al instalar dependencias por primera vez.

Ejecuta los comandos desde la raíz del repositorio, donde están `requirements.txt` y `src/`.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/main.py
```

Para cargar un OBJ específico, reemplaza la ruta con la ubicación del archivo:

```powershell
.\.venv\Scripts\python.exe src/main.py "models\nave_18.obj"
```

### Linux y macOS (terminal)

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python src/main.py
```

Para cargar un OBJ específico:

```bash
./.venv/bin/python src/main.py "models/nave_18.obj"
```

La botella de prueba puede regenerarse con `src/generate_bottle.py`. Los comandos completos para regenerarla y verificar el proyecto también están en el manual.

## Funcionalidad

- Carga de OBJ con vértices, normales opcionales, caras convexas e índices positivos o negativos.
- Modos Wireframe, Lambert, Gouraud, Phong y Blinn-Phong.
- Animación de 120 poses en un ciclo de cinco segundos, con giro en los tres ejes.
- Controles gráficos para visualización, animación, reinicio e iluminación.
- Selector gráfico de los archivos `.obj` en `models/`, con confirmación antes de cambiar.
- Pantalla de información con datos académicos, integrantes, repositorio y contacto.

## Documentación técnica

### Tecnologías y dependencias

- Python 3.12
- NumPy para operaciones vectoriales y matriciales.
- Pygame para la interfaz 2D, eventos y presentación de imágenes.
- Renderizado 3D implementado en CPU. No se utiliza base de datos, API externa ni variables de entorno.
- Minecraftia se distribuye en `assets/fonts/` y se carga localmente para el texto de la interfaz. Consulta el archivo de licencia/créditos incluido junto a la fuente.

### Arquitectura

`src/main.py` conecta la interfaz, la animación y el renderizador. `src/user_interface.py` contiene ventanas, botones y navegación. `src/obj_loader.py` interpreta la malla. `src/math3d.py` implementa transformaciones. `src/renderer.py` aplica recorte y controla la rasterización, que se apoya en `src/raster_batch.py`. Los modelos de iluminación se encuentran separados en `src/lighting/`. `src/animation.py` proporciona las poses.

El pipeline combina las matrices como `P · V · M`, recorta polígonos en coordenadas homogéneas, proyecta a pantalla y rasteriza triángulos mediante coordenadas baricéntricas. El z-buffer conserva el fragmento más cercano y la corrección de perspectiva interpola posición, normal y color. Estos pasos están separados entre `src/renderer.py` y `src/raster_batch.py`; la interfaz no contiene los algoritmos de sombreado.

### Estructura del repositorio

```text
.
├── assets/fonts/          Fuente Minecraftia y créditos
├── docs/
│   ├── capturas/          Imágenes del manual
│   └── MANUAL_USUARIO.md
├── models/                Modelos OBJ de ejemplo
├── src/
│   ├── lighting/          Modelos de iluminación
│   ├── tests/             Pruebas automatizadas
│   ├── animation.py
│   ├── main.py
│   ├── math3d.py
│   ├── obj_loader.py
│   ├── raster_batch.py
│   ├── renderer.py
│   └── user_interface.py
├── requirements.txt
└── README.md
```

### Ejecutar pruebas y benchmark

Desde el entorno virtual y la raíz del repositorio:

```powershell
python -m pip check
python -m compileall -q src
python -m unittest discover -s src/tests -v
python src/main.py --help
python src/benchmark.py --help
```

En Linux y macOS, cambia `python` por `./.venv/bin/python`. Para medir el renderizador a 640×480 se puede ejecutar `python src/benchmark.py --output benchmark-results.json`. El benchmark mide solo el renderizado por CPU, sin la interfaz, la presentación de pantalla ni el límite de cuadros; por eso no certifica por sí solo los FPS de la aplicación completa.

La medición guardada en `benchmark-results.json` usa `models/botella.obj` (896 triángulos) y 24 muestras por modo. En ese equipo, Phong registró cerca de 11.9 FPS y Blinn-Phong 11.4 FPS con iluminación, por debajo del objetivo de 24 FPS. Los resultados dependen del modelo y del equipo; el proyecto conserva la resolución completa de 640×480 para mantener el detalle visual.

### Publicación y respaldos

El proyecto se distribuye como código fuente en GitHub. No hay instalador, publicación automática, base de datos ni servicios remotos configurados. Para respaldar el trabajo, conserva el repositorio y cualquier modelo OBJ propio. Antes de publicar cambios, ejecuta las pruebas indicadas arriba.

## Uso de IA

Se utilizaron herramientas de IA como apoyo al desarrollo y a la documentación. Las funciones del programa no usan IA, no envían modelos ni datos a proveedores externos y no tienen costos de uso de IA. El código y las instrucciones deben revisarse y probarse en el equipo donde se vaya a presentar.

## Contacto y soporte

- Jose Eduardo Martinez Garcia: [joseeduardo.unam.1312@gmail.com](mailto:joseeduardo.unam.1312@gmail.com)
- Edgar Mendoza Rebollar: [edgar.mendoza@ingenieria.unam.edu](mailto:edgar.mendoza@ingenieria.unam.edu)
- Correo alternativo de Edgar: [mredgar@comunidad.unam.mx](mailto:mredgar@comunidad.unam.mx)
- Teléfono: 5519758790

## Seguridad, privacidad y licencias

El programa carga y procesa localmente los archivos OBJ seleccionados. No solicita cuentas, no recopila datos personales ni realiza transmisiones de red durante su uso normal. Los correos y el teléfono publicados en la pantalla informativa son datos de contacto proporcionados por el equipo del proyecto.

Las dependencias declaradas son NumPy y Pygame. La fuente Minecraftia tiene sus propios créditos y condiciones, incluidos en `assets/fonts/`. Revisa los términos de cada dependencia y fuente antes de redistribuir el proyecto. No se incluyen términos de servicio ni una política legal formal para distribución comercial.

## Mantenimiento

### Historial

- **1.0.0:** visualizador por software, cinco modos, animación, selector de modelos OBJ, interfaz gráfica e información del proyecto.

### Límites y mejoras posibles

- El renderizado por CPU no alcanza 24 FPS en todos los modos y modelos. Si tarda más de 41.7 ms en producir un cuadro, la animación puede saltar poses; consulta `benchmark-results.json` y vuelve a medir en el equipo de presentación.
- El lector está pensado para OBJ sencillos. Ignora UV, materiales MTL y grupos; la triangulación en abanico requiere polígonos convexos.
- No se implementan sombras ni transparencia.
- Las pruebas automatizadas validan cálculos y flujos simulados. La interacción visual y el rendimiento deben comprobarse en una sesión gráfica real.
