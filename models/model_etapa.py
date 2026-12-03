class Etapa:
    def __init__(self, user_id: str, titulo: str, peso_nota: int = 0, id_etapa: int = None):
        self.id = id_etapa
        self.user_id = user_id
        self.titulo = titulo
        self.peso_nota = peso_nota

    def para_dicionario(self) -> dict:
        dados = {
            "user_id": self.user_id,
            "titulo": self.titulo,
            "peso_nota": self.peso_nota,
        }
        if self.id is not None:
            dados["id"] = self.id
        return dados

    @staticmethod
    def de_dicionario(dados: dict):
        return Etapa(
            id_etapa=dados.get("id"),
            user_id=dados.get("user_id", ""),
            titulo=dados.get("titulo", ""),
            peso_nota=dados.get("peso_nota", 0),
        )
