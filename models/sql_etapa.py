from supabase import Client
from models.model_etapa import Etapa


class SQL_Etapa:
    def __init__(self, cliente_supabase: Client):
        self.cliente = cliente_supabase
        self.tabela = "etapas"

    def listar_todas(self) -> list[Etapa]:
        try:
            resposta = self.cliente.table(self.tabela).select("*").order("id").execute()
            return [Etapa.de_dicionario(item) for item in (resposta.data or [])]
        except Exception as erro:
            print("Erro ao listar etapas:", erro)
            raise erro

    def inserir(self, etapa: Etapa) -> Etapa:
        try:
            resposta = self.cliente.table(self.tabela).insert(etapa.para_dicionario()).execute()
            if resposta.data and len(resposta.data) > 0:
                etapa.id = resposta.data[0].get("id")
            return etapa
        except Exception as erro:
            print("Erro ao inserir etapa:", erro)
            raise erro

    def excluir(self, id_etapa: int):
        try:
            self.cliente.table(self.tabela).delete().eq("id", id_etapa).execute()
        except Exception as erro:
            print(f"Erro ao excluir etapa id {id_etapa}:", erro)
            raise erro
