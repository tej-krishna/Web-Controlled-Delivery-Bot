from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("store-latest-path/", views.store_latest_path),
    path("esp/get-path/", views.esp_get_path),
    path("esp/confirm-ready/", views.esp_confirm_ready),
    path("esp/check-ready/", views.esp_check_ready),
    path("bot-control/", views.bot_control),
]
