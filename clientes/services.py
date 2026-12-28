import re
from datetime import date
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .models import Agencia, Cliente, Conta, PessoaFisica, PessoaJuridica

class ErroRegraNegocio(Exception):
    def __init__(self, codigo, mensagem, status=409):
        self.codigo = codigo
        self.mensagem = mensagem
        self.status = status
        super().__init__(mensagem)

def _so_digitos(valor):
    return re.sub(r'\D', '', str(valor or ''))

def validar_cpf(cpf):
    digitos = _so_digitos(cpf)
    if len(digitos) != 11 or digitos == digitos[0] * 11:
        raise ErroRegraNegocio('RN-01', 'CPF invalido.', status=400)
    for tamanho in (9, 10):
        soma = sum(int(digitos[i]) * (tamanho + 1 - i) for i in range(tamanho))
        resto = (soma * 10) % 11
        if resto == 10:
            resto = 0
        if resto != int(digitos[tamanho]):
            raise ErroRegraNegocio('RN-01', 'CPF invalido.', status=400)
    return digitos

def validar_cnpj(cnpj):
    digitos = _so_digitos(cnpj)
    if len(digitos) != 14 or digitos == digitos[0] * 14:
        raise ErroRegraNegocio('RN-02', 'CNPJ invalido.', status=400)
    for tamanho, pesos in ((12, [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]),
                           (13, [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])):
        soma = sum(int(d) * p for d, p in zip(digitos[:tamanho], pesos))
        resto = soma % 11
        esperado = 0 if resto < 2 else 11 - resto
        if esperado != int(digitos[tamanho]):
            raise ErroRegraNegocio('RN-02', 'CNPJ invalido.', status=400)
    return digitos

def _idade(data_nascimento):
    hoje = date.today()
    return hoje.year - data_nascimento.year - (
        (hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day)
    )

def _para_data(valor):
    if isinstance(valor, date):
        return valor
    return date.fromisoformat(str(valor))

@transaction.atomic
def criar_cliente_pf(nome, cpf, data_nascimento, renda_mensal=0, email=None, telefone=None, endereco=None):
    cpf = validar_cpf(cpf)
    if PessoaFisica.objects.filter(cpf=cpf).exists():
        raise ErroRegraNegocio('RN-01', 'CPF ja cadastrado.')
    nascimento = _para_data(data_nascimento)
    if _idade(nascimento) < 18:
        raise ErroRegraNegocio('RN-03', 'Cliente deve ser maior de 18 anos.')
    cliente = Cliente.objects.create(
        tipo='PF', nome=nome, email=email or None,
        telefone=telefone or None, endereco=endereco or None,
    )
    PessoaFisica.objects.create(
        cliente=cliente, cpf=cpf, data_nascimento=nascimento,
        renda_mensal=Decimal(str(renda_mensal or 0)),
    )
    return cliente

@transaction.atomic
def criar_cliente_pj(nome, cnpj, razao_social, nome_fantasia=None, data_abertura=None, email=None, telefone=None, endereco=None):
    cnpj = validar_cnpj(cnpj)
    if PessoaJuridica.objects.filter(cnpj=cnpj).exists():
        raise ErroRegraNegocio('RN-02', 'CNPJ ja cadastrado.')
    cliente = Cliente.objects.create(
        tipo='PJ', nome=nome, email=email or None,
        telefone=telefone or None, endereco=endereco or None,
    )
    PessoaJuridica.objects.create(
        cliente=cliente, cnpj=cnpj, razao_social=razao_social,
        nome_fantasia=nome_fantasia or None,
        data_abertura=_para_data(data_abertura) if data_abertura else None,
    )
    return cliente

def criar_agencia(codigo, nome, endereco=None, cidade=None, uf=None, telefone=None):
    codigo = _so_digitos(codigo)
    if len(codigo) != 4:
        raise ErroRegraNegocio('VALIDACAO', 'Codigo da agencia deve ter 4 digitos.', status=400)
    if Agencia.objects.filter(codigo=codigo).exists():
        raise ErroRegraNegocio('VALIDACAO', 'Codigo de agencia ja cadastrado.')
    return Agencia.objects.create(
        codigo=codigo, nome=nome, endereco=endereco or None,
        cidade=cidade or None, uf=(uf or '').upper() or None,
        telefone=telefone or None,
    )

def desativar_agencia(agencia):
    if agencia.contas.exclude(status='ENCERRADA').exists():
        raise ErroRegraNegocio('RN-09', 'Agencia possui contas abertas.')
    agencia.ativa = False
    agencia.save(update_fields=['ativa'])
    return agencia

def desativar_cliente(cliente):
    if cliente.contas.exclude(status='ENCERRADA').exists():
        raise ErroRegraNegocio('RN-10', 'Cliente possui contas abertas.')
    cliente.ativo = False
    cliente.save(update_fields=['ativo'])
    return cliente

def _digito_verificador(numero):
    soma = sum(int(d) * (i + 2) for i, d in enumerate(reversed(numero)))
    digito = 11 - (soma % 11)
    return '0' if digito >= 10 else str(digito)

def _proximo_numero(agencia):
    numeros = [
        int(n) for n in agencia.contas.values_list('numero', flat=True)
        if str(n).isdigit()
    ]
    proximo = (max(numeros) + 1) if numeros else 1
    return str(proximo).zfill(5)

@transaction.atomic
def abrir_conta(cliente, agencia, tipo, limite_cheque_especial=None):
    tipo = str(tipo or '').upper()
    if tipo not in ('CORRENTE', 'POUPANCA'):
        raise ErroRegraNegocio('RN-08', 'Tipo de conta invalido.', status=400)
    if not agencia.ativa:
        raise ErroRegraNegocio('RN-06', 'Agencia inativa.')
    if not cliente.ativo:
        raise ErroRegraNegocio('RN-06', 'Cliente inativo.')
    if cliente.tipo == 'PJ' and tipo == 'POUPANCA':
        raise ErroRegraNegocio('RN-04', 'Pessoa juridica nao pode abrir conta poupanca.')
    if tipo == 'POUPANCA' and cliente.contas.filter(
        agencia=agencia, tipo='POUPANCA'
    ).exclude(status='ENCERRADA').exists():
        raise ErroRegraNegocio('RN-05', 'Cliente ja possui conta poupanca nesta agencia.')

    if tipo == 'POUPANCA':
        limite = Decimal('0')
    elif cliente.tipo == 'PF':
        teto = cliente.pessoa_fisica.renda_mensal * Decimal('0.30')
        limite = teto if limite_cheque_especial is None else Decimal(str(limite_cheque_especial))
        if limite < 0 or limite > teto:
            raise ErroRegraNegocio('RN-12', 'Limite acima de 30% da renda mensal.')
    else:
        teto = Decimal('50000')
        limite = Decimal('0') if limite_cheque_especial is None else Decimal(str(limite_cheque_especial))
        if limite < 0 or limite > teto:
            raise ErroRegraNegocio('RN-12', 'Limite acima de R$ 50.000,00.')

    numero = _proximo_numero(agencia)
    return Conta.objects.create(
        cliente=cliente, agencia=agencia, numero=numero,
        digito=_digito_verificador(numero), tipo=tipo,
        limite_cheque_especial=limite, status='ATIVA',
    )

def encerrar_conta(conta):
    if conta.saldo != 0:
        raise ErroRegraNegocio('RN-11', 'Conta so pode ser encerrada com saldo zero.')
    conta.status = 'ENCERRADA'
    conta.data_encerramento = timezone.now()
    conta.save(update_fields=['status', 'data_encerramento'])
    return conta