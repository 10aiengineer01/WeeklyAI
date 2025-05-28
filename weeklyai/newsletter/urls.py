from django.urls import path
from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("subscribe/", views.subscribe, name="subscribe"),
    path("verify/<uuid:user_id>/", views.verify, name="verify"),
    path("unsubscribe/<str:email>/", views.unsubscribe, name="unsubscribe"),
    path("impressum/", views.impressum, name="impressum"),
    path("datenschutz/", views.datenschutz, name="datenschutz"),
]
