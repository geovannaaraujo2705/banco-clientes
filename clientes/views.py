import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from . import services
from .models import Agencia, Cliente, Conta

def _corpo(request):
    try:
        return json.loads(request.body or '{}')
    except json.JSONDecodeError:
        raise services.ErroRegraNegocio('VALIDACAO', 'JSON invalido.', status=400)

def _erro(e):
    return JsonResponse(
        {'erro': {'codigo': e.codigo, 'mensagem': e.mensagem}},
        status=e.status,
    )

def _cliente_json(cliente):
    dados = {
        'id': cliente.id, 'tipo': cliente.tipo, 'nome': cliente.nome,
        'email': cliente.email, 'telefone': cliente.telefone,
        'endereco': cliente.endereco, 'ativo': cliente.ativo,
    }
    if cliente.tipo == 'PF':
        pf = cliente.pessoa_fisica
        dados.update({
            'cpf': pf.cpf,
            'data_nascimento': pf.data_nascimento.isoformat(),
            'renda_mensal': str(pf.renda_mensal),
        })
    else:
        pj = cliente.pessoa_juridica
        dados.update({
            'cnpj': pj.cnpj, 'razao_social': pj.razao_social,
            'nome_fantasia': pj.nome_fantasia,
            'data_abertura': pj.data_abertura.isoformat() if pj.data_abertura else None,
        })
    return dados

def _agencia_json(agencia):
    return {
        'id': agencia.id, 'codigo': agencia.codigo, 'nome': agencia.nome,
        'endereco': agencia.endereco, 'cidade': agencia.cidade,
        'uf': agencia.uf, 'telefone': agencia.telefone, 'ativa': agencia.ativa,
    }

def _conta_json(conta):
    return {
        'id': conta.id, 'cliente_id': conta.cliente_id,
        'agencia_id': conta.agencia_id, 'numero': conta.numero,
        'digito': conta.digito, 'tipo': conta.tipo,
        'saldo': format(conta.saldo, '.2f'),
        'limite_cheque_especial': str(conta.limite_cheque_especial),
        'status': conta.status,
        'data_abertura': conta.data_abertura.isoformat(),
        'data_encerramento': conta.data_encerramento.isoformat() if conta.data_encerramento else None,
    }

def _nao_encontrado(recurso):
    return JsonResponse(
        {'erro': {'codigo': 'NAO_ENCONTRADO', 'mensagem': f'{recurso} nao encontrado.'}},
        status=404,
    )

@csrf_exempt
def clientes(request):
    try:
        if request.method == 'GET':
            qs = Cliente.objects.all().order_by('id')
            if request.GET.get('tipo'):
                qs = qs.filter(tipo=request.GET['tipo'].upper())
            if request.GET.get('ativo') is not None:
                qs = qs.filter(ativo=request.GET['ativo'].lower() == 'true')
            return JsonResponse([_cliente_json(c) for c in qs], safe=False)
        if request.method == 'POST':
            d = _corpo(request)
            if d.get('tipo', '').upper() == 'PF':
                cliente = services.criar_cliente_pf(
                    nome=d['nome'], cpf=d['cpf'],
                    data_nascimento=d['data_nascimento'],
                    renda_mensal=d.get('renda_mensal', 0),
                    email=d.get('email'), telefone=d.get('telefone'),
                    endereco=d.get('endereco'),
                )
            elif d.get('tipo', '').upper() == 'PJ':
                cliente = services.criar_cliente_pj(
                    nome=d['nome'], cnpj=d['cnpj'],
                    razao_social=d['razao_social'],
                    nome_fantasia=d.get('nome_fantasia'),
                    data_abertura=d.get('data_abertura'),
                    email=d.get('email'), telefone=d.get('telefone'),
                    endereco=d.get('endereco'),
                )
            else:
                raise services.ErroRegraNegocio('VALIDACAO', 'Tipo deve ser PF ou PJ.', status=400)
            return JsonResponse(_cliente_json(cliente), status=201)
    except services.ErroRegraNegocio as e:
        return _erro(e)
    except (KeyError, ValueError) as e:
        return _erro(services.ErroRegraNegocio('VALIDACAO', f'Campo invalido ou ausente: {e}', status=400))
    return JsonResponse({'erro': {'codigo': 'METODO', 'mensagem': 'Metodo nao permitido.'}}, status=405)

