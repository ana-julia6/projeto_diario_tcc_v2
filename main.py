import os
import flet as ft
from database.conect_supabase import connect_supabase, verificar_tabelas
from models.sql_auth import SQL_Auth
from models.sql_perfil import SQL_Perfil
from models.sql_etapa import SQL_Etapa
from models.sql_atividade import SQL_Atividade
from controllers.controle_auth import ControleAuth
from controllers.controle_tcc import ControleTCC
from views.ft_login import TelaLogin
from views.ft_dashboard import TelaDashboard

PORTA_LOCAL = 8550


def exibir_tela_erro_configuracao(page: ft.Page, mensagem_erro: str):
    page.clean()
    page.add(
        ft.Container(
            padding=30,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Icon(ft.Icons.CLOUD_OFF, size=64, color=ft.Colors.RED_500),
                    ft.Text(
                        "Sistema indisponível no momento",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.RED_700,
                    ),
                    ft.Text(mensagem_erro),
                    ft.Button(
                        content="Tentar Novamente",
                        icon=ft.Icons.REFRESH,
                        on_click=lambda e: main(page),
                    ),
                ],
            ),
        )
    )
    page.update()


def main(page: ft.Page):
    page.title = "Diário de Bordo - TCC (MVC + Supabase)"
    page.theme_mode = ft.ThemeMode.LIGHT

    try:
        cliente = connect_supabase()
        verificar_tabelas(cliente)
    except (ValueError, RuntimeError) as erro_conexao:
        print("Erro de configuração:", erro_conexao)
        exibir_tela_erro_configuracao(page, str(erro_conexao))
        return
    except Exception as erro_inesperado:
        print("Erro inesperado na inicialização:", erro_inesperado)
        exibir_tela_erro_configuracao(
            page, "Não foi possível iniciar o sistema. Tente novamente em instantes."
        )
        return

    # Instancia os Models SQL
    sql_auth = SQL_Auth(cliente)
    sql_perfil = SQL_Perfil(cliente)
    sql_etapa = SQL_Etapa(cliente)
    sql_atividade = SQL_Atividade(cliente)

    # Navegação entre Login e Dashboard
    def abrir_login():
        tela_login.construir()

    def abrir_dashboard():
        tela_dashboard.construir()

    # Instancia os Controllers
    controle_auth = ControleAuth(page, sql_auth, sql_perfil, on_abrir_login=abrir_login)
    controle_tcc = ControleTCC(page, controle_auth, sql_perfil, sql_etapa, sql_atividade)

    # Instancia as Views
    tela_login = TelaLogin(page, controle_auth, on_login_sucesso=abrir_dashboard)
    tela_dashboard = TelaDashboard(page, controle_auth, controle_tcc)

    # Inicia obrigatoriamente na tela de Login
    abrir_login()


if __name__ == "__main__":
    porta_nuvem = os.environ.get("PORT")
    if porta_nuvem:
        ft.run(main, view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=int(porta_nuvem))
    else:
        ft.run(main, view=ft.AppView.WEB_BROWSER, host="127.0.0.1", port=PORTA_LOCAL)