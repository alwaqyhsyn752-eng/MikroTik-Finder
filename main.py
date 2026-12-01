#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MikroTik Voucher Finder - KivyMD UI
"""

import os
import threading
import asyncio

from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.slider import MDSlider
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.metrics import dp

# Try Android-specific modules
ANDROID = False
try:
    from android.permissions import request_permissions, Permission
    ANDROID = True
except ImportError:
    pass

PLYER = False
try:
    from plyer import notification, wakelock
    PLYER = True
except Exception:
    pass

from finder import (
    Finder, status_is_active, get_status_username, clean_url,
)

# Cinema background
Window.clearcolor = (0.04, 0.05, 0.09, 1)


class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.finder = None
        self.finder_thread = None
        self.finder_loop = None
        self.recent_valid = []
        self.relax_enabled = False
        self.dialog = None

        root = MDBoxLayout(orientation='vertical')
        scroll = MDScrollView()
        content = MDBoxLayout(
            orientation='vertical', padding=dp(16), spacing=dp(10),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter('height'))

        # ── Title ──────────────────────────────────────
        content.add_widget(MDLabel(
            text="[b]⚡ MikroTik Finder ⚡[/b]",
            markup=True, halign="center", font_style="H4",
            theme_text_color="Custom",
            text_color=(0.15, 0.85, 1, 1),
            size_hint_y=None, height=dp(70),
        ))

        # ── URL + Verify ────────────────────────────────
        url_row = MDBoxLayout(
            orientation='horizontal', size_hint_y=None,
            height=dp(72), spacing=dp(8),
        )
        self.url_field = MDTextField(
            hint_text="رابط الشبكة (مثال http://192.168.88.1)",
            mode="rectangle",
        )
        url_row.add_widget(self.url_field)
        self.verify_btn = MDRaisedButton(
            text="تحقق", size_hint_x=None, width=dp(90),
        )
        self.verify_btn.bind(on_release=self.on_verify_network)
        url_row.add_widget(self.verify_btn)
        content.add_widget(url_row)

        # ── Network name (history file) ─────────────────
        self.network_name_field = MDTextField(
            hint_text="اسم الشبكة (اختياري - لحفظ التاريخ في ملف خاص)",
            mode="rectangle", size_hint_y=None, height=dp(70),
        )
        content.add_widget(self.network_name_field)

        # ── Prefix / Suffix ─────────────────────────────
        self.prefix_field = MDTextField(
            hint_text="البادئة / Prefix (اختياري)",
            mode="rectangle", size_hint_y=None, height=dp(70),
        )
        self.suffix_field = MDTextField(
            hint_text="اللاحقة / Suffix (اختياري)",
            mode="rectangle", size_hint_y=None, height=dp(70),
        )
        content.add_widget(self.prefix_field)
        content.add_widget(self.suffix_field)

        # ── Digits / Attempts ───────────────────────────
        self.digits_field = MDTextField(
            hint_text="عدد الأرقام (افتراضي 6)",
            mode="rectangle", input_filter="int",
            size_hint_y=None, height=dp(70),
        )
        self.attempts_field = MDTextField(
            hint_text="عدد المحاولات (افتراضي 10000)",
            mode="rectangle", input_filter="int",
            size_hint_y=None, height=dp(70),
        )
        content.add_widget(self.digits_field)
        content.add_widget(self.attempts_field)

        # ── Allowed digits ──────────────────────────────
        self.allowed_digits_field = MDTextField(
            hint_text="الأرقام المسموحة (مثال: 12345 - اتركه فارغاً للكل 0-9)",
            mode="rectangle", size_hint_y=None, height=dp(70),
        )
        content.add_widget(self.allowed_digits_field)

        # ── Parallel slider ─────────────────────────────
        content.add_widget(MDLabel(
            text="التوازي (1 - 20):", size_hint_y=None, height=dp(28),
            theme_text_color="Custom", text_color=(0.7, 0.85, 1, 1),
        ))
        self.parallel_slider = MDSlider(
            min=1, max=20, value=10, size_hint_y=None, height=dp(48),
        )
        self.parallel_label = MDLabel(
            text="10 عامل", halign="center",
            size_hint_y=None, height=dp(28),
            theme_text_color="Custom", text_color=(0.2, 1, 0.6, 1),
        )
        self.parallel_slider.bind(
            value=lambda i, v: setattr(self.parallel_label, 'text', f"{int(v)} عامل")
        )
        content.add_widget(self.parallel_slider)
        content.add_widget(self.parallel_label)

        # ── Wait slider ─────────────────────────────────
        content.add_widget(MDLabel(
            text="الانتظار بين المحاولات (0.1 - 2.0 ثانية):",
            size_hint_y=None, height=dp(28),
            theme_text_color="Custom", text_color=(0.7, 0.85, 1, 1),
        ))
        self.wait_slider = MDSlider(
            min=0.1, max=2.0, value=0.5, step=0.1,
            size_hint_y=None, height=dp(48),
        )
        self.wait_label = MDLabel(
            text="0.5 ثانية", halign="center",
            size_hint_y=None, height=dp(28),
            theme_text_color="Custom", text_color=(0.2, 1, 0.6, 1),
        )
        self.wait_slider.bind(
            value=lambda i, v: setattr(self.wait_label, 'text', f"{v:.1f} ثانية")
        )
        content.add_widget(self.wait_slider)
        content.add_widget(self.wait_label)

        # ── Relax mode ──────────────────────────────────
        self.relax_btn = MDRaisedButton(
            text="وضع الاسترخاء: OFF (3s كل 50 محاولة)",
            size_hint_y=None, height=dp(50),
        )
        self.relax_btn.bind(on_release=self.toggle_relax)
        content.add_widget(self.relax_btn)

        # ── Control buttons ─────────────────────────────
        ctrl = MDBoxLayout(
            orientation='horizontal', size_hint_y=None,
            height=dp(56), spacing=dp(8),
        )
        self.start_btn = MDRaisedButton(text="▶️ ابدأ")
        self.start_btn.bind(on_release=self.on_start)
        ctrl.add_widget(self.start_btn)

        self.pause_btn = MDFlatButton(text="⏸️ إيقاف مؤقت")
        self.pause_btn.bind(on_release=self.on_pause)
        self.pause_btn.disabled = True
        ctrl.add_widget(self.pause_btn)

        self.back_btn = MDFlatButton(text="↩️ رجوع")
        self.back_btn.bind(on_release=self.on_back)
        ctrl.add_widget(self.back_btn)
        content.add_widget(ctrl)

        # ── Login page button ───────────────────────────
        self.login_btn = MDRaisedButton(
            text="🔓 تسجيل الدخول لشبكة MikroTik",
            size_hint_y=None, height=dp(50),
        )
        self.login_btn.bind(on_release=self.on_open_login)
        content.add_widget(self.login_btn)

        # ── Dev tools ───────────────────────────────────
        self.dev_btn = MDFlatButton(
            text="🛠️ أدوات المطورين",
            size_hint_y=None, height=dp(50),
        )
        self.dev_btn.bind(on_release=self.on_dev_tools)
        content.add_widget(self.dev_btn)

        # ── Progress display ────────────────────────────
        self.progress_label = MDLabel(
            text="جاهز للبدء", halign="center",
            size_hint_y=None, height=dp(36),
            theme_text_color="Custom", text_color=(0.2, 1, 0.5, 1),
        )
        content.add_widget(self.progress_label)

        self.current_label = MDLabel(
            text="الكرت الحالي: ---", halign="center",
            size_hint_y=None, height=dp(28),
            theme_text_color="Custom", text_color=(1, 0.9, 0.3, 1),
        )
        content.add_widget(self.current_label)

        # ── Recent valid list ───────────────────────────
        content.add_widget(MDLabel(
            text="[b]🟢 آخر 8 كروت صحيحة:[/b]",
            markup=True, size_hint_y=None, height=dp(28),
        ))
        self.recent_box = MDBoxLayout(
            orientation='vertical', size_hint_y=None,
            spacing=dp(4),
        )
        self.recent_box.bind(minimum_height=self.recent_box.setter('height'))
        content.add_widget(self.recent_box)

        # ── Log ─────────────────────────────────────────
        content.add_widget(MDLabel(
            text="[b]📜 السجل:[/b]", markup=True,
            size_hint_y=None, height=dp(28),
        ))
        self.log_box = MDBoxLayout(
            orientation='vertical', size_hint_y=None,
            spacing=dp(2),
        )
        self.log_box.bind(minimum_height=self.log_box.setter('height'))
        content.add_widget(self.log_box)

        scroll.add_widget(content)
        root.add_widget(scroll)
        self.add_widget(root)

        self._render_recent()

    # ──────────────────────────────────────────────────
    # UI helpers
    # ──────────────────────────────────────────────────
    def set_log(self, msg):
        lbl = MDLabel(
            text=f"• {msg}", size_hint_y=None, height=dp(24),
            theme_text_color="Custom", text_color=(0.85, 0.85, 0.85, 1),
        )
        self.log_box.add_widget(lbl)
        if len(self.log_box.children) > 30:
            self.log_box.remove_widget(self.log_box.children[-1])

    def _render_recent(self):
        self.recent_box.clear_widgets()
        if not self.recent_valid:
            self.recent_box.add_widget(MDLabel(
                text="لا توجد كروت صحيحة بعد",
                halign="center", size_hint_y=None, height=dp(28),
                theme_text_color="Secondary",
            ))
            return
        for item in self.recent_valid[-8:]:
            card = MDCard(
                orientation='horizontal', size_hint_y=None, height=dp(46),
                padding=dp(8), spacing=dp(8),
                md_bg_color=(0.08, 0.55, 0.28, 1),
                radius=[dp(8), dp(8), dp(8), dp(8)],
            )
            card.add_widget(MDLabel(
                text=f"🎫 {item['voucher']}", halign="left",
                theme_text_color="Custom", text_color=(1, 1, 1, 1),
            ))
            card.add_widget(MDLabel(
                text=item.get('time', ''), halign="right",
                size_hint_x=0.3,
                theme_text_color="Custom", text_color=(0.9, 1, 0.9, 1),
            ))
            self.recent_box.add_widget(card)

    def _update_progress(self, attempts, total, rate, current, errors):
        self.progress_label.text = (
            f"محاولات: {attempts}/{total} | سرعة: {rate:.1f}/s | أخطاء: {errors}"
        )
        self.current_label.text = f"الكرت الحالي: {current}"

    def _on_found(self, voucher, status, recent):
        self.set_log(f"✅ كرت صحيح: {voucher}")
        self.recent_valid = recent
        self._render_recent()
        if PLYER:
            try:
                notification.notify(
                    title="🎉 تم إيجاد كرت صحيح!",
                    message=f"الكرت: {voucher}",
                    timeout=10,
                )
            except Exception:
                pass

    def _on_finish(self, reason):
        self.start_btn.disabled = False
        self.pause_btn.disabled = True
        self.pause_btn.text = "⏸️ إيقاف مؤقت"
        if PLYER:
            try:
                wakelock.disable()
            except Exception:
                pass
        if reason == "found":
            self.set_log("🎉 اكتمل البحث بنجاح")
        elif reason == "stopped":
            self.set_log("⏹️ تم الإيقاف")
        elif reason == "already_logged_in":
            self.set_log("ℹ️ يوجد كرت مسجل بالفعل")
        elif reason == "form_error":
            self.set_log("❌ تعذّر العثور على نموذج الدخول")
        self.finder = None

    # ──────────────────────────────────────────────────
    # Handlers
    # ──────────────────────────────────────────────────
    def toggle_relax(self, instance):
        self.relax_enabled = not self.relax_enabled
        self.relax_btn.text = (
            "وضع الاسترخاء: ON (3s كل 50 محاولة)"
            if self.relax_enabled else
            "وضع الاسترخاء: OFF (3s كل 50 محاولة)"
        )

    def on_verify_network(self, instance):
        url = self.url_field.text.strip()
        if not url:
            self.set_log("⚠️ أدخل رابط الشبكة أولاً")
            return
        self.set_log(f"🔍 جاري فحص الشبكة {url} ...")
        threading.Thread(target=self._verify_thread, args=(url,), daemon=True).start()

    def _verify_thread(self, url):
        async def _check():
            f = Finder(url, var_digits=6, max_attempts=1,
                       parallel=1, wait_delay=0.1, data_dir=".")
            await f.init_session()
            st, _ = await f.get_status_raw(wid=0)
            await f.close_session()
            return st
        try:
            st = asyncio.run(_check())
        except Exception as e:
            Clock.schedule_once(lambda dt: self.set_log(f"❌ خطأ: {e}"), 0)
            return
        if st and status_is_active(st):
            user = get_status_username(st)
            if user:
                Clock.schedule_once(lambda dt: self.set_log(f"✅ يوجد كرت مسجل: {user}"), 0)
            else:
                Clock.schedule_once(lambda dt: self.set_log("ℹ️ جلسة نشطة لكن الراوتر يخفي اسم الكرت"), 0)
        else:
            Clock.schedule_once(lambda dt: self.set_log("✅ لا يوجد كرت مسجل — الشبكة جاهزة للتخمين"), 0)

    def on_start(self, instance):
        if self.finder is not None:
            return
        url = self.url_field.text.strip()
        if not url:
            self.set_log("⚠️ أدخل رابط الشبكة")
            return

        prefix = self.prefix_field.text.strip()
        suffix = self.suffix_field.text.strip()
        try:
            digits = int(self.digits_field.text or "6")
        except ValueError:
            digits = 6
        try:
            attempts = int(self.attempts_field.text or "10000")
        except ValueError:
            attempts = 10000

        allowed = self.allowed_digits_field.text.strip()
        network = self.network_name_field.text.strip()
        parallel = int(self.parallel_slider.value)
        wait = float(self.wait_slider.value)
        relax = self.relax_enabled

        if PLYER:
            try:
                wakelock.enable()
            except Exception:
                pass

        self.start_btn.disabled = True
        self.pause_btn.disabled = False
        self.set_log("⏳ جاري البدء...")
        self.recent_valid = []
        self._render_recent()

        self.finder_thread = threading.Thread(
            target=self._run_finder,
            args=(url, prefix, suffix, digits, attempts,
                  parallel, wait, allowed, relax, network),
            daemon=True,
        )
        self.finder_thread.start()

    def _run_finder(self, url, prefix, suffix, digits, attempts,
                    parallel, wait, allowed, relax, network):
        def cb_progress(a, total, rate, current, errors):
            Clock.schedule_once(
                lambda dt: self._update_progress(a, total, rate, current, errors), 0)

        def cb_found(v, st, recent):
            Clock.schedule_once(lambda dt: self._on_found(v, st, recent), 0)

        def cb_log(msg):
            Clock.schedule_once(lambda dt: self.set_log(msg), 0)

        def cb_finish(reason):
            Clock.schedule_once(lambda dt: self._on_finish(reason), 0)

        data_dir = self.user_data_dir if ANDROID else "."
        try:
            os.makedirs(data_dir, exist_ok=True)
        except Exception:
            data_dir = "."

        self.finder = Finder(
            url=url, prefix=prefix, suffix=suffix,
            var_digits=digits, max_attempts=attempts,
            parallel=parallel, wait_delay=wait,
            allowed_digits=allowed, relax_mode=relax,
            network_name=network, data_dir=data_dir,
            on_progress=cb_progress, on_found=cb_found,
            on_log=cb_log, on_finish=cb_finish,
        )
        self.finder_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.finder_loop)
        try:
            self.finder_loop.run_until_complete(self.finder.run())
        except Exception as e:
            cb_log(f"❌ خطأ: {e}")
            cb_finish("error")

    def on_pause(self, instance):
        if self.finder is None:
            return
        if self.pause_btn.text.startswith("⏸️"):
            self.finder.pause()
            self.pause_btn.text = "▶️ استئناف"
            self.set_log("⏸️ تم الإيقاف المؤقت")
        else:
            self.finder.resume()
            self.pause_btn.text = "⏸️ إيقاف مؤقت"
            self.set_log("▶️ تم الاستئناف")

    def on_back(self, instance):
        if self.finder is not None:
            self.finder.stop()
            self.set_log("⏹️ جاري الإيقاف...")
        else:
            self.set_log("ℹ️ لا يوجد بحث نشط")

    def on_open_login(self, instance):
        url = self.url_field.text.strip() or "http://192.168.88.1"
        if not url.lower().startswith(("http://", "https://")):
            url = "http://" + url
        if ANDROID:
            try:
                from jnius import autoclass
                Intent = autoclass('android.content.Intent')
                Uri = autoclass('android.net.Uri')
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                intent = Intent(Intent.ACTION_VIEW)
                intent.setData(Uri.parse(url))
                PythonActivity.mActivity.startActivity(intent)
                self.set_log(f"🔓 فتح صفحة تسجيل الدخول: {url}")
            except Exception as e:
                self.set_log(f"❌ فشل فتح المتصفح: {e}")
        else:
            import webbrowser
            webbrowser.open(url)
            self.set_log(f"🔓 فتح: {url}")

    def on_dev_tools(self, instance):
        info = (
            "[b]معلومات التشخيص[/b]\n\n"
            f"• المنصة: {'Android' if ANDROID else 'Desktop'}\n"
            f"• إشعارات: {'متاحة' if PLYER else 'غير متاحة'}\n"
            f"• المسار: {self.user_data_dir if ANDROID else '.'}\n\n"
            "[b]الملفات المحفوظة:[/b]\n"
            "history_<name>.db — محاولات كل شبكة\n"
            "valid_<name>.txt — الكروت الصحيحة\n\n"
            "[b]لتشغيل البحث في الخلفية:[/b]\n"
            "افتح صفحة تسجيل الدخول ← اضغط زر Home ← التطبيق يستمر."
        )
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title="🛠️ أدوات المطورين",
            text=info,
            buttons=[MDFlatButton(
                text="إغلاق",
                on_release=lambda x: self.dialog.dismiss(),
            )],
        )
        self.dialog.open()


class MikroTikApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Cyan"
        self.theme_cls.accent_palette = "Teal"

        if ANDROID:
            try:
                request_permissions([
                    Permission.INTERNET,
                    Permission.ACCESS_NETWORK_STATE,
                    Permission.WAKE_LOCK,
                    Permission.POST_NOTIFICATIONS,
                ])
            except Exception:
                pass

        sm = ScreenManager()
        sm.add_widget(MainScreen(name="main"))
        return sm


if __name__ == "__main__":
    MikroTikApp().run()
