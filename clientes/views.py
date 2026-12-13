from django.http import JsonResponse
from .models import Cliente

def buscar_por_cpf(request, cpf):
    try:
        cliente = Cliente.objects.get(cpf=cpf)
        return JsonResponse({"nome": cliente.nome, "cpf": cliente.cpf, "email": cliente.email, "telefone": cliente.telefone})
    except Cliente.DoesNotExist:
        return JsonResponse({"erro": "Cliente nao encontrado"}, status=404)
