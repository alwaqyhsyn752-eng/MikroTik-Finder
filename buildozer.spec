[app]
title = MikroTik Finder
package.name = mikrotikfinder
package.domain = org.mtf
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
version = 1.0.0
requirements = python3,kivy==2.3.0,kivymd==1.2.0,pillow,aiohttp,beautifulsoup4,pyjnius,plyer,android
orientation = portrait
fullscreen = 1

# ⚡ الصلاحيات
android.permissions = INTERNET, ACCESS_NETWORK_STATE, WAKE_LOCK, FOREGROUND_SERVICE, POST_NOTIFICATIONS, ACCESS_WIFI_STATE

# ⚡ منع الإيقاف في الخلفية + الحفاظ على الشاشة
android.pause = False
android.wakelock = True
android.stop_locks_on_pause = False
android.allow_backup = True
android.api = 33
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

# ⚡ الأيقونة
icon.filename = %(source.dir)s/icon.png

# ⚡ تشغيل في الخلفية
android.foreground_service = True

[buildozer]
log_level = 2
warn_on_root = 1
