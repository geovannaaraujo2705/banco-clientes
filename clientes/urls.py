from django.urls import path

from . import views

urlpatterns = [
    path('clientes/', views.clientes),
    path('clientes/<int:cliente_id>/', views.cliente_detalhe),
    path('agencias/', views.agencias),
    path('agencias/<int:agencia_id>/', views.agencia_detalhe),
    path('contas/', views.contas),
    path('contas/<int:conta_id>/', views.conta_detalhe),
]