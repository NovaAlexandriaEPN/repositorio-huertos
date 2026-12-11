from django.urls import path

from . import views

app_name = "catalogo"
urlpatterns = [
    path("plantas/", views.lista_plantas, name="lista_plantas"),
    path("plantas/<slug:codigo>/", views.detalle_planta, name="detalle_planta"),
    path("gestion/", views.gestion_plantas, name="gestion_plantas"),
    path("gestion/nueva/", views.crear_planta, name="crear_planta"),
    path("gestion/<slug:codigo>/editar/", views.editar_planta, name="editar_planta"),
    path("gestion/<slug:codigo>/retirar/", views.retirar_planta, name="retirar_planta"),
    path("gestion/<slug:codigo>/reactivar/", views.reactivar_planta, name="reactivar_planta"),
    path("guia/", views.guia, name="guia"),
    path("calendario/", views.calendario, name="calendario"),
    path("fuentes/", views.fuentes, name="fuentes"),
]
