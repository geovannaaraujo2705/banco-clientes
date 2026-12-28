# 🏦 Banco de Clientes - API com Django

API backend para gerenciar clientes, faturas, contas e agências de um banco.

## 🚀 Tecnologias
- Python
- Django
- SQLite

## ✨ Funcionalidades
- Criar e listar clientes
- Buscar cliente por CPF
- Criar e listar faturas de um cliente
- Marcar fatura como paga
- Relatório de faturas atrasadas
- Criar e listar agências
- Desativar agência
- Criar e listar contas

## ▶️ Como rodar
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

```

## Testes

Para rodar os testes automatizados:

    python manage.py test clientes -v 2

    ## Endpoints principais

- /api/clientes/ - lista e cria clientes
- /api/clientes/<id>/ - detalha, atualiza e remove um cliente
- /api/agencias/ - lista e cria agencias
- /api/agencias/<id>/ - detalha, atualiza e remove uma agencia
- /api/contas/ - lista e cria contas
- /api/contas/<id>/ - detalha, atualiza e remove uma conta