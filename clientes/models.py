from django.db import models
class Agencia(models.Model):
    codigo = models.CharField(max_length=10, unique=True)
    nome = models.CharField(max_length=100)
    endereco = models.CharField(max_length=200)
    telefone = models.CharField(max_length=20, blank=True)
    ativa = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.codigo} - {self.nome}"

class Cliente(models.Model):
    TIPO_CHOICES = [
        ("PF", "Pessoa Fisica"),
        ("PJ", "Pessoa Juridica"),
    ]
    tipo = models.CharField(max_length=2, choices=TIPO_CHOICES, default="PF")
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=14, unique=True, blank=True, null=True)
    cnpj = models.CharField(max_length=18, unique=True, blank=True, null=True)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=15, blank=True, null=True)
    cidade = models.CharField(max_length=100, blank=True)
    nascimento = models.DateField(blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nome} ({self.tipo})"

    def __str__(self):
        return f"{self.nome} - {self.cpf}"

class Fatura(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('PAGA', 'Paga'),
        ('ATRASADA', 'Atrasada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='faturas')
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    vencimento = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDENTE')
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Fatura {self.id} - {self.cliente.nome} - R$ {self.valor}"

class Conta(models.Model):
    TIPO_CONTA_CHOICES = [
        ("CORRENTE", "Conta Corrente"),
        ("POUPANCA", "Conta Poupanca"),
    ]
    STATUS_CHOICES = [
        ("ATIVA", "Ativa"),
        ("ENCERRADA", "Encerrada"),
        ("BLOQUEADA", "Bloqueada"),
    ]
    numero = models.CharField(max_length=20, unique=True)
    agencia = models.ForeignKey(Agencia, on_delete=models.PROTECT, related_name="contas")
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name="contas")
    tipo = models.CharField(max_length=10, choices=TIPO_CONTA_CHOICES, default="CORRENTE")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="ATIVA")
    saldo = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    limite = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.numero} - {self.cliente.nome}"