from django.urls import path
from . import views

urlpatterns = [
    path("clientes/<str:cpf>/", views.buscar_por_cpf),
]