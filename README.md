# Calculadora Android - GitHub Actions + Buildozer

Este proyecto toma la calculadora original y prepara su compilación como APK Android
mediante GitHub Actions, siguiendo el flujo de trabajo de Buildozer.

## Archivos importantes
- `main.py`: código de la calculadora.
- `buildozer.spec`: configuración de Buildozer y dependencias Android.
- `.github/workflows/build.yml`: flujo automático de GitHub Actions.
- `calcu.png`: icono basado en la imagen que enviaste.
- `requirements.txt`: dependencias para probar la app en PC con Python.

## Cómo subirlo a GitHub
1. Crea un repositorio nuevo en GitHub, por ejemplo `calculadora-kivy`.
2. Descomprime este ZIP en tu computadora.
3. Sube el contenido de esta carpeta al nivel principal del repositorio.
   **Importante:** la carpeta `.github/workflows/` debe conservarse exactamente así.
4. Confirma los cambios en la rama `main` (commit/push).

## Cómo obtener el APK
1. Entra a tu repositorio de GitHub.
2. Abre la pestaña **Actions**.
3. Espera a que termine el flujo **Crear APK Android**. La primera compilación puede tardar
   bastante porque descarga Android SDK/NDK y prepara las dependencias.
4. Abre la ejecución más reciente que tenga estado exitoso.
5. En la sección **Artifacts**, descarga `Calculadora-APK`.
6. Descomprime el artefacto descargado: dentro estará el archivo `.apk`.
7. Pasa el APK a tu teléfono Android e instálalo. Android puede pedirte que autorices
   la instalación de esa aplicación desde la fuente que utilizaste.

## Nota sobre el historial
En Android, el historial se guarda en el directorio privado de datos de la aplicación
(`user_data_dir`), no dentro de los archivos empaquetados de solo lectura. Así puede
guardarse después de cerrar la calculadora.

## Probar en PC
Con Python 3.10/3.11, abre la carpeta en VS Code y ejecuta:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Si falla la compilación

En Actions, abre la ejecución fallida. En Artifacts descarga Registro-Calculadora.
Busca el error anterior a `# Command failed` en compilacion.log. Si falló la preparación,
abre el primer paso rojo y copia el mensaje. Omite credenciales y variables del entorno.

El flujo descarga python-for-android v2026.05.09 en .p4a. Para compilar localmente en Linux,
ejecuta el mismo comando git clone del flujo antes de usar Buildozer.
