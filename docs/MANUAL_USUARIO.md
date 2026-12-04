# Manual de usuario

## Antes de empezar

Necesitas Python 3.12 y una computadora con Windows, Linux o macOS que pueda abrir una ventana gráfica. No se requiere registro ni conexión a internet para usar la aplicación. La conexión puede ser necesaria para descargar Python o las dependencias durante la instalación.

Sigue los pasos de instalación multiplataforma del [README](../README.md#requisitos-y-ejecución). Abre la aplicación desde la raíz del repositorio. Al iniciar sin argumentos se carga `models/botella.obj`.

Para salir desde cualquier vista, usa **Esc** o cierra la ventana. No hay inicio de sesión.

## Ventana principal

![Ventana principal en modo Phong](capturas/02-visualizador-modelo.png)

La zona negra muestra el modelo. El panel **Visualización** agrupa los cinco modos. Haz clic en un botón o usa las teclas numéricas **1–5**. Al mantener el cursor sobre un modo aparece una breve descripción.

| Tecla o botón | Acción |
|---|---|
| **1** | Wireframe, dibuja las aristas de la malla. |
| **2** | Lambert, ilumina cada cara de forma plana. |
| **3** | Gouraud, interpola colores calculados en los vértices. |
| **4** | Phong, calcula iluminación por píxel. |
| **5** | Blinn-Phong, calcula el brillo usando el vector medio. |
| **Espacio** o botón ▶/Ⅱ | Reanuda o pausa la animación. |
| **R** o botón ↻ | Reinicia el ciclo de animación. |
| **L** o botón de foco | Activa o desactiva la iluminación. |
| **…** | Despliega accesos a Modelos e Información. |
| **Salir [Esc]** | Cierra la aplicación. |

La animación recorre 120 poses en cinco segundos y el renderizador trabaja a 640×480 para conservar el detalle del modelo. La aplicación no muestra un contador de FPS en pantalla. Si el render por CPU tarda más de 41.7 ms por cuadro, la animación puede saltar poses y verse entrecortada. El tiempo depende del modelo y del equipo.

### Ejemplos de visualización

![Botella en modo Wireframe](capturas/01-visualizador-wireframe.png)

![Descripción emergente de un modo](capturas/03-ayuda-modo.png)

## Menú inferior

![Controles y menú inferior desplegado](capturas/04-menu-controles.png)

Los controles de animación, reinicio e iluminación están debajo del área de renderizado. El botón de tres puntos abre **Modelos** y **Info**. Haz clic en uno para abrir esa vista. **Backspace** vuelve desde Modelos o Información.

## Cambiar modelo

![Selector de modelos OBJ](capturas/05-selector-modelos.png)

El selector lista los archivos `.obj` dentro de `models`. Haz clic en el nombre de un modelo para pasar a la pantalla de confirmación. Si hay más modelos que espacio visible, desplázate por la lista con la barra lateral.

También puedes usar las flechas para mover la selección y **Enter** para elegir. **Backspace** regresa a la ventana principal.

### Confirmación

![Confirmación de cambio de modelo](capturas/06-confirmacion-modelo.png)

La ventana muestra el nombre del archivo que se va a cargar. Pulsa **Aceptar [Enter]** para cargarlo o **Cancelar** para volver al selector. El nuevo modelo se aplica solo después de confirmar.

También puedes iniciar el programa indicando una ruta OBJ como argumento. Consulta los ejemplos multiplataforma del README.

## Información del programa

![Información del proyecto](capturas/07-informacion.png)

La pantalla **Información** muestra la versión, descripción, institución, grupo, integrantes, repositorio y datos de contacto del equipo. Incluye las dependencias principales y aclara que el programa no utiliza IA durante su ejecución. Pulsa **Backspace** o **Regresar** para volver.

## Preguntas frecuentes y errores comunes

### El programa indica que no encuentra un modelo

Comprueba que el archivo exista y que la ruta escrita al ejecutar el programa sea correcta. El selector solo muestra OBJ guardados en `models`.

### El modelo se ve incompleto o tiene caras raras

El lector admite OBJ sencillos con caras convexas. No carga texturas UV ni materiales MTL y no triangula correctamente polígonos cóncavos. Exporta el modelo como malla triangulada.

### La animación se ve entrecortada

El renderizado se hace en CPU. Las mallas grandes y los modos Phong y Blinn-Phong pueden reducir los FPS. Para medir el renderizador desde la raíz del repositorio, ejecuta `python src/benchmark.py --output benchmark-results.json` (en Linux y macOS, usa `./.venv/bin/python`). Esta medición no incluye la interfaz ni la presentación en pantalla, por lo que el rendimiento visible puede ser menor.

### Faltan dependencias

Activa el entorno virtual y repite `pip install -r requirements.txt`. Usa el intérprete de `.venv` para ejecutar la aplicación.

### Soporte

Repositorio: [github.com/mredgar9/visualizador-de-modelos-3D](https://github.com/mredgar9/visualizador-de-modelos-3D)  
Jose Eduardo Martinez Garcia: joseeduardo.unam.1312@gmail.com  
Edgar Mendoza Rebollar: edgar.mendoza@ingenieria.unam.edu  
Correo alternativo de Edgar: mredgar@comunidad.unam.mx  
Teléfono: 5519758790
