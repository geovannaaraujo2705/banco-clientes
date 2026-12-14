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
pip install django
python manage.py migrate
python manage.py runserver