[app]

title = Calculadora
package.name = calculadora
package.domain = com.example
source.dir = .
source.exclude_dirs = .p4a,.github,.buildozer,bin
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3,kivy==2.3.1,kivymd==1.2.0,pillow
orientation = portrait
fullscreen = 0

# Icono y pantalla de inicio: imagen que adjuntaste
icon.filename = %(source.dir)s/calcu.png
presplash.filename = %(source.dir)s/calcu.png

# Android
android.permissions =
android.api = 35
android.minapi = 23
android.ndk = 28c
p4a.source_dir = ./.p4a
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True
android.debug_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 1
