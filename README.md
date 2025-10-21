# URL to DIVI JSON Converter

Este script de Python convierte una página web en un archivo JSON compatible con el constructor de páginas DIVI de Elegant Themes. El objetivo es automatizar la mayor parte del proceso de replicar un diseño web existente en DIVI, aunque se espera que se necesiten ajustes manuales para lograr un resultado "pixel perfect".

## Características

- **Conversión de HTML a JSON de DIVI**: Convierte la estructura HTML de una URL en una representación de shortcodes de DIVI.
- **Extracción de Estilos CSS**: Extrae estilos CSS de la página, incluyendo colores, fuentes, tamaños de texto, etc.
- **Análisis de Módulos**: Identifica elementos HTML y los convierte en los módulos de DIVI correspondientes:
    - Secciones
    - Filas
    - Columnas
    - Texto
    - Imágenes
    - Botones
- **Procesamiento Recursivo**: Analiza la estructura de la página de forma recursiva para intentar capturar todo el contenido anidado.
- **Registro de Progreso**: Muestra en la consola el progreso de la conversión, indicando qué elementos se están procesando.

## Requisitos

El script requiere las siguientes librerías de Python:

- `requests`
- `beautifulsoup4`
- `cssutils`

Puedes instalarlas usando pip:

```bash
pip install requests beautifulsoup4 cssutils
```

## Uso

Para utilizar el script, ejecútalo desde la línea de comandos, pasando la URL de la página que deseas convertir como argumento. Opcionalmente, puedes especificar el nombre del archivo de salida.

```bash
python main.py <URL> [-o <archivo_de_salida.json>]
```

- `<URL>`: La URL de la página web a convertir.
- `-o, --output`: (Opcional) El nombre del archivo JSON de salida. Si no se especifica, el archivo se guardará como `divi_output.json`.

## Ejemplo

```bash
python main.py "https://www.elegantthemes.com/layouts/" -o divi_layout.json
```

Este comando procesará la página de layouts de Elegant Themes y guardará el resultado en el archivo `divi_layout.json`.

## Limitaciones

Es importante entender que una conversión 100% automatizada y "pixel perfect" es un desafío muy complejo debido a la naturaleza dinámica y variada de las páginas web modernas. Este script es una herramienta de asistencia diseñada para automatizar la parte más tediosa del proceso, pero el resultado final casi siempre requerirá ajustes manuales en el constructor de DIVI.

Algunas de las limitaciones conocidas son:

- **Diseños Complejos (Filas y Columnas)**: El script actualmente genera una estructura de una sola columna por sección. No detecta automáticamente diseños de múltiples columnas (por ejemplo, 2/3 + 1/3). Esto deberá ser ajustado manualmente en DIVI.
- **CSS Avanzado y JavaScript**: El script tiene una comprensión limitada de CSS avanzado (como flexbox y grid) y no ejecuta JavaScript. Esto significa que los elementos que son posicionados o generados dinámicamente con JavaScript no serán convertidos correctamente.
- **Interacciones**: Efectos hover, animaciones y otras interacciones no son replicadas.
- **Selectores de CSS Complejos**: El sistema de extracción de estilos es básico y puede no interpretar correctamente la cascada de estilos o selectores de CSS muy específicos.
