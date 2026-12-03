
from supabase import Client


class SQL_Auth:
    """Fala com o Supabase Auth (cadastro, login, logout).
    Nenhuma senha é guardada por nós.
    """

    def __init__(self, cliente_supabase: Client):
        self.cliente = cliente_supabase

    def cadastrar(self, email: str, senha: str, nome: str):
        """
        Cria a conta. Devolve a resposta completa (user + session).

        Se o Supabase exigir confirmação de e-mail,
        'session' vem vazia (None).

        O nome vai nos metadados: o gatilho do banco
        usa isso para criar o perfil.
        """

        try:
            return self.cliente.auth.sign_up(
                {
                    "email": email,
                    "password": senha,
                    "options": {
                        "data": {
                            "nome": nome
                        }
                    }
                }
            )

        except Exception as erro:
            print("Erro ao cadastrar usuário:", erro)
            raise erro

    def entrar(self, email: str, senha: str):
        try:
            resposta = self.cliente.auth.sign_in_with_password(
                {
                    "email": email,
                    "password": senha
                }
            )

            return resposta.user

        except Exception as erro:
            print("Erro ao entrar:", erro)
            raise erro

    def sair(self):
        try:
            self.cliente.auth.sign_out()

        except Exception as erro:
            print("Erro ao sair:", erro)
            raise erro

    def sessao_ativa(self) -> bool:
        """True somente se ainda existe uma sessão autenticada válida."""

        try:
            return self.cliente.auth.get_session() is not None

        except Exception as erro:
            print("Erro ao verificar sessão:", erro)
            return False
