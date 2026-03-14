from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import CheckConstraint, Date, ForeignKey, Numeric, String, UniqueConstraint, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuario"

    id_usuario: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    senha: Mapped[str] = mapped_column(String(50), nullable=False)
    tipo_usuario: Mapped[str] = mapped_column(String(20), nullable=False)

    quizzes_criados: Mapped[List[Quiz]] = relationship(
        back_populates="criador",
        cascade="all, delete-orphan",
        foreign_keys="Quiz.id_usuario_criador",
    )
    tentativas: Mapped[List[Tentativa]] = relationship(
        back_populates="aluno",
        foreign_keys="Tentativa.id_usuario_aluno",
    )

    quizzes_realizados: Mapped[List[Quiz]] = relationship(
        secondary="tentativa",
        primaryjoin="Usuario.id_usuario == Tentativa.id_usuario_aluno",
        secondaryjoin="Quiz.id_quiz == Tentativa.id_quiz",
        viewonly=True,
        back_populates="alunos_participantes",
    )

    __table_args__ = (
        CheckConstraint("tipo_usuario IN ('Professor', 'Aluno')", name="ck_usuario_tipo"),
    )


class Quiz(Base):
    __tablename__ = "quiz"

    id_quiz: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(100), nullable=False)
    descricao: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    data_criacao: Mapped[date] = mapped_column(Date, server_default=text("CURRENT_DATE"), nullable=False)
    id_usuario_criador: Mapped[int] = mapped_column(
        ForeignKey("usuario.id_usuario", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )

    criador: Mapped[Usuario] = relationship(back_populates="quizzes_criados", foreign_keys=[id_usuario_criador])
    questoes: Mapped[List[Questao]] = relationship(back_populates="quiz", cascade="all, delete-orphan")
    tentativas: Mapped[List[Tentativa]] = relationship(back_populates="quiz", cascade="all, delete-orphan")

    alunos_participantes: Mapped[List[Usuario]] = relationship(
        secondary="tentativa",
        primaryjoin="Quiz.id_quiz == Tentativa.id_quiz",
        secondaryjoin="Usuario.id_usuario == Tentativa.id_usuario_aluno",
        viewonly=True,
        back_populates="quizzes_realizados",
    )

    __table_args__ = (
        UniqueConstraint("titulo", "id_usuario_criador", name="uq_quiz_titulo_por_criador"),
    )


class Questao(Base):
    __tablename__ = "questao"

    id_questao: Mapped[int] = mapped_column(primary_key=True)
    enunciado: Mapped[str] = mapped_column(String(500), nullable=False)
    pontos: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("1.00"))
    id_quiz: Mapped[int] = mapped_column(
        ForeignKey("quiz.id_quiz", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )

    quiz: Mapped[Quiz] = relationship(back_populates="questoes")
    alternativas: Mapped[List[Alternativa]] = relationship(back_populates="questao", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("pontos >= 0 AND pontos <= 10", name="ck_questao_pontos_range"),
    )


class Alternativa(Base):
    __tablename__ = "alternativa"

    id_alternativa: Mapped[int] = mapped_column(primary_key=True)
    texto: Mapped[str] = mapped_column(String(255), nullable=False)
    eh_correta: Mapped[str] = mapped_column(String(1), nullable=False)
    id_questao: Mapped[int] = mapped_column(
        ForeignKey("questao.id_questao", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )

    questao: Mapped[Questao] = relationship(back_populates="alternativas")

    __table_args__ = (
        CheckConstraint("eh_correta IN ('S', 'N')", name="ck_alternativa_correta"),
    )


class Tentativa(Base):
    __tablename__ = "tentativa"

    id_tentativa: Mapped[int] = mapped_column(primary_key=True)
    data_realizacao: Mapped[date] = mapped_column(Date, server_default=text("CURRENT_DATE"), nullable=False)
    nota_final: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("0.00"))
    id_usuario_aluno: Mapped[int] = mapped_column(
        ForeignKey("usuario.id_usuario", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    id_quiz: Mapped[int] = mapped_column(
        ForeignKey("quiz.id_quiz", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )

    aluno: Mapped[Usuario] = relationship(back_populates="tentativas", foreign_keys=[id_usuario_aluno])
    quiz: Mapped[Quiz] = relationship(back_populates="tentativas")

    __table_args__ = (
        CheckConstraint("nota_final >= 0 AND nota_final <= 10", name="ck_tentativa_nota_range"),
    )
