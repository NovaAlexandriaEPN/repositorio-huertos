from django.urls import path

from . import views

app_name = "foro"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("nuevo/", views.nuevo_tema, name="nuevo_tema"),
    path("<int:tema_id>/", views.tema, name="tema"),
    path("<int:tema_id>/responder/", views.responder, name="responder"),
]
