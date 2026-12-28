from django.contrib import admin
from .models import Cliente, Fatura, Agencia, Conta

admin.site.register(Cliente)
admin.site.register(Fatura)
admin.site.register(Agencia)
admin.site.register(Conta)