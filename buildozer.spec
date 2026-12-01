[app]
title = MikroTik Finder
package.name = mikrotikfinder
package.domain = org.mtf
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
version = 1.0.0

requirements = python3,kivy==2.3.2,kivymd==2.0.0,pillow,aiohttp==3.13.2,async-timeout==4.0.2,beautifulsoup4,chardet,multidict,yarl,attrs,frozenlist,pyjnius,plyer,android,sh<2.0

orientation = portrait
fullscreen = 1

android.permissions = INTERNET,ACCESS_NETWORK_STATE,WAKE_LOCK,FOREGROUND_SERVICE,POST_NOTIFICATIONS

android.pause = False
android.wakelock = True
android.stop_locks_on_pause = False

android.api = 36
android.minapi = 24
android.ndk_api = 24
android.ndk = 28c
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.use_aapt2 = True

icon.filename = %(source.dir)s/icon.png

[buildozer]
p4a.branch = develop
log_level = 2
warn_on_root = 1

