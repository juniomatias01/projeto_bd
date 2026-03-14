from decimal import Decimal
from datetime import datetime

from sqlalchemy import desc, func, select
from sqlalchemy.orm import joinedload

from db import SessionLocal
from models import Quiz, Tentativa, Usuario


def obter_ou_criar_professor(session) -> Usuario:
    professor = session.scalar(
        select(Usuario).where(Usuario.email == "prof.orm@escola.com")
    )
    if professor:
        return professor

    professor = Usuario(
        nome="Prof. ORM",
        email="prof.orm@escola.com",
        senha="senhaorm",
        tipo_usuario="Professor",
    )
    session.add(professor)
    session.flush()
    return professor


def obter_ou_criar_aluno(session) -> Usuario:
    aluno = session.scalar(
        select(Usuario).where(Usuario.email == "aluno.orm@aluno.com")
    )
    if aluno:
        return aluno

    aluno = Usuario(
        nome="Aluno ORM",
        email="aluno.orm@aluno.com",
        senha="senhaaluno",
        tipo_usuario="Aluno",
    )
    session.add(aluno)
    session.flush()
    return aluno


def create_inserir_3_quizzes(session, professor: Usuario) -> list[Quiz]:
    print("\n[CREATE] Inserindo 3 quizzes com ORM")
    sufixo = datetime.now().strftime("%Y%m%d%H%M%S")
    novos = [
        Quiz(
            titulo=f"ORM - Python Básico ({sufixo})",
            descricao="Quiz introdutório de Python via ORM",
            criador=professor,
        ),
        Quiz(
            titulo=f"ORM - Banco de Dados ({sufixo})",
            descricao="Conceitos de banco com SQLAlchemy",
            criador=professor,
        ),
        Quiz(
            titulo=f"ORM - Revisão Final ({sufixo})",
            descricao="Revisão para entrega da etapa 7",
            criador=professor,
        ),
    ]
    session.add_all(novos)
    session.flush()

    for quiz in novos:
        print(f"- Criado quiz id={quiz.id_quiz}, titulo='{quiz.titulo}'")

    return novos


def read_listar_ordenado_paginado(session, limite: int = 5, offset: int = 0) -> None:
    print("\n[READ] Listagem com ordenação e paginação simples")
    stmt = (
        select(Quiz)
        .options(joinedload(Quiz.criador))
        .order_by(desc(Quiz.data_criacao), Quiz.titulo.asc())
        .offset(offset)
        .limit(limite)
    )
    quizzes = session.scalars(stmt).all()

    for quiz in quizzes:
        nome_criador = quiz.criador.nome if quiz.criador else "(sem criador)"
        print(f"- id={quiz.id_quiz} | titulo='{quiz.titulo}' | criador='{nome_criador}'")


def update_alterar_descricao(session, quiz: Quiz) -> None:
    print("\n[UPDATE] Atualizando 1 registro")
    quiz.descricao = "Descrição atualizada via SQLAlchemy ORM"
    session.flush()
    print(f"- Quiz id={quiz.id_quiz} atualizado com nova descricao")


def delete_remover_1_quiz(session, quiz: Quiz) -> None:
    print("\n[DELETE] Removendo 1 registro")
    session.delete(quiz)
    session.flush()
    print(f"- Quiz id={quiz.id_quiz} removido")


def consulta_1_relacionamento_quiz_criador(session) -> None:
    print("\n[CONSULTA 1 - JOIN ORM] Quiz com nome do criador")
    stmt = (
        select(Quiz.titulo, Usuario.nome)
        .join(Quiz.criador)
        .order_by(Quiz.titulo.asc())
        .limit(10)
    )

    for titulo, nome_criador in session.execute(stmt):
        print(f"- Quiz='{titulo}' | Criador='{nome_criador}'")


def consulta_2_relacionamento_tentativa(session, aluno: Usuario) -> None:
    print("\n[CONSULTA 2 - JOIN ORM] Tentativas do aluno e seus quizzes")

    tentativa_existente = session.scalar(
        select(Tentativa).where(
            Tentativa.id_usuario_aluno == aluno.id_usuario
        )
    )

    if tentativa_existente is None:
        quiz_qualquer = session.scalar(select(Quiz).order_by(Quiz.id_quiz.asc()))
        if quiz_qualquer is not None:
            session.add(
                Tentativa(
                    aluno=aluno,
                    quiz=quiz_qualquer,
                    nota_final=Decimal("8.50"),
                )
            )
            session.flush()

    stmt = (
        select(Usuario.nome, Quiz.titulo, Tentativa.nota_final)
        .join(Tentativa.aluno)
        .join(Tentativa.quiz)
        .where(Usuario.id_usuario == aluno.id_usuario)
        .order_by(Tentativa.nota_final.desc())
    )

    for nome_aluno, titulo_quiz, nota in session.execute(stmt):
        print(f"- Aluno='{nome_aluno}' | Quiz='{titulo_quiz}' | Nota={nota}")


def consulta_3_agregacao_por_relacionamento(session) -> None:
    print("\n[CONSULTA 3 - AGREGAÇÃO] Top 20 quizzes por quantidade de tentativas")
    stmt = (
        select(Quiz.titulo, func.count(Tentativa.id_tentativa).label("qtd_tentativas"))
        .outerjoin(Quiz.tentativas)
        .group_by(Quiz.id_quiz, Quiz.titulo)
        .order_by(desc("qtd_tentativas"), Quiz.titulo.asc())
        .limit(20)
    )

    for titulo, qtd in session.execute(stmt):
        print(f"- Quiz='{titulo}' | Tentativas={qtd}")


def consulta_4_filtro_ordenacao(session) -> None:
    print("\n[CONSULTA 4 - FILTRO + ORDENAÇÃO] Top 10 tentativas com nota >= 7")
    stmt = (
        select(Tentativa.id_tentativa, Tentativa.nota_final, Tentativa.data_realizacao)
        .where(Tentativa.nota_final >= Decimal("7.00"))
        .order_by(Tentativa.nota_final.desc(), Tentativa.data_realizacao.desc())
        .limit(10)
    )

    for id_tentativa, nota, data_realizacao in session.execute(stmt):
        print(f"- Tentativa={id_tentativa} | Nota={nota} | Data={data_realizacao}")


def main() -> None:
    with SessionLocal() as session:
        professor = obter_ou_criar_professor(session)
        aluno = obter_ou_criar_aluno(session)

        quizzes_novos = create_inserir_3_quizzes(session, professor)
        read_listar_ordenado_paginado(session, limite=10, offset=0)
        update_alterar_descricao(session, quizzes_novos[0])
        delete_remover_1_quiz(session, quizzes_novos[-1])

        consulta_1_relacionamento_quiz_criador(session)
        consulta_2_relacionamento_tentativa(session, aluno)
        consulta_3_agregacao_por_relacionamento(session)
        consulta_4_filtro_ordenacao(session)

        session.commit()


if __name__ == "__main__":
    main()
