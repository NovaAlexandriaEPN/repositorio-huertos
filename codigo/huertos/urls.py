"""Rutas globales: incluyen las cuatro aplicaciones del dominio."""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path('cuentas/', include('cuentas.urls')),
    path('catalogo/', include('catalogo.urls')),
    path('comunidades/', include('comunidades.urls')),
    path('actividades/', include('actividades.urls')),
    path('mapa/', include('mapa.urls')),
    path('foro/', include('foro.urls')),
    path('supervision/', include('supervision.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
