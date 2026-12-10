"""Rutas del módulo de supervisión MSP."""

from django.urls import path

from . import views

app_name = "supervision"

urlpatterns = [
    path("", views.panel, name="panel"),
    path("huertos/<int:huerto_id>/", views.ficha_huerto, name="ficha_huerto"),
    path("huertos/<int:huerto_id>/revisar/", views.revisar_huerto, name="revisar"),
]
