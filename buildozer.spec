[app]
title = MikroTik Finder
package.name = mikrotikfinder
package.domain = org.mtf
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
version = 1.0.0

# Kivy 2.3.1 + Cython 3.0.x (توافق مثبت)
requirements = python3,kivy==2.3.1,cython==3.0.11,kivymd==1.2.0,pillow,httpx==0.27.2,httpcore==1.0.6,h11==0.14.0,certifi,idna,sniffio,anyio,beautifulsoup4,soupsieve,chardet,pyjnius,plyer,android

orientation = portrait
fullscreen = 1

android.permissions = INTERNET,ACCESS_NETWORK_STATE,WAKE_LOCK,FOREGROUND_SERVICE,POST_NOTIFICATIONS
android.pause = False
android.wakelock = True
android.stop_locks_on_pause = False

android.api = 33
android.minapi = 24
android.ndk_api = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True

icon.filename = %(source.dir)s/icon.png

[buildozer]
log_level = 2
warn_on_root = 1
p4a.branch = develop
# direct build Wed Dec  2 20:39:59 +03 2026
