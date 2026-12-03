from typing import Optional
from postgrest.exceptions import APIError
from models.model_atividade import AtividadeTCC


class SQL_Atividade:
    def __init__(self, client):
        self.client = client
        self.tabela = "atividades_tcc"

    def listar_todas(self) -> list[AtividadeTCC]:
        try:
            resposta = (
                self.client.table(self.tabela)
                .select("*, etapas(titulo)")
                .order("id", desc=True)
                .execute()
            )
            dados = resposta.data or []
            return [AtividadeTCC.de_dicionario(item) for item in dados]
        except APIError as e:
            print(f"Erro ao listar atividades no Supabase: {e.message}")
            return []

    def inserir(self, atividade: AtividadeTCC) -> Optional[AtividadeTCC]:
        try:
            dados_para_inserir = atividade.para_dicionario()
            dados_para_inserir.pop("id", None)
            dados_para_inserir.pop("etapas", None)
            dados_para_inserir.pop("titulo_etapa", None)

            resposta = (
                self.client.table(self.tabela)
                .insert(dados_para_inserir)
                .execute()
            )
            if resposta.data:
                return AtividadeTCC.de_dicionario(resposta.data[0])
            return None
        except APIError as e:
            print(f"Erro ao inserir atividade: {e.message}")
            raise

    def atualizar_status(self, id_atividade: int, novo_status: str) -> bool:
        try:
            resposta = (
                self.client.table(self.tabela)
                .update({"status": novo_status})
                .eq("id", id_atividade)
                .execute()
            )
            return bool(resposta.data)
        except APIError as e:
            print(f"Erro ao atualizar status da atividade {id_atividade}: {e.message}")
            return False

    def excluir(self, id_atividade: int) -> bool:
        try:
            resposta = (
                self.client.table(self.tabela)
                .delete()
                .eq("id", id_atividade)
                .execute()
            )
            return bool(resposta.data)
        except APIError as e:
            print(f"Erro ao excluir atividade {id_atividade}: {e.message}")
            return False