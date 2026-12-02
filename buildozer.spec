[app]
title = MikroTik Finder
package.name = mikrotikfinder
package.domain = org.mtf
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
version = 1.0.0

# تثبيت python3 و hostpython3 على 3.13.9 (أعلى إصدار يدعمه Kivy 2.3.1)
requirements = python3==3.13.9,hostpython3==3.13.9,cython==0.29.36,kivy==2.3.1,kivymd==1.2.0,pillow,httpx==0.27.2,httpcore==1.0.6,h11==0.14.0,certifi,idna,sniffio,anyio,beautifulsoup4,soupsieve,chardet,pyjnius,plyer,android

orientation = portrait
fullscreen = 1

android.permissions = INTERNET,ACCESS_NETWORK_STATE,WAKE_LOCK,FOREGROUND_SERVICE,POST_NOTIFICATIONS
android.pause = False
android.wakelock = True
android.stop_locks_on_pause = False

android.api = 31
android.minapi = 24
android.ndk_api = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

icon.filename = %(source.dir)s/icon.png

[buildozer]
log_level = 2
warn_on_root = 1
p4a.branch = master
