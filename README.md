# DZR MX

**© DAZRLABS 2026 · Apache License 2.0**

Este repositorio contiene una base Android de DAZRLABS para ofrecer un panel local de DZR mediante **Kotlin, WebView, Chaquopy/Flask y Python**, junto con utilidades independientes para administrar un registro de obras.

## Estado actual

El contenido disponible es un **prototipo de integración**, no un APK listo para compilar directamente desde este checkout:

- existe la configuración Gradle Android y el servidor Flask local;
- faltan los módulos Python de producción a los que `dazr_server.py` importa (`dazr_unified`);
- faltan el panel `index.html`, estilos y scripts que consume la app;
- los archivos Android principales están en la raíz y deben ubicarse debajo de `app/src/main/`;
- no hay Gradle Wrapper (`gradlew`) ni archivos de recursos `res/` dentro de `app/src/main/`;
- el flujo de preparación espera carpetas externas `frontend/` y `backend/`;
- el workflow está en `github/workflows/build.yml`, pero GitHub Actions requiere `.github/workflows/build.yml`;
- el script de humo hace referencia a directorios y nombres de archivo que no están presentes en el repositorio.

## Contenido real del repositorio

| Ruta | Contenido |
|---|---|
| `app/build.gradle` | Módulo Android, SDK 34, Java 17, Chaquopy 3.11, Flask, Pillow y NumPy |
| `build.gradle` | Plugins Android, Kotlin y Chaquopy |
| `settings.gradle` | Nombre del proyecto y configuración de repositorios |
| `MainActivity.kt` | Arranque de Chaquopy, servidor local y presentación en WebView |
| `AndroidManifest.xml` | Permisos de Internet y audio; configuración de la actividad |
| `res/xml/network_security_config.xml` | HTTP permitido únicamente para `127.0.0.1` y `localhost` |
| `app/src/main/python/dazr_server.py` | Servidor Flask local con API de estado, CLI, registro y puentes |
| `assets/panel/bridge.js` | Puente JavaScript hacia los endpoints locales |
| `dzr_registry.py` | Registro CLI de obras y versiones |
| `make_syntethic.py` | Generador de audio y portada sintéticos |
| `smoke_test.sh` | Prueba de humo prevista para un árbol de toolkit más amplio |
| `scripts/prepare_assets.sh` | Preparación prevista del panel, vendor y scripts Python |
| `github/workflows/build.yml` | Plantilla prevista de construcción y publicación APK |
| `Arquitectura_apk.txt` | Diagrama textual de la arquitectura Android |
| `DZR_android.txt` | Árbol esperado de Android Studio |
| `FlujoManual.txt` | Flujo manual previsto de instalación y compilación |
| `Adaptación mínima de dazr_unified.py` | Boceto de adaptación de comandos para Android |

## Arquitectura Android prevista

```text
MainActivity (Kotlin)
  -> inicia Chaquopy
  -> ejecuta dazr_server.py
  -> abre http://127.0.0.1:<puerto>/

WebView
  -> assets/panel/bridge.js
  -> HTTP local

dazr_server.py (Flask)
  -> /api/health
  -> /api/cli
  -> /api/registry
  -> /api/bridge/csv
  -> /api/sprite
  -> /api/oracle
```

El servidor enlaza solo a `127.0.0.1`, usa un puerto aleatorio disponible y guarda los datos relativos a `filesDir/dzr/dzr_data`. En la implementación disponible, `train` y los comandos `node-*` están bloqueados por compatibilidad.

## Registro de obras

El script `dzr_registry.py` usa exclusivamente la biblioteca estándar de Python y es ejecutable desde esta raíz:

```bash
python3 dzr_registry.py --registry registry/obras.json init
python3 dzr_registry.py --registry registry/obras.json \
  add-work --title "Obra" --artist "DZR"
python3 dzr_registry.py --registry registry/obras.json \
  add-version --work DZR-OBR-001 --stage lab
python3 dzr_registry.py --registry registry/obras.json list
python3 dzr_registry.py --registry registry/obras.json \
  show --work DZR-OBR-001
```

Comandos adicionales:

```bash
# Vincular un directorio de lanzamiento a una versión
python3 dzr_registry.py --registry registry/obras.json \
  attach-release --work DZR-OBR-001 --version LAB-v01 --release-dir salida/

# Generar texto a partir de la plantilla de la versión
python3 dzr_registry.py --registry registry/obras.json \
  describe --work DZR-OBR-001 --version LAB-v01
```

Las versiones se identifican como `LAB-v01`, `LAB-v02`, etc. para laboratorio y `OFF-v01` para canal oficial. Los derechos de uso del instrumental permanecen como `POR CONFIRMAR` salvo que se registre explícitamente `--auth-documented` y, cuando corresponda, `--auth-ref`.

Ejemplo:

```bash
python3 dzr_registry.py --registry registry/obras.json \
  add-version --work DZR-OBR-001 --stage lab \
  --auth-documented --auth-ref "acuerdo escrito 2026-001"
```

## Material sintético

`make_syntethic.py` genera un WAV estéreo de 12 segundos y una portada JPEG sintética. Requiere Python 3, NumPy y Pillow:

```bash
mkdir -p salida-sintetica
python3 make_syntethic.py salida-sintetica
```

Los recursos creados no representan obras reales y sirven únicamente para pruebas.

## Preparación Android

La configuración del módulo requiere al menos Android Studio/JDK 17 y el Android SDK 34. Antes de una compilación real se deben completar estos puntos:

1. mover `MainActivity.kt` a `app/src/main/java/com/dazrlabs/dzr/`;
2. mover `AndroidManifest.xml` y `res/xml/network_security_config.xml` a las rutas estándar de Android;
3. añadir los recursos faltantes (`strings.xml`, `themes.xml`, iconos y reglas ProGuard);
4. generar el Gradle Wrapper con `gradle wrapper`;
5. añadir `dazr_unified.py` y los módulos Python necesarios;
6. crear `app/src/main/assets/panel/` con el panel web real;
7. ajustar `scripts/prepare_assets.sh` a las rutas existentes del repositorio;
8. mover el workflow a `.github/workflows/build.yml` y configurar los secretos `KEYSTORE_B64`, `KEYSTORE_PASS` y `KEY_PASS`.

Después de completar la integración, el comando previsto es:

```bash
./gradlew assembleRelease
```

El APK esperado se produciría en `app/build/outputs/apk/release/app-release.apk`.

## CI/CD prevista

La plantilla ubicada en `github/workflows/build.yml` instala Java 17 y Android SDK, decodifica un keystore almacenado en `KEYSTORE_B64`, ejecuta `scripts/prepare_assets.sh` y construye `assembleRelease`.

GitHub Actions no la reconocerá hasta colocarla en `.github/workflows/build.yml`. Además, el script `prepare_assets.sh` depende de archivos externos y herramientas Node.js que no están presentes en este repositorio.

## Notas de seguridad y gobernanza

- El servidor Flask está pensado para conversación local y no expone interfaz pública.
- Las restricciones de red permiten tráfico HTTP sin cifrar solo hacia localhost.
- `allowBackup="false"` evita que Android copie datos privados mediante respaldo.
- Los identificadores, publicaciones y declaraciones de autorización deben ser confirmados por el autor antes de usarse.
- El repositorio no contiene una declaración verificable de derechos para instrumentales externos.

## Licencia

Distribuido bajo **Apache License 2.0**. Consulta `LICENSE` para condiciones completas.
