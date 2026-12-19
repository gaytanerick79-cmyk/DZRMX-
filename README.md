# DZRMX-
# DZR Production Toolkit

**© DAZRLABS 2026 · Licencia Apache 2.0**

Toolkit de producción audiovisual y musical de DAZRLABS / LUNARAVER§•REC: del análisis de una pieza a un **paquete de lanzamiento verificable** (masters, metadatos, portada incrustada, QR, código de barras provisional, ficha PDF y hashes SHA-2/SHA-3), más un **pipeline de video stop-motion** y un **registro de obras** con la gobernanza laboratorio → canal oficial.

Nació de una conversación de trabajo (ver [`docs/ANALISIS_CONVERSACION.md`](docs/ANALISIS_CONVERSACION.md)); cada regla del repo corresponde a un error medido o a una decisión del autor.

## Qué incluye

| Componente | Para qué sirve |
|---|---|
| `skills/dzr-cyberpsy-pipeline` | Análisis de proceso (imagen/video/audio), masterización por género (psytrance / rap / otro), plantilla de lanzamiento, registro de obras |
| `skills/dzr-video-generation` | Texto → sketchbook → frames stop-motion → verificación de estilo → forense científico (sin red, sin qiskit) |
| `bin/dzr` | Punto de entrada único (`dzr release`, `dzr registry`, `dzr master`…) |
| `bin/setup_env.sh` | Crea un entorno virtual Linux (requiere red; **no ejecutable en el sandbox de Claude**) |
| `tests/` | Prueba de humo con material sintético (no usa obras reales) |
| `docs/` | Análisis de la conversación, metodología, gobernanza, identidades, pendientes |

## Estructura del repositorio

```
{{TREE}}
```

## Requisitos

- Python ≥ 3.10, `ffmpeg` (≥ 6), opcional `tesseract-ocr` (OCR de fotogramas) y `fonts-dejavu-core`.
- `pip install -r requirements.txt` (o `bash bin/setup_env.sh` en una máquina con red).
- Sin `qiskit-aer` el paso cuántico usa una **simulación clásica** de 2 qubits en numpy, etiquetada como tal.

## Inicio rápido

```bash
bash tests/smoke_test.sh                 # verifica todo con audio/portada sintéticos (~30 s)
python3 bin/dzr env                      # qué capacidades hay y qué respaldo se aplica a cada condicional
```

### Lanzar una pieza (paquete verificable)

```bash
python3 bin/dzr release PIEZA.mp3 salida/ \
  --title "Título" --artist "DZR" --profile rap --stage lab \
  --collective DARKMOONWAVES --label "LUNARAVER§•REC" \
  --cover portada.jpg --work-id DZR-OBR-001 --version-label LAB-v01
# 1.ª ejecución: imprime el PRE-VUELO y se detiene. Revísalo con el autor y repite con --confirmado
```

**Puerta de metarreflexión (PRE-VUELO).** No existen valores por defecto de artista, género ni etapa: faltar cualquiera detiene el proceso. El perfil (`psytrance` | `rap` | `otro`) decide el tratamiento:

- `psytrance`: balance frente a la referencia de género, EQ de fase cero derivado de la medición, sub en mono, dos masters (A fiel / B derivado) nivelados para comparar.
- `rap` / `otro`: **solo master transparente** (subsónico 12 Hz de fase cero + limitador lento), porque no hay referencia medida; no se inventa una.

Salida: FLAC 24/48 + MP3 320 (+ MP4 con el audio masterizado si la entrada trae video, con el flujo de video sin recomprimir), portada 3000×3000 e incrustada, EAN-13 provisional con prefijo **750 (GS1 México)**, QR DAZRLABS (con el SHA-256 del audio PCM), ficha PDF, `HASHES.txt/json`, `release.json`, `LICENSE`, `NOTICE`, evidencia de proceso y audiciones niveladas.

### Registro de obras y versiones

