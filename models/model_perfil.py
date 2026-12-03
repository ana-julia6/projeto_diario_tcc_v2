class Perfil:
    def __init__(self, user_id: str, nome: str, titulo_projeto: str = "", id_perfil: int = None):
        self.id = id_perfil
        self.user_id = user_id
        self.nome = nome
        self.titulo_projeto = titulo_projeto

    def para_dicionario(self) -> dict:
        dados = {
            "user_id": self.user_id,
            "nome": self.nome,
            "titulo_projeto": self.titulo_projeto,
        }
        if self.id is not None:
            dados["id"] = self.id
        return dados

    @staticmethod
    def de_dicionario(dados: dict):
        return Perfil(
            id_perfil=dados.get("id"),
            user_id=dados.get("user_id", ""),
            nome=dados.get("nome", ""),
            titulo_projeto=dados.get("titulo_projeto", ""),
        )