@csrf_exempt
def cliente_detalhe(request, cliente_id):
    cliente = Cliente.objects.filter(id=cliente_id).first()
    if cliente is None:
        return _nao_encontrado('Cliente')
    try:
        if request.method == 'GET':
            return JsonResponse(_cliente_json(cliente))
        if request.method == 'PATCH':
            d = _corpo(request)
            for campo in ('nome', 'email', 'telefone', 'endereco'):
                if campo in d:
                    setattr(cliente, campo, d[campo])
            cliente.save()
            if cliente.tipo == 'PF' and 'renda_mensal' in d:
                cliente.pessoa_fisica.renda_mensal = d['renda_mensal']
                cliente.pessoa_fisica.save(update_fields=['renda_mensal'])
            return JsonResponse(_cliente_json(cliente))
        if request.method == 'DELETE':
            services.desativar_cliente(cliente)
            return JsonResponse(_cliente_json(cliente))
    except services.ErroRegraNegocio as e:
        return _erro(e)
    return JsonResponse({'erro': {'codigo': 'METODO', 'mensagem': 'Metodo nao permitido.'}}, status=405)

@csrf_exempt
def agencias(request):
    try:
        if request.method == 'GET':
            qs = Agencia.objects.all().order_by('codigo')
            if request.GET.get('ativa') is not None:
                qs = qs.filter(ativa=request.GET['ativa'].lower() == 'true')
            return JsonResponse([_agencia_json(a) for a in qs], safe=False)
        if request.method == 'POST':
            d = _corpo(request)
            agencia = services.criar_agencia(
                codigo=d['codigo'], nome=d['nome'],
                endereco=d.get('endereco'), cidade=d.get('cidade'),
                uf=d.get('uf'), telefone=d.get('telefone'),
            )
            return JsonResponse(_agencia_json(agencia), status=201)
    except services.ErroRegraNegocio as e:
        return _erro(e)
    except (KeyError, ValueError) as e:
        return _erro(services.ErroRegraNegocio('VALIDACAO', f'Campo invalido ou ausente: {e}', status=400))
    return JsonResponse({'erro': {'codigo': 'METODO', 'mensagem': 'Metodo nao permitido.'}}, status=405)

@csrf_exempt
def agencia_detalhe(request, agencia_id):
    agencia = Agencia.objects.filter(id=agencia_id).first()
    if agencia is None:
        return _nao_encontrado('Agencia')
    try:
        if request.method == 'GET':
            return JsonResponse(_agencia_json(agencia))
        if request.method == 'PATCH':
            d = _corpo(request)
            for campo in ('nome', 'endereco', 'cidade', 'uf', 'telefone'):
                if campo in d:
                    setattr(agencia, campo, d[campo])
            agencia.save()
            return JsonResponse(_agencia_json(agencia))
        if request.method == 'DELETE':
            services.desativar_agencia(agencia)
            return JsonResponse(_agencia_json(agencia))
    except services.ErroRegraNegocio as e:
        return _erro(e)
    return JsonResponse({'erro': {'codigo': 'METODO', 'mensagem': 'Metodo nao permitido.'}}, status=405)

@csrf_exempt
def contas(request):
    try:
        if request.method == 'GET':
            qs = Conta.objects.all().order_by('id')
            for campo in ('cliente_id', 'agencia_id', 'tipo', 'status'):
                if request.GET.get(campo):
                    valor = request.GET[campo]
                    qs = qs.filter(**{campo: valor.upper() if campo in ('tipo', 'status') else valor})
            return JsonResponse([_conta_json(c) for c in qs], safe=False)
        if request.method == 'POST':
            d = _corpo(request)
            cliente = Cliente.objects.filter(id=d.get('cliente_id')).first()
            if cliente is None:
                return _nao_encontrado('Cliente')
            agencia = Agencia.objects.filter(id=d.get('agencia_id')).first()
            if agencia is None:
                return _nao_encontrado('Agencia')
            conta = services.abrir_conta(
                cliente=cliente, agencia=agencia, tipo=d.get('tipo'),
                limite_cheque_especial=d.get('limite_cheque_especial'),
            )
            return JsonResponse(_conta_json(conta), status=201)
    except services.ErroRegraNegocio as e:
        return _erro(e)
    except (KeyError, ValueError) as e:
        return _erro(services.ErroRegraNegocio('VALIDACAO', f'Campo invalido ou ausente: {e}', status=400))
    return JsonResponse({'erro': {'codigo': 'METODO', 'mensagem': 'Metodo nao permitido.'}}, status=405)

@csrf_exempt
def conta_detalhe(request, conta_id):
    conta = Conta.objects.filter(id=conta_id).first()
    if conta is None:
        return _nao_encontrado('Conta')
    try:
        if request.method == 'GET':
            return JsonResponse(_conta_json(conta))
        if request.method == 'DELETE':
            services.encerrar_conta(conta)
            return JsonResponse(_conta_json(conta))
    except services.ErroRegraNegocio as e:
        return _erro(e)
    return JsonResponse({'erro': {'codigo': 'METODO', 'mensagem': 'Metodo nao permitido.'}}, status=405)