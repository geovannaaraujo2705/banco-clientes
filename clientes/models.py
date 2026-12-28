from django.db import models

class Agencia(models.Model):
    codigo = models.CharField(max_length=4, unique=True)
    nome = models.CharField(max_length=255)
    endereco = models.CharField(max_length=255, blank=True, null=True)
    cidade = models.CharField(max_length=100, blank=True, null=True)
    uf = models.CharField(max_length=2, blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    ativa = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.codigo} - {self.nome}"

class Cliente(models.Model):
    TIPO_CHOICES = [
        ('PF', 'Pessoa Física'),
        ('PJ', 'Pessoa Jurídica'),
    ]

    tipo = models.CharField(max_length=2, choices=TIPO_CHOICES, default='PF')
    nome = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    endereco = models.CharField(max_length=255, blank=True, null=True)
    data_cadastro = models.DateTimeField(auto_now_add=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nome} ({self.tipo})"

class PessoaFisica(models.Model):
    cliente = models.OneToOneField(Cliente, on_delete=models.CASCADE, related_name='pessoa_fisica')
    cpf = models.CharField(max_length=14, unique=True)
    data_nascimento = models.DateField()
    renda_mensal = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.cliente.nome} - {self.cpf}"

class PessoaJuridica(models.Model):
    cliente = models.OneToOneField(Cliente, on_delete=models.CASCADE, related_name='pessoa_juridica')
    cnpj = models.CharField(max_length=18, unique=True)
    razao_social = models.CharField(max_length=255)
    nome_fantasia = models.CharField(max_length=255, blank=True, null=True)
    data_abertura = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.razao_social} - {self.cnpj}"

class Conta(models.Model):
    TIPO_CONTA = [
        ('CORRENTE', 'Conta Corrente'),
        ('POUPANCA', 'Poupança'),
    ]
    STATUS_CHOICES = [
        ('ATIVA', 'Ativa'),
        ('BLOQUEADA', 'Bloqueada'),
        ('ENCERRADA', 'Encerrada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='contas')
    agencia = models.ForeignKey(Agencia, on_delete=models.CASCADE, related_name='contas')
    numero = models.CharField(max_length=20)
    digito = models.CharField(max_length=2)
    tipo = models.CharField(max_length=10, choices=TIPO_CONTA, default='CORRENTE')
    saldo = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    limite_cheque_especial = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ATIVA')
    data_abertura = models.DateTimeField(auto_now_add=True)
    data_encerramento = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('agencia', 'numero', 'digito')

    def __str__(self):
        return f"{self.agencia.codigo} {self.numero}-{self.digito}"

class Fatura(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='faturas')
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    vencimento = models.DateField()
    paga = models.BooleanField(default=False)
    data_pagamento = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"Fatura {self.id} - {self.cliente.nome} - R$ {self.valor}"