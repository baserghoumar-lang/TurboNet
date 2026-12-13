import threading
from kivy.app import App
from kivy.uix.label import Label
from kivy.clock import Clock
from android.runnable import run_on_ui_thread
from jnius import autoclass
from flask_app import app

WebView = autoclass('android.webkit.WebView')
WebViewClient = autoclass('android.webkit.WebViewClient')
activity = autoclass('org.kivy.android.PythonActivity').mActivity

class TurboNetApp(App):
    def build(self):
        threading.Thread(target=lambda: app.run(host="127.0.0.1", port=5000, threaded=True), daemon=True).start()
        Clock.schedule_once(self.open_webview, 2)
        return Label(text="Chargement TurboNet...")

    @run_on_ui_thread
    def open_webview(self, *args):
        webview = WebView(activity)
        settings = webview.getSettings()
        settings.setJavaScriptEnabled(True)
        settings.setDomStorageEnabled(True)
        webview.setWebViewClient(WebViewClient())
        activity.setContentView(webview)
        webview.loadUrl("http://127.0.0.1:5000")

if __name__ == "__main__":
    TurboNetApp().run()
