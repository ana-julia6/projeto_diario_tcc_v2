import flet as ft
from models.model_perfil import Perfil
from models.model_etapa import Etapa
from models.model_atividade import AtividadeTCC
from views.ft_atividade import criar_card_atividade


class ControleTCC:
    def __init__(self, page: ft.Page, controle_auth, sql_perfil, sql_etapa, sql_atividade):
        self.page = page
        self.auth = controle_auth
        self.sql_perfil = sql_perfil
        self.sql_etapa = sql_etapa
        self.sql_atividade = sql_atividade
        self.controles = {}

    def vincular_controles(self, **kwargs):
        self.controles = kwargs

    def _verificar_sessao(self) -> bool:
        """Bloqueio de segurança: nenhuma ação roda sem sessão autenticada válida."""
        if not self.auth.sessao_valida():
            self.auth.ir_para_login("Sua sessão expirou. Entre novamente.")
            return False
        return True

    def carregar_tudo(self):
        if not self._verificar_sessao():
            return
        try:
            uid = self.auth.usuario_atual.id

            # 1. Carregar Perfil
            perfil = self.sql_perfil.buscar_por_usuario(uid)
            if perfil:
                self.controles["input_nome_aluno"].value = perfil.nome
                self.controles["input_titulo_tcc"].value = perfil.titulo_projeto or ""

            # 2. Carregar Etapas
            etapas = self.sql_etapa.listar_todas()
            row_etapas = self.controles["lista_etapas_row"]
            dd_etapa = self.controles["dropdown_etapa"]
            row_etapas.controls.clear()
            dd_etapa.options.clear()
            selecionada = dd_etapa.value

            for etapa in etapas:
                dd_etapa.options.append(ft.DropdownOption(key=str(etapa.id), text=f"{etapa.titulo} ({etapa.peso_nota}%)"))
                row_etapas.controls.append(
                    ft.Chip(
                        label=ft.Text(f"{etapa.titulo} ({etapa.peso_nota}%)"),
                        on_delete=lambda e, et=etapa: self.confirmar_exclusao_etapa(et),
                    )
                )

            if selecionada not in [str(e.id) for e in etapas]:
                dd_etapa.value = None

            # 3. Carregar Atividades
            atividades = self.sql_atividade.listar_todas()
            col_ativ = self.controles["coluna_atividades"]
            col_ativ.controls.clear()
            total_horas = 0.0

            for ativ in atividades:
                total_horas += ativ.horas_gastas
                card = criar_card_atividade(
                    atividade=ativ,
                    on_mudar_status=self.alterar_status_atividade,
                    on_remover=self.confirmar_exclusao_atividade,
                )
                col_ativ.controls.append(card)

            self.controles["texto_total_horas"].value = f"Total Dedicado: {total_horas:.1f}h"
            self.page.update()
        except Exception as erro:
            print("Erro ao carregar dados:", erro)
            self.auth.mostrar_erro("Não foi possível carregar os dados no momento.")

    def salvar_perfil(self, nome: str, titulo_projeto: str):
        if not self._verificar_sessao():
            return
        nome = (nome or "").strip()
        titulo_projeto = (titulo_projeto or "").strip()

        if len(nome) < 2 or len(nome) > 60:
            self.auth.mostrar_erro("O nome deve ter entre 2 e 60 caracteres.")
            return
        if len(titulo_projeto) > 120:
            self.auth.mostrar_erro("O título do projeto deve ter no máximo 120 caracteres.")
            return

        try:
            perfil = Perfil(user_id=self.auth.usuario_atual.id, nome=nome, titulo_projeto=titulo_projeto)
            self.sql_perfil.salvar_ou_atualizar(perfil)
            self.auth.mostrar_sucesso("Perfil atualizado com sucesso!")
        except Exception:
            self.auth.mostrar_erro("Não foi possível salvar o perfil.")

    def adicionar_etapa(self, titulo: str, peso_texto: str) -> bool:
        if not self._verificar_sessao():
            return False
        titulo = (titulo or "").strip()

        if len(titulo) < 3 or len(titulo) > 60:
            self.auth.mostrar_erro("O nome da etapa deve ter entre 3 e 60 caracteres.")
            return False
        try:
            peso = int(peso_texto)
        except (ValueError, TypeError):
            self.auth.mostrar_erro("O peso deve ser um número inteiro (ex: 25).")
            return False
        if peso < 0 or peso > 100:
            self.auth.mostrar_erro("O peso deve estar entre 0 e 100%.")
            return False

        try:
            nova = Etapa(user_id=self.auth.usuario_atual.id, titulo=titulo, peso_nota=peso)
            self.sql_etapa.inserir(nova)
            self.auth.mostrar_sucesso("Etapa adicionada!")
            self.carregar_tudo()
            return True
        except Exception:
            self.auth.mostrar_erro("Não foi possível adicionar a etapa.")
            return False

    def confirmar_exclusao_etapa(self, etapa: Etapa):
        if not self._verificar_sessao():
            return

        def executar(e):
            dialogo.open = False
            self.page.update()
            try:
                self.sql_etapa.excluir(etapa.id)
                self.auth.mostrar_sucesso("Etapa removida!")
                self.carregar_tudo()
            except Exception:
                self.auth.mostrar_erro("Não foi possível excluir a etapa.")

        def cancelar(e):
            dialogo.open = False
            self.page.update()

        dialogo = ft.AlertDialog(
            title=ft.Text("Confirmar exclusão"),
            content=ft.Text(f"Deseja excluir a etapa '{etapa.titulo}' e suas atividades vinculadas?"),
            actions=[
                ft.TextButton("Cancelar", on_click=cancelar),
                ft.Button(content="Excluir", on_click=executar),
            ],
        )
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()

    def adicionar_atividade(self, etapa_id_str: str, descricao: str, horas_texto: str) -> bool:
        if not self._verificar_sessao():
            return False
        if not etapa_id_str:
            self.auth.mostrar_erro("Selecione uma etapa antes de registrar.")
            return False

        descricao = (descricao or "").strip()
        if len(descricao) < 3 or len(descricao) > 150:
            self.auth.mostrar_erro("A descrição deve ter entre 3 e 150 caracteres.")
            return False

        try:
            horas = float((horas_texto or "").replace(",", "."))
        except ValueError:
            self.auth.mostrar_erro("Informe um número válido para as horas (ex: 1.5).")
            return False
        if horas <= 0 or horas > 500:
            self.auth.mostrar_erro("As horas devem estar entre 0.1 e 500.")
            return False

        try:
            nova = AtividadeTCC(
                user_id=self.auth.usuario_atual.id,
                etapa_id=int(etapa_id_str),
                descricao=descricao,
                horas_gastas=horas,
                status="Pendente",
            )
            self.sql_atividade.inserir(nova)
            self.auth.mostrar_sucesso("Atividade registrada!")
            self.carregar_tudo()
            return True
        except Exception:
            self.auth.mostrar_erro("Não foi possível salvar a atividade.")
            return False

    def alterar_status_atividade(self, atividade: AtividadeTCC, novo_status: str):
        if not self._verificar_sessao():
            return
        if novo_status not in ("Pendente", "Em andamento", "Concluído"):
            self.auth.mostrar_erro("Status inválido.")
            return
        try:
            self.sql_atividade.atualizar_status(atividade.id, novo_status)
            self.carregar_tudo()
        except Exception:
            self.auth.mostrar_erro("Não foi possível atualizar o status.")

    def confirmar_exclusao_atividade(self, atividade: AtividadeTCC):
        if not self._verificar_sessao():
            return

        def executar(e):
            dialogo.open = False
            self.page.update()
            try:
                self.sql_atividade.excluir(atividade.id)
                self.auth.mostrar_sucesso("Atividade excluída!")
                self.carregar_tudo()
            except Exception:
                self.auth.mostrar_erro("Não foi possível excluir a atividade.")

        def cancelar(e):
            dialogo.open = False
            self.page.update()

        dialogo = ft.AlertDialog(
            title=ft.Text("Confirmar exclusão"),
            content=ft.Text(f"Deseja excluir a atividade '{atividade.descricao}'?"),
            actions=[
                ft.TextButton("Cancelar", on_click=cancelar),
                ft.Button(content="Excluir", on_click=executar),
            ],
        )
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()