```bash
python3 bin/dzr registry init --seed skills/dzr-cyberpsy-pipeline/templates/catalogo_lab_inicial.json
python3 bin/dzr registry add-work --title "Obra" --artist DZR              # asigna DZR-OBR-NNN
python3 bin/dzr registry add-version --work DZR-OBR-001 --stage lab        # LAB-v01 (OFF-v01 para oficial)
python3 bin/dzr registry attach-release --work DZR-OBR-001 --version LAB-v01 --release-dir salida/
python3 bin/dzr registry describe --work DZR-OBR-001 --version LAB-v01     # descripción de YouTube desde plantilla
```

La autorización del instrumental queda **POR CONFIRMAR** hasta declarar `--auth-documented` (por escrito).

### Video stop-motion

```bash
python3 bin/dzr video-sketch --input guion.txt --output proy/sketchbook.json --palette "#0a0a14,#7b3fe4,#18d6c8,#d4a437,#e8e8f4"
python3 bin/dzr video-compose proy/ && python3 bin/dzr video-verify --frames proy/frames --palette "…"
python3 bin/dzr video-forensic --frames proy/frames --out proy/analysis --video proy/out/video.mp4
```

### Masterizar / analizar sueltos

```bash
python3 bin/dzr balance pieza.wav                                  # balance vs referencia de psytrance (solo tiene sentido en psytrance)
python3 bin/dzr master premix.wav salida --preset fiel --target-lufs -9.0 --tp -1.0
python3 bin/dzr analyze-audio pieza.mp4 salida/ [--ref original]   # LUFS, tempo por bloqueo de fase, tonalidad, ventanas sin pulso
python3 bin/dzr analyze-media carpeta/ salida/                     # Pillow + ImageMagick + ELA + cajas (YOLO/torchvision si existen, si no OpenCV)
```

## Reglas aprendidas (resumen)

1. **Mirar los fotogramas** antes de interpretar un video; no confiar en OCR de texto diminuto.
2. **Medir antes de afirmar**: tempo por bloqueo de fase (la autocorrelación gruesa dio 184.6 BPM donde eran 180); coherencia fuente↔master para probar que un procesado no añadió ruido.
3. **Igualar sonoridad** antes de comparar versiones; elegir la sonoridad por **presupuesto de reducción de ganancia** (p95 ≤ 1.2–1.5 dB), no por un número fijo.
4. **Graves primero (psytrance)**: subsónico ≤ 14 Hz con fase cero, limitador lento, sub en mono, EQ ≤ ±3 dB derivado de la medición.
5. **No asumir género ni artista**: el contexto del proyecto no basta (error real con *Kybalión-DZR*, que es rap).
6. **Hashes de contenido** (PCM, flujo de video, píxeles) además de los de bytes: el servicio de archivos puede añadir un manifiesto C2PA a los medios después de crearlos y cambiar sus bytes.
7. **El EAN-13 es provisional**: no está registrado en GS1 México; para venta o distribución se sustituye por uno emitido por GS1 México o la distribuidora.

## Límites honestos

- No escucho audio: toda afirmación subjetiva ("profundidad", "opaco") es una hipótesis medida, no una escucha.
- Las fuentes con pérdida (MP3/AAC) no recuperan calidad al masterizarse; el método mejora con el premix WAV/FLAC de 24 bit.
- Φ, E_crit y demás magnitudes del marco TIIF **no se calculan** aquí; los valores de infografías externas son esquemáticos.
- Apache 2.0 permite que terceros reutilicen y comercialicen derivados; confirma que es lo que quieres para cada obra.
- En el sandbox de Claude no hay red: no se pueden clonar repositorios ni instalar paquetes allí (`bin/setup_env.sh` es para una máquina con red).

## Licencia y procedencia

Apache License 2.0 (`LICENSE`, `NOTICE`). `HASHES.txt` / `MANIFEST.json` listan SHA-256, SHA-384, SHA-512 y SHA3 de cada archivo con marca de tiempo UTC.
