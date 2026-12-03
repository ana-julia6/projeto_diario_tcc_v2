
import re

import flet as ft

from models.sql_auth import SQL_Auth
from models.sql_perfil import SQL_Perfil
from models.model_perfil import Perfil


PADRAO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ControleAuth:
    def __init__(
        self,
        page: ft.Page,
        sql_auth: SQL_Auth,
        sql_perfil: SQL_Perfil,
        on_abrir_login
    ):
        self.page = page
        self.sql_auth = sql_auth
        self.sql_perfil = sql_perfil
        self.on_abrir_login = on_abrir_login
        self.usuario_atual = None

    # ------------------------------------------------------------
    # Sessão
    # ------------------------------------------------------------

    def sessao_valida(self) -> bool:
        """Há usuário na memória e uma sessão autenticada ainda válida no Supabase."""
        return (
            self.usuario_atual is not None
            and self.sql_auth.sessao_ativa()
        )

    def ir_para_login(self, mensagem: str = None):
        self.usuario_atual = None
        self.on_abrir_login()

        if mensagem:
            self.mostrar_erro(mensagem)

    # ------------------------------------------------------------
    # Login
    # ------------------------------------------------------------

    def fazer_login(self, email: str, senha: str) -> bool:
        email = (email or "").strip()
        senha = senha or ""

        if not email or not senha:
            self.mostrar_erro("Preencha o e-mail e a senha.")
            return False

        try:
            usuario = self.sql_auth.entrar(email, senha)

            if not usuario:
                self.mostrar_erro("E-mail ou senha inválidos.")
                return False

            self.usuario_atual = usuario
            self._garantir_perfil(usuario)

            return True

        except Exception:
            # Mensagem única e genérica exigida pelo Guia de Segurança
            self.usuario_atual = None
            self.mostrar_erro("E-mail ou senha inválidos.")
            return False

    # ------------------------------------------------------------
    # Cadastro
    # ------------------------------------------------------------

    def fazer_cadastro(self, nome: str, email: str, senha: str) -> str:
        """
        Devolve:
        'logado' (entrou direto),
        'confirmar' (falta confirmar o e-mail)
        ou 'erro'.
        """

        nome = (nome or "").strip()
        email = (email or "").strip()
        senha = senha or ""

        if len(nome) < 2 or len(nome) > 60:
            self.mostrar_erro(
                "Informe um nome entre 2 e 60 caracteres."
            )
            return "erro"

        if len(email) > 254 or not PADRAO_EMAIL.match(email):
            self.mostrar_erro("Informe um e-mail válido.")
            return "erro"

        if len(senha) < 6 or len(senha) > 72:
            self.mostrar_erro(
                "A senha deve ter entre 6 e 72 caracteres."
            )
            return "erro"

        try:
            resposta = self.sql_auth.cadastrar(email, senha, nome)

        except Exception as erro:
            texto = str(erro).lower()

            if (
                "rate limit" in texto
                or "too many" in texto
                or "429" in texto
            ):
                self.mostrar_erro(
                    "Muitas tentativas de cadastro. Aguarde alguns minutos e tente de novo."
                )

            elif (
                "password" in texto
                and (
                    "weak" in texto
                    or "least" in texto
                    or "short" in texto
                )
            ):
                self.mostrar_erro(
                    "Senha muito fraca. Use uma senha maior e mais difícil."
                )

            else:
                self.mostrar_erro(
                    "Não foi possível criar a conta. Verifique os dados e tente novamente."
                )

            return "erro"

        usuario = getattr(resposta, "user", None)
        sessao = getattr(resposta, "session", None)

        if not usuario:
            self.mostrar_erro(
                "Não foi possível criar a conta. Verifique os dados e tente novamente."
            )
            return "erro"

        if not sessao:
            # O Supabase está exigindo confirmação de e-mail.
            # A conta existe, mas ainda não há sessão.
            self.mostrar_sucesso(
                "Conta criada! Confirme o e-mail que enviamos e depois faça o login."
            )
            return "confirmar"

        self.usuario_atual = usuario
        self._garantir_perfil(usuario, nome)

        self.mostrar_sucesso("Conta criada com sucesso!")

        return "logado"

    def _garantir_perfil(self, usuario, nome_preferido: str = None):
        """
        Rede de segurança: se o gatilho do banco não criou o perfil,
        cria agora (já com sessão).
        """

        try:
            if self.sql_perfil.buscar_por_usuario(usuario.id):
                return

            nome = nome_preferido

            if not nome:
                metadados = getattr(usuario, "user_metadata", None) or {}
                nome = (metadados.get("nome") or "").strip()

            if len(nome or "") < 2:
                nome = "Aluno"

            self.sql_perfil.salvar_ou_atualizar(
                Perfil(
                    user_id=usuario.id,
                    nome=nome[:60],
                    titulo_projeto="Meu Projeto TCC"
                )
            )

        except Exception as erro:
            print("Aviso: não foi possível garantir o perfil:", erro)

    # ------------------------------------------------------------
    # Logout
    # ------------------------------------------------------------

    def fazer_logout(self):
        try:
            self.sql_auth.sair()

        except Exception:
            pass

        self.usuario_atual = None
        self.page.clean()
        self.on_abrir_login()

    # ------------------------------------------------------------
    # Mensagens
    # ------------------------------------------------------------

    def _limpar_snackbars(self):
        self.page.overlay[:] = [
            c for c in self.page.overlay
            if not isinstance(c, ft.SnackBar)
        ]

    def mostrar_erro(self, texto: str):
        self._limpar_snackbars()

        sb = ft.SnackBar(
            content=ft.Text(texto, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.RED_600
        )

        self.page.overlay.append(sb)
        sb.open = True
        self.page.update()

    def mostrar_sucesso(self, texto: str):
        self._limpar_snackbars()

        sb = ft.SnackBar(
            content=ft.Text(texto, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREEN_700
        )

        self.page.overlay.append(sb)
        sb.open = True
        self.page.update()
