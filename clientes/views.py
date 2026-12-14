import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Cliente, Fatura, Agencia, Conta

@csrf_exempt
def buscar_cliente_por_cpf(request, cpf):
    if request.method == "POST":
        dados = json.loads(request.body)
        cliente = Cliente.objects.create(
            nome=dados.get("nome"),
            cpf=dados.get("cpf"),
            email=dados.get("email"),
            telefone=dados.get("telefone"),
            cidade=dados.get("cidade", ""),
            nascimento=dados.get("nascimento") or None,
        )
        return JsonResponse({"mensagem": "Cliente criado!", "id": cliente.id}, status=201)
    return JsonResponse({"erro": "Use POST"}, status=400)

def buscar_cliente(request, cpf):
    try:
        cliente = Cliente.objects.get(cpf=cpf)
        return JsonResponse({
            "nome": cliente.nome,
            "cpf": cliente.cpf,
            "email": cliente.email,
            "telefone": cliente.telefone,
            "cidade": cliente.cidade,
            "nascimento": str(cliente.nascimento),
        })
    except Cliente.DoesNotExist:
       return JsonResponse({"erro": "Cliente nao encontrado"}, status=404)
def listar_clientes(request):
    clientes = Cliente.objects.all().values("nome", "cpf", "email", "telefone", "cidade", "nascimento")
    return JsonResponse(list(clientes), safe=False)

@csrf_exempt
def criar_cliente(request):
    if request.method != "POST":
        return JsonResponse({"erro": "Use POST"}, status=405)
    dados = json.loads(request.body or "{}")
    cliente = Cliente.objects.create(
        cpf=dados.get("cpf"),
        nome=dados.get("nome"),
        email=dados.get("email"),
        telefone=dados.get("telefone"),
        cidade=dados.get("cidade"),
    )
    return JsonResponse({"id": cliente.id, "cpf": cliente.cpf, "nome": cliente.nome}, status=201)

def listar_faturas(request, cliente_id):
    faturas = Fatura.objects.filter(cliente_id=cliente_id).values("id", "cliente_id", "valor", "vencimento", "status")
    return JsonResponse(list(faturas), safe=False)

@csrf_exempt
def criar_fatura(request):
    dados = json.loads(request.body or "{}")
    fatura = Fatura.objects.create(
        cliente_id=dados.get("cliente_id"),
        valor=dados.get("valor"),
        vencimento=dados.get("vencimento"),
    )
    return JsonResponse({"id": fatura.id, "status": fatura.status}, status=201)

@csrf_exempt
def pagar_fatura(request, id):
    fatura = get_object_or_404(Fatura, id=id)
    fatura.status = "PAGA"
    fatura.save()
    return JsonResponse({"id": fatura.id, "status": fatura.status})

def relatorio_atrasadas(request):
    faturas = Fatura.objects.filter(status="ATRASADA").values("id", "cliente_id", "valor", "vencimento", "status")
    return JsonResponse(list(faturas), safe=False)

def listar_agencias(request):
    agencias = Agencia.objects.all().values("id", "codigo", "nome", "ativa")
    return JsonResponse(list(agencias), safe=False)

@csrf_exempt
def criar_agencia(request):
    dados = json.loads(request.body or "{}")
    agencia = Agencia.objects.create(
        codigo=dados.get("codigo"),
        nome=dados.get("nome"),
    )
    return JsonResponse({"id": agencia.id, "numero": agencia.numero}, status=201)

@csrf_exempt
def desativar_agencia(request, id):
    agencia = get_object_or_404(Agencia, id=id)
    agencia.ativa = False
    agencia.save()
    return JsonResponse({"id": agencia.id, "ativa": False})

def listar_contas(request):
    contas = Conta.objects.all().values("id", "numero", "cliente_id", "agencia_id", "tipo", "status", "saldo")
    return JsonResponse(list(contas), safe=False)

@csrf_exempt
def criar_conta(request):
    dados = json.loads(request.body or "{}")
    conta = Conta.objects.create(
        numero=dados.get("numero"),
        agencia_id=dados.get("agencia_id"),
        cliente_id=dados.get("cliente_id"),
        tipo=dados.get("tipo", "CORRENTE"),
    )
    return JsonResponse({"id": conta.id, "numero": conta.numero}, status=201)