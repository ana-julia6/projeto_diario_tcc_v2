from dataclasses import dataclass
from typing import Optional


@dataclass
class AtividadeTCC:
    user_id: str
    etapa_id: int
    descricao: str
    horas_gastas: float
    status: str = "Pendente"
    id: Optional[int] = None
    titulo_etapa: Optional[str] = None

    @classmethod
    def de_dicionario(cls, dados: dict) -> "AtividadeTCC":
        etapa_info = dados.get("etapas")
        titulo_etapa = etapa_info.get("titulo") if isinstance(etapa_info, dict) else dados.get("titulo_etapa")

        return cls(
            id=dados.get("id"),
            user_id=dados.get("user_id", ""),
            etapa_id=dados.get("etapa_id", 0),
            descricao=dados.get("descricao", ""),
            horas_gastas=float(dados.get("horas_gastas") or 0.0),
            status=dados.get("status", "Pendente"),
            titulo_etapa=titulo_etapa,
        )

    def para_dicionario(self) -> dict:
        dados = {
            "user_id": self.user_id,
            "etapa_id": self.etapa_id,
            "descricao": self.descricao,
            "horas_gastas": self.horas_gastas,
            "status": self.status,
        }
        if self.id is not None:
            dados["id"] = self.id
        return dados