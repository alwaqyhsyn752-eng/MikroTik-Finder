[app]
title = MikroTik Finder
package.name = mikrotikfinder
package.domain = org.mtf
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
version = 1.0.0

# إصدارات متوافقة ومختبرة
requirements = python3==3.10.12,cython==0.29.33,kivy==2.2.1,kivymd==1.2.0,pillow,aiohttp==3.8.6,async-timeout==4.0.2,beautifulsoup4,chardet,multidict,yarl,attrs,frozenlist,pyjnius,plyer,android

orientation = portrait
fullscreen = 1

# الصلاحيات
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WAKE_LOCK,FOREGROUND_SERVICE,POST_NOTIFICATIONS

# منع الإيقاف في الخلفية
android.pause = False
android.wakelock = True
android.stop_locks_on_pause = False

# إعدادات Android + NDK 25b (ضروري لـ Kivy 2.3.0)
android.api = 33
android.minapi = 24
android.ndk_api = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.use_aapt2 = True

icon.filename = %(source.dir)s/icon.png

[buildozer]
log_level = 2
warn_on_root = 1

[buildozer]
log_level = 2
p4a.branch = develop
