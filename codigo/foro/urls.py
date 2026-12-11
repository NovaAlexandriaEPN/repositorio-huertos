from django.urls import path

from . import views

app_name = "foro"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("nuevo/", views.nuevo_tema, name="nuevo_tema"),
    path("reportes/", views.reportes_pendientes, name="reportes"),
    path("<int:tema_id>/", views.tema, name="tema"),
    path("<int:tema_id>/responder/", views.responder, name="responder"),
    path("<str:tipo>/<int:pk>/reportar/", views.reportar_publicacion, name="reportar"),
    path("<str:tipo>/<int:pk>/ocultar/", views.ocultar_publicacion, name="ocultar"),
    path("<str:tipo>/<int:pk>/restaurar/", views.restaurar_publicacion, name="restaurar"),
    path("<str:tipo>/<int:pk>/descartar/", views.descartar_reportes, name="descartar_reportes"),
]
