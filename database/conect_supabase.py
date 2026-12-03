import base64
import json
import os

from dotenv import load_dotenv
from supabase import create_client, Client

TABELAS = ["perfis", "etapas", "atividades_tcc"]


def _chave_e_secreta(chave: str) -> bool:
    """Detecta chaves de poder total (secret / service_role), que nunca devem ser usadas aqui."""
    if chave.startswith("sb_secret_"):
        return True
    partes = chave.split(".")
    if len(partes) == 3:  # formato antigo (JWT): o papel fica no meio da chave
        try:
            corpo = partes[1] + "=" * (-len(partes[1]) % 4)
            dados = json.loads(base64.urlsafe_b64decode(corpo))
            return dados.get("role") == "service_role"
        except Exception:
            return False
    return False


def connect_supabase() -> Client:
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key or "seu-projeto" in url or "sua-chave" in key:
        raise ValueError(
            "Configuração do Supabase ausente ou inválida. "
            "Preencha SUPABASE_URL e SUPABASE_KEY (arquivo .env ou variáveis de ambiente da hospedagem)."
        )

    url = url.strip()
    for sufixo in ("/rest/v1/", "/rest/v1"):
        if url.endswith(sufixo):
            url = url[: -len(sufixo)]
    url = url.rstrip("/")

    key = key.strip()
    if _chave_e_secreta(key):
        raise ValueError(
            "A chave configurada é secreta (service_role/secret). "
            "Use apenas a chave pública (Publishable key / anon)."
        )

    return create_client(url, key)


def verificar_tabelas(cliente: Client) -> bool:
    """Teste de fumaça: confere se o schema.sql foi executado.

    Antes do login, o RLS bloqueia a leitura (isso é o esperado e NÃO é erro).
    Só falha se a tabela não existir, se a chave for recusada ou se não houver conexão.
    """
    for tabela in TABELAS:
        try:
            cliente.table(tabela).select("id").limit(1).execute()
        except Exception as erro:
            texto = str(erro)
            baixo = texto.lower()
            print(f"[verificar_tabelas] {tabela}: {texto}")
            if "PGRST205" in texto or "does not exist" in baixo or "could not find the table" in baixo:
                raise RuntimeError(
                    f"A tabela '{tabela}' não foi encontrada. "
                    "Execute o script database/schema.sql no SQL Editor do Supabase."
                )
            if "invalid api key" in baixo or "apikey" in baixo or "jwt" in baixo:
                raise RuntimeError(
                    "A chave do Supabase (SUPABASE_KEY) foi recusada. Copie novamente a Publishable key do painel."
                )
            if any(t in baixo for t in ("getaddrinfo", "connecterror", "timed out", "connection", "name or service", "nodename")):
                raise RuntimeError(
                    "Não foi possível alcançar o Supabase. Verifique a internet e o SUPABASE_URL."
                )
            # Qualquer outro erro (ex.: RLS/permissão sem login) é esperado antes do login: segue em frente.
            continue
    return True
