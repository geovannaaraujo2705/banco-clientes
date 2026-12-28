import json
from datetime import date
from decimal import Decimal

from django.test import Client, TestCase

from . import services
from .models import Agencia, Cliente, Conta

class RegrasNegocioTest(TestCase):
    def setUp(self):
        self.agencia = services.criar_agencia('0001', 'Central')
        self.outra_agencia = services.criar_agencia('0002', 'Norte')
        self.pf = services.criar_cliente_pf(
            'Maria Silva', '529.982.247-25', '1995-05-10', renda_mensal=1000,
        )
        self.pj = services.criar_cliente_pj(
            'Empresa X', '11.222.333/0001-81', 'Empresa X LTDA',
        )

    def assertRegra(self, codigo, funcao, *args, **kwargs):
        with self.assertRaises(services.ErroRegraNegocio) as ctx:
            funcao(*args, **kwargs)
        self.assertEqual(ctx.exception.codigo, codigo)

    def test_rn01_cpf_invalido_e_duplicado(self):
        self.assertRegra('RN-01', services.criar_cliente_pf, 'A', '123', '2000-01-01')
        self.assertRegra('RN-01', services.criar_cliente_pf, 'B', '52998224725', '2000-01-01')

    def test_rn02_cnpj_invalido_e_duplicado(self):
        self.assertRegra('RN-02', services.criar_cliente_pj, 'A', '123', 'A LTDA')
        self.assertRegra('RN-02', services.criar_cliente_pj, 'B', '11222333000181', 'B LTDA')

    def test_rn03_menor_de_idade(self):
        nascimento = date.today().replace(year=date.today().year - 17)
        self.assertRegra(
            'RN-03', services.criar_cliente_pf,
            'Jovem', '111.444.777-35', nascimento,
        )

    def test_rn04_pj_sem_poupanca(self):
        self.assertRegra('RN-04', services.abrir_conta, self.pj, self.agencia, 'POUPANCA')

    def test_rn05_uma_poupanca_por_agencia(self):
        services.abrir_conta(self.pf, self.agencia, 'POUPANCA')
        self.assertRegra('RN-05', services.abrir_conta, self.pf, self.agencia, 'POUPANCA')
        conta = services.abrir_conta(self.pf, self.outra_agencia, 'POUPANCA')
        self.assertEqual(conta.tipo, 'POUPANCA')

    def test_rn06_agencia_ou_cliente_inativo(self):
        self.outra_agencia.ativa = False
        self.outra_agencia.save()
        self.assertRegra('RN-06', services.abrir_conta, self.pf, self.outra_agencia, 'CORRENTE')
        self.pf.ativo = False
        self.pf.save()
        self.assertRegra('RN-06', services.abrir_conta, self.pf, self.agencia, 'CORRENTE')

    def test_rn07_numero_gerado_sequencial(self):
        primeira = services.abrir_conta(self.pf, self.agencia, 'CORRENTE')
        segunda = services.abrir_conta(self.pj, self.agencia, 'CORRENTE')
        self.assertEqual(primeira.numero, '00001')
        self.assertEqual(segunda.numero, '00002')
        self.assertTrue(primeira.digito.isdigit())

    def test_rn08_tipo_invalido(self):
        self.assertRegra('RN-08', services.abrir_conta, self.pf, self.agencia, 'XYZ')

    def test_rn09_agencia_com_conta_aberta(self):
        services.abrir_conta(self.pf, self.agencia, 'CORRENTE')
        self.assertRegra('RN-09', services.desativar_agencia, self.agencia)

    def test_rn10_cliente_com_conta_aberta(self):
        services.abrir_conta(self.pf, self.agencia, 'CORRENTE')
        self.assertRegra('RN-10', services.desativar_cliente, self.pf)

    def test_rn11_encerrar_com_saldo(self):
        conta = services.abrir_conta(self.pf, self.agencia, 'CORRENTE')
        conta.saldo = Decimal('100')
        conta.save()
        self.assertRegra('RN-11', services.encerrar_conta, conta)
        conta.saldo = Decimal('0')
        conta.save()
        encerrada = services.encerrar_conta(conta)
        self.assertEqual(encerrada.status, 'ENCERRADA')
        self.assertIsNotNone(encerrada.data_encerramento)

    def test_rn12_limite_pf_e_pj(self):
        self.assertRegra(
            'RN-12', services.abrir_conta,
            self.pf, self.agencia, 'CORRENTE', limite_cheque_especial=301,
        )
        conta = services.abrir_conta(self.pf, self.agencia, 'CORRENTE')
        self.assertEqual(conta.limite_cheque_especial, Decimal('300.00'))
        self.assertRegra(
            'RN-12', services.abrir_conta,
            self.pj, self.agencia, 'CORRENTE', limite_cheque_especial=50001,
        )

class ApiTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.agencia = services.criar_agencia('0001', 'Central')

    def post_json(self, url, dados):
        return self.client.post(
            url, data=json.dumps(dados), content_type='application/json',
        )

    def test_criar_cliente_pf_e_listar(self):
        resposta = self.post_json('/api/clientes/', {
            'tipo': 'PF', 'nome': 'Maria Silva',
            'cpf': '529.982.247-25', 'data_nascimento': '1995-05-10',
            'renda_mensal': '1000.00',
        })
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()['cpf'], '52998224725')
        lista = self.client.get('/api/clientes/')
        self.assertEqual(len(lista.json()), 1)

    def test_cpf_invalido_retorna_400_com_codigo(self):
        resposta = self.post_json('/api/clientes/', {
            'tipo': 'PF', 'nome': 'Teste', 'cpf': '123',
            'data_nascimento': '2000-01-01',
        })
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.json()['erro']['codigo'], 'RN-01')

    def test_abrir_conta_gera_numero_e_saldo_zero(self):
        pf = services.criar_cliente_pf(
            'Maria Silva', '529.982.247-25', '1995-05-10', renda_mensal=1000,
        )
        resposta = self.post_json('/api/contas/', {
            'cliente_id': pf.id, 'agencia_id': self.agencia.id,
            'tipo': 'CORRENTE', 'numero': '99999', 'saldo': '5000',
        })
        self.assertEqual(resposta.status_code, 201)
        dados = resposta.json()
        self.assertEqual(dados['numero'], '00001')
        self.assertEqual(dados['saldo'], '0.00')
        self.assertEqual(dados['status'], 'ATIVA')

    def test_tipo_invalido_retorna_400(self):
        pf = services.criar_cliente_pf(
            'Maria Silva', '529.982.247-25', '1995-05-10',
        )
        resposta = self.post_json('/api/contas/', {
            'cliente_id': pf.id, 'agencia_id': self.agencia.id, 'tipo': 'XYZ',
        })
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.json()['erro']['codigo'], 'RN-08')

    def test_cliente_inexistente_retorna_404(self):
        resposta = self.client.get('/api/clientes/9999/')
        self.assertEqual(resposta.status_code, 404)