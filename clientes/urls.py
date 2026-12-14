from django.urls import path
from . import views

urlpatterns = [
    path("clientes/<str:cpf>/", views.buscar_cliente_por_cpf),
    path("clientes/", views.listar_clientes),
    path("clientes/criar/", views.criar_cliente),
    path("clientes/<int:cliente_id>/faturas/", views.listar_faturas),
    path("clientes/<int:cliente_id>/faturas/criar/", views.criar_fatura),
    path("faturas/<int:fatura_id>/pagar/", views.pagar_fatura),
    path("faturas/atrasadas/", views.relatorio_atrasadas),
    path("agencias/", views.listar_agencias),
    path("agencias/criar/", views.criar_agencia),
    path("agencias/<int:agencia_id>/desativar/", views.desativar_agencia),
    path("clientes/", views.listar_clientes),
    path("clientes/criar/", views.criar_cliente),
    path("contas/", views.listar_contas),
    path("contas/criar/", views.criar_conta),
]
    