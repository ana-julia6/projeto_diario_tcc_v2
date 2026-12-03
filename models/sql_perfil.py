from supabase import Client
from models.model_perfil import Perfil


class SQL_Perfil:
    def __init__(self, cliente_supabase: Client):
        self.cliente = cliente_supabase
        self.tabela = "perfis"

    def buscar_por_usuario(self, user_id: str):
        try:
            resposta = self.cliente.table(self.tabela).select("*").eq("user_id", user_id).execute()
            if resposta.data and len(resposta.data) > 0:
                return Perfil.de_dicionario(resposta.data[0])
            return None
        except Exception as erro:
            print("Erro ao buscar perfil:", erro)
            raise erro

    def salvar_ou_atualizar(self, perfil: Perfil):
        try:
            existente = self.buscar_por_usuario(perfil.user_id)
            if existente:
                resposta = (
                    self.cliente.table(self.tabela)
                    .update({"nome": perfil.nome, "titulo_projeto": perfil.titulo_projeto})
                    .eq("user_id", perfil.user_id)
                    .execute()
                )
            else:
                resposta = self.cliente.table(self.tabela).insert(perfil.para_dicionario()).execute()

            if resposta.data and len(resposta.data) > 0:
                return Perfil.de_dicionario(resposta.data[0])
            return perfil
        except Exception as erro:
            print("Erro ao salvar perfil:", erro)
            raise erro
