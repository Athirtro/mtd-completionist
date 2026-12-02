# 20 Minutes Till Dawn — Registro de progreso

<img src="assets/icono.png" alt="Icono de la aplicación" width="88" align="right" />

Aplicación de escritorio sencilla para llevar el avance en
**20 Minutes Till Dawn**. La meta es completar al menos una partida con cada
combinación de **personaje × arma × mapa × dificultad**.

La aplicación genera automáticamente las **6.864 combinaciones** (13 personajes,
11 armas, 3 mapas y dificultades de 0 a 15) y guarda cada cambio al instante.

## Ejecutable para Windows (sin instalar Python)

1. Descarga **`MTD-Completionist.exe`** desde
   [Releases](https://github.com/Athirtro/mtd-completionist/releases/latest) o
   desde la carpeta donde lo hayas guardado. También puedes usar la
   [descarga directa](https://github.com/Athirtro/mtd-completionist/releases/latest/download/MTD-Completionist.exe).
2. Coloca el `.exe` en una carpeta donde puedas escribir, por ejemplo
   `Descargas` o `Documentos`.
3. Haz doble clic en **`MTD-Completionist.exe`**. No hace falta tener Python
   instalado.

El archivo `progreso.json` se crea **junto al .exe** y se carga al volver a
abrir la aplicación.

El ejecutable no está firmado digitalmente, así que es posible que Windows
SmartScreen muestre un aviso la primera vez. Pulsa **«Más información»** y luego
**«Ejecutar de todas formas»**. También necesitas WebView2, que viene incluido en
Windows 10 y 11 actualizados; si falta, puedes instalarlo desde
[microsoft.com/edge/webview2](https://developer.microsoft.com/microsoft-edge/webview2/).

## Requisitos para ejecutar desde el código

- Python 3.9 o superior.
- [pywebview](https://pywebview.flowrl.com/) (se instala con `pip`).
- Conexión a internet para cargar Bootstrap desde un CDN, que da estilo a la
  interfaz. Sin internet la app sigue funcionando, pero se verá sin estilos.

### Dependencias del sistema en Linux

pywebview usa WebKitGTK en Linux. En Ubuntu/Debian instala también:

```bash
sudo apt update
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1
```

Si tu distribución es más antigua y no encuentra `gir1.2-webkit2-4.1`, prueba
con `gir1.2-webkit2-4.0`.

En Windows, pywebview usa el motor WebView2, que ya viene con Windows 10 y 11.
En macOS usa WebKit, incluido en el sistema.

## Instalación y ejecución

1. Descarga el proyecto:

   ```bash
   git clone https://github.com/Athirtro/mtd-completionist.git
   cd mtd-completionist
   ```

2. Crea un entorno virtual (recomendado):

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   En Windows:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. Instala pywebview:

   ```bash
   pip install -r requirements.txt
   ```

4. Abre la aplicación:

   ```bash
   python app.py
   ```

En sistemas donde el comando se llama `python3`, usa `python3 app.py`.

En la primera ejecución se crea el archivo `progreso.json` junto a `app.py`.
Si ya existe, se carga automáticamente.

## Cómo se usa

- Arriba, fijo en pantalla, verás el avance total, por ejemplo:
  **«123 de 6.864 — 1,8 %»**.
- La lista está agrupada por personaje. Pulsa un personaje para desplegarlo y
  usa el botón **«Expandir todo»** si prefieres ver todas las combinaciones.
- Dentro de cada personaje, las armas aparecen como secciones y los mapas como
  subsecciones. Cada fila es una combinación con su dificultad.
- Marca la casilla cuando completes una partida con esa combinación.
  Puedes desmarcarla en cualquier momento.
- Cada cambio se guarda de inmediato; no hay botón de guardar.
- **«Reiniciar todo el progreso»** borra todo, después de pedir confirmación.

Si el archivo `progreso.json` está dañado, la aplicación no se cierra: muestra un
aviso, guarda una copia con un nombre como `progreso.json.dañado-20260101-120000`
y empieza con el progreso vacío. Si no puede escribir, también lo avisa y ofrece
un botón para reintentar el guardado.

## Formato del progreso

El archivo JSON solo guarda las combinaciones completadas:

```json
{
  "_formato": "Combinaciones completadas. Clave: Personaje|Arma|Mapa|Dificultad. Este archivo lo gestiona la aplicación; no hace falta editarlo a mano.",
  "version": 1,
  "completadas": [
    "Shana|Revolver|Bosque|0",
    "Hina|Escopeta|Templo|15"
  ]
}
```

La clave de cada combinación tiene el formato
`Personaje|Arma|Mapa|Dificultad`. El campo `_formato` documenta el archivo dentro
del propio JSON, porque JSON no admite comentarios. El archivo se escribe de
forma atómica para evitar corrupciones si la app se cierra de golpe.

`progreso.json` es un dato personal y está excluido del repositorio mediante
`.gitignore`.

## Cambiar personajes, armas, mapas o dificultades

Todas las listas están en **`config.py`**, en un único lugar. Al modificarlas y
volver a abrir la aplicación, las combinaciones se recalculan solas. No hay que
tocar el HTML ni el JavaScript.

Los registros guardados que ya no correspondan a ninguna combinación actual se
ignoran al calcular el avance y se descartan en el siguiente guardado. La app
avisa de cuántos registros obsoletos encontró.

## Compilar el ejecutable de Windows

El repositorio incluye `MTD-Completionist.spec` y el flujo
`.github/workflows/build-windows.yml`, que compila y publica el `.exe` como
artefacto descargable.

Para compilarlo en un Windows con Python instalado:

```powershell
py -m pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm MTD-Completionist.spec
```

El resultado queda en `dist\MTD-Completionist.exe`. Es un archivo único que
incluye Python, pywebview y la interfaz; no necesita instalar dependencias en el
equipo de destino.

## Pruebas

Desde la carpeta del proyecto:

```bash
python -m unittest discover -s tests -v
```

Las pruebas verifican, entre otras cosas:

- Que se generan exactamente **6.864** combinaciones, sin duplicados.
- Que el porcentaje y su formato son correctos («123 de 6.864 — 1,8 %»).
- Que marcar, desmarcar y reiniciar persisten al volver a abrir la app.
- Que un JSON dañado se respalda y la aplicación sigue funcionando.
- Que las claves inexistentes se ignoran en lugar de contar en el avance.

No necesitan pywebview ni abrir una ventana.

## Estructura del proyecto

```
mtd-completionist/
├── app.py              # Abre la ventana de escritorio con pywebview
├── api.py              # Puente entre la interfaz y el progreso (marcar, reiniciar…)
├── almacen.py          # Lectura/escritura atómica del JSON y manejo de errores
├── logica.py           # Combinaciones, porcentajes y agrupación para la interfaz
├── config.py           # Listas del juego (único lugar donde se editan)
├── ui/
│   ├── index.html      # Interfaz con Bootstrap
│   ├── app.js          # Lógica de la vista (JavaScript vanilla)
│   └── estilos.css     # Estilos propios y accesibilidad
├── assets/
│   └── icono.ico       # Icono del ejecutable y de la ventana
├── tests/
│   ├── test_logica.py
│   ├── test_almacen.py
│   └── test_api.py
├── .github/workflows/
│   └── build-windows.yml  # Compilación automática del .exe
├── MTD-Completionist.spec # Configuración de PyInstaller
├── requirements.txt
└── README.md
```

## Problemas frecuentes

**La ventana no se abre en Linux.**
Faltan las dependencias de WebKitGTK. Instálalas con los paquetes indicados
arriba y vuelve a ejecutar `python app.py`.

**La interfaz se ve sin colores.**
No se pudo cargar Bootstrap desde el CDN. Revisa la conexión a internet; las
casillas y el progreso siguen funcionando.

**Aparece un aviso de que no se pudo guardar.**
Comprueba que la carpeta de la aplicación tenga permisos de escritura. En el
aviso puedes pulsar **«Reintentar guardado»** después de corregirlo.

**Quiero empezar de cero pero conservar una copia.**
Cierra la app y renombra `progreso.json`; al volver a abrirla se creará uno
nuevo vacío. También puedes usar el botón de reiniciar dentro de la app.
