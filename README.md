# 🏦 Banco de Clientes - API com Django

API backend para gerenciar clientes PF e PJ, agencias e contas de um banco, com deposito, saque, transferencia via Pix e extrato.

## 🚀 Tecnologias
- Python
- Django
- SQLite

## Por que Django

Escolhi o Django porque ele ja traz o ORM para modelar o banco,
as migrations para versionar as mudancas nas tabelas, o admin
pronto para conferir os dados e um framework de testes embutido.
Assim consegui focar nas regras de negocio do banco, que ficam
na camada de services, em vez de montar essa estrutura do zero.

## Modelagem PF/PJ

O cliente e dividido em tres tabelas. A tabela Cliente guarda o
que e comum aos dois: tipo (PF ou PJ), email, telefone, cidade,
endereco e se esta ativo. PessoaFisica guarda so o que e de
pessoa fisica, CPF, data de nascimento e renda, e
PessoaJuridica guarda CNPJ, razao social, nome fantasia e data
de abertura. Cada uma se liga ao Cliente com OneToOne.

Fiz assim para nao deixar campo vazio na tabela: um cliente PJ
nao tem CPF nem nascimento, e um PF nao tem CNPJ. A conta
aponta para o Cliente, entao funciona igual para PF e PJ, e as
regras de cada tipo ficam na camada de services. 

## ✨ Funcionalidades
- Cadastrar cliente PF ou PJ, com validacao de CPF/CNPJ
- Listar clientes e buscar um cliente pelo id
- Atualizar dados do cliente e desativar cliente
- Criar, listar e buscar agencias
- Criar e listar contas, ligadas a um cliente e uma agencia
- Depositar, sacar e transferir via Pix entre contas
- Consultar o extrato de uma conta
- Encerrar conta e tratar erros com resposta em JSON

## ▶️ Como rodar
```bash
python -m venv venv
venv\Scripts\activate
# Linux/Mac: troque a linha de cima por: source venv/bin/activate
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