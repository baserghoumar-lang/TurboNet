[app]
title = TurboNet
package.name = turbonet
package.domain = org.turbonet
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3,kivy,flask,werkzeug,jinja2,itsdangerous,click,markupsafe,qrcode,routeros-api,six,pyjnius,android
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE
android.api = 33
android.minapi = 21
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
