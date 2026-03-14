# Projeto Final 7 — ORM com PostgreSQL (Sistema Quiz Educacional)

Este projeto implementa a **Etapa 7** usando **Python + SQLAlchemy ORM**, acessando o mesmo banco PostgreSQL construído nas etapas anteriores.

## 1) Pré-requisitos

- Python 3.10+
- PostgreSQL em execução
- Banco já criado e populado com seus scripts anteriores

Scripts já existentes no workspace:

- `PROJETO FINAL_TAPA 2 _SCRIPT SQL (DDL).sql`
- `PROJETO FINAL _ ETAPA 3 _ Carga de Dados e Consultas Iniciais.sql`
- `ProjetoFinal_Etapa4_Constraints_SistemaQuizEducacional.sql`

## 2) Estrutura da solução ORM

- `models.py` → mapeamento ORM das tabelas (`usuario`, `quiz`, `questao`, `alternativa`, `tentativa`)
- `db.py` → conexão com PostgreSQL via variáveis `DB_*` (ou `DATABASE_URL` opcional)
- `main.py` → execução de CRUD + consultas ORM obrigatórias
- `.env.example` → exemplo de configuração
- `requirements.txt` → dependências

## 3) Configuração do banco

1. Entre na pasta do projeto:

2. Crie o arquivo `.env` com base no `.env.example`:

```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_NAME=sistema_quiz
```

Exemplo local:

```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=123456
DB_NAME=postgres
```

Opcional (alternativa em variável única):

```env
DATABASE_URL=postgresql+psycopg://USUARIO:SENHA@HOST:5432/NOME_DO_BANCO
```

## 4) Instalação e execução

```bash
pip install -r requirements.txt
python main.py
```

## 5) O que foi implementado

### Parte 1 — Conexão com PostgreSQL

- Conexão configurada via `.env` com `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`
- Uso de ORM: SQLAlchemy (declarative mapping)

### Parte 2 — Mapeamento ORM

Entidades mapeadas:

- `Usuario`
- `Quiz`
- `Questao`
- `Alternativa`
- `Tentativa`

Relacionamentos mapeados:

- 1:N `Usuario -> Quiz` (professor cria quizzes)
- 1:N `Quiz -> Questao`
- 1:N `Questao -> Alternativa`
- 1:N `Usuario -> Tentativa` (aluno realiza tentativas)
- 1:N `Quiz -> Tentativa`
- N:N `Usuario <-> Quiz` via tabela associativa `Tentativa` (relacionamento derivado)

### Parte 3 — CRUD via ORM

Em `main.py`:

- **CREATE**: insere pelo menos 3 registros de `Quiz`
- **READ**: lista quizzes com ordenação e paginação simples (`limit`/`offset`)
- **UPDATE**: atualiza a descrição de 1 quiz
- **DELETE**: remove 1 quiz

### Parte 4 — Consultas ORM

Implementadas em `main.py`:

1. **Consulta com relacionamento (JOIN ORM)**
   - Lista quiz com nome do criador (`Quiz` + `Usuario`)
2. **Consulta com relacionamento (JOIN ORM + filtro)**
   - Lista tentativas de um aluno e o quiz associado (`Tentativa` + `Usuario` + `Quiz`)
3. **Consulta com agregação por relacionamento**
   - Conta tentativas por quiz (`COUNT` + `GROUP BY`)
4. **Consulta com filtro + ordenação**
   - Top 10 tentativas com nota >= 7 ordenadas por nota/data

## 6) Evidência de funcionamento

Ao executar `python main.py`, o terminal imprime:

- operações CREATE/READ/UPDATE/DELETE
- resultados das consultas com relacionamento e agregação

O arquivo `evidencia_terminal.txt` com retorno do resultado obtido no terminal.

### Prints da execução

**Print 1 — CRUD via ORM (CREATE, READ, UPDATE, DELETE)**

![Evidência CRUD via ORM](img/image1.png)

**Print 2 — Consultas ORM (JOIN, agregação e filtro + ordenação)**

![Evidência Consultas ORM](img/image2.png)
