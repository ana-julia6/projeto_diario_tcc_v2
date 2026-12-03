import flet as ft


ROXO = "#7654B8"
ROXO_ESCURO = "#35204F"
LAVANDA = "#F0EAF8"
FUNDO = "#F7F6FA"
TEXTO = "#292536"
CINZA = "#777383"
VERDE = "#4F927C"
AZUL = "#5B86B5"
BORDA = "#E9E5EF"


def titulo_secao(texto, detalhe):
    return ft.Column(
        spacing=3,
        controls=[
            ft.Text(texto, size=19, weight=ft.FontWeight.BOLD, color=TEXTO),
            ft.Text(detalhe, size=12, color=CINZA),
        ],
    )


def campo_estilizado(campo):
    campo.border_radius = 11
    campo.border_color = "#DCD6E7"
    campo.focused_border_color = ROXO
    campo.cursor_color = ROXO
    campo.label_style = ft.TextStyle(color=CINZA)
    campo.text_size = 14
    return campo


def botao_principal(texto, icone, acao, cor=ROXO):
    return ft.Button(
        texto,
        icon=icone,
        on_click=acao,
        style=ft.ButtonStyle(
            bgcolor=cor,
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=11),
            padding=ft.Padding.symmetric(horizontal=17, vertical=14),
        ),
    )


class TelaDashboard:
    def __init__(self, page: ft.Page, controle_auth, controle_tcc):
        self.page = page
        self.controle_auth = controle_auth
        self.controle_tcc = controle_tcc

    def construir(self):
        if not self.controle_auth.sessao_valida():
            self.controle_auth.ir_para_login()
            return

        self.page.clean()
        self.page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
        self.page.vertical_alignment = ft.MainAxisAlignment.START
        self.page.bgcolor = FUNDO
        self.page.padding = ft.Padding(left=28, top=22, right=28, bottom=18)

        input_nome_aluno = campo_estilizado(ft.TextField(label="Seu nome", width=250))
        input_titulo_tcc = campo_estilizado(
            ft.TextField(label="Título do TCC / Projeto Integrador", width=430)
        )
        input_titulo_etapa = campo_estilizado(
            ft.TextField(label="Nome da nova etapa", width=390)
        )
        input_peso_etapa = campo_estilizado(ft.TextField(label="Peso (%)", width=120))
        lista_etapas_row = ft.Row(wrap=True, spacing=9, run_spacing=9)

        dropdown_etapa = campo_estilizado(
            ft.Dropdown(label="Etapa do TCC", width=220, options=[])
        )
        input_desc_atividade = campo_estilizado(
            ft.TextField(label="O que você realizou?", width=410)
        )
        input_horas = campo_estilizado(ft.TextField(label="Horas", width=100))
        texto_total_horas = ft.Text(
            "Total dedicado: 0.0h",
            size=13,
            weight=ft.FontWeight.BOLD,
            color=ROXO_ESCURO,
        )
        coluna_atividades = ft.Column(spacing=10)

        self.controle_tcc.vincular_controles(
            input_nome_aluno=input_nome_aluno,
            input_titulo_tcc=input_titulo_tcc,
            lista_etapas_row=lista_etapas_row,
            dropdown_etapa=dropdown_etapa,
            coluna_atividades=coluna_atividades,
            texto_total_horas=texto_total_horas,
        )

        def ao_salvar_perfil(e):
            self.controle_tcc.salvar_perfil(input_nome_aluno.value, input_titulo_tcc.value)

        def ao_adicionar_etapa(e):
            if self.controle_tcc.adicionar_etapa(input_titulo_etapa.value, input_peso_etapa.value):
                input_titulo_etapa.value = ""
                input_peso_etapa.value = ""
                self.page.update()

        def ao_adicionar_atividade(e):
            if self.controle_tcc.adicionar_atividade(
                dropdown_etapa.value, input_desc_atividade.value, input_horas.value
            ):
                input_desc_atividade.value = ""
                input_horas.value = ""
                self.page.update()

        botao_sair = ft.OutlinedButton(
            "Sair",
            icon=ft.Icons.LOGOUT,
            on_click=lambda e: self.controle_auth.fazer_logout(),
            style=ft.ButtonStyle(
                color=ROXO_ESCURO,
                side=ft.BorderSide(1, "#D9D1E7"),
                shape=ft.RoundedRectangleBorder(radius=10),
                padding=ft.Padding.symmetric(horizontal=16, vertical=11),
            ),
        )

        cabecalho = ft.Container(
            padding=ft.Padding.only(bottom=16),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        spacing=12,
                        controls=[
                            ft.Container(
                                width=48, height=48, border_radius=15, bgcolor=LAVANDA,
                                alignment=ft.Alignment.CENTER,
                                content=ft.Icon(ft.Icons.AUTO_STORIES, color=ROXO, size=25),
                            ),
                            ft.Column(
                                spacing=1,
                                controls=[
                                    ft.Text("Diário de Bordo", size=22, weight=ft.FontWeight.BOLD, color=TEXTO),
                                    ft.Text("Seu projeto, organizado em um só lugar", size=12, color=CINZA),
                                ],
                            ),
                        ],
                    ),
                    ft.Row(spacing=14, controls=[texto_total_horas, botao_sair]),
                ],
            ),
        )

        perfil = ft.Container(
            padding=22,
            bgcolor=ft.Colors.WHITE,
            border_radius=18,
            border=ft.Border.all(1, BORDA),
            shadow=ft.BoxShadow(blur_radius=16, color="#180F2A0A", offset=ft.Offset(0, 5)),
            content=ft.Column(
                spacing=15,
                controls=[
                    ft.Row(
                        spacing=10,
                        controls=[
                            ft.Container(
                                width=38, height=38, bgcolor="#F1ECF8", border_radius=12,
                                alignment=ft.Alignment.CENTER,
                                content=ft.Icon(ft.Icons.FOLDER_OPEN_OUTLINED, color=ROXO, size=20),
                            ),
                            titulo_secao("Seu projeto", "Mantenha as informações principais sempre atualizadas."),
                        ],
                    ),
                    ft.Row(
                        wrap=True, run_spacing=10, spacing=12,
                        controls=[
                            input_nome_aluno,
                            input_titulo_tcc,
                            botao_principal("Salvar perfil", ft.Icons.SAVE_OUTLINED, ao_salvar_perfil),
                        ],
                    ),
                ],
            ),
        )

        etapas = ft.Container(
            padding=22,
            bgcolor="#F1EDF7",
            border_radius=18,
            border=ft.Border.all(1, "#E7DFF0"),
            content=ft.Column(
                spacing=15,
                controls=[
                    ft.Row(
                        spacing=10,
                        controls=[
                            ft.Container(
                                width=38, height=38, bgcolor="#E4DAF0", border_radius=12,
                                alignment=ft.Alignment.CENTER,
                                content=ft.Icon(ft.Icons.FLAG_OUTLINED, color=ROXO, size=20),
                            ),
                            titulo_secao("Etapas do projeto", "Divida o trabalho em partes e defina o peso de cada uma."),
                        ],
                    ),
                    ft.Row(
                        wrap=True, run_spacing=10, spacing=10,
                        controls=[
                            input_titulo_etapa,
                            input_peso_etapa,
                            botao_principal("Adicionar etapa", ft.Icons.ADD, ao_adicionar_etapa),
                        ],
                    ),
                    ft.Divider(color="#DED5EA", height=1),
                    lista_etapas_row,
                ],
            ),
        )

        atividades = ft.Container(
            padding=22,
            bgcolor=ft.Colors.WHITE,
            border_radius=18,
            border=ft.Border.all(1, BORDA),
            shadow=ft.BoxShadow(blur_radius=16, color="#180F2A08", offset=ft.Offset(0, 5)),
            content=ft.Column(
                spacing=15,
                controls=[
                    ft.Row(
                        spacing=10,
                        controls=[
                            ft.Container(
                                width=38, height=38, bgcolor="#E8F2ED", border_radius=12,
                                alignment=ft.Alignment.CENTER,
                                content=ft.Icon(ft.Icons.CHECKLIST_ROUNDED, color=VERDE, size=21),
                            ),
                            titulo_secao("Registro de atividades", "Anote o que você fez e acompanhe o andamento."),
                        ],
                    ),
                    ft.Row(
                        wrap=True, run_spacing=10, spacing=10,
                        controls=[
                            dropdown_etapa,
                            input_desc_atividade,
                            input_horas,
                            botao_principal("Registrar", ft.Icons.ADD_TASK, ao_adicionar_atividade, VERDE),
                        ],
                    ),
                    ft.Divider(color=BORDA, height=1),
                    coluna_atividades,
                ],
            ),
        )

        conteudo = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=16,
            controls=[
                cabecalho,
                perfil,
                etapas,
                atividades,
                ft.Container(
                    padding=ft.Padding.only(top=3, bottom=12),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "DIÁRIO DE BORDO  ·  SEU PROGRESSO, ETAPA POR ETAPA",
                        size=10, color="#9A96A5", weight=ft.FontWeight.W_500,
                    ),
                ),
            ],
        )
        self.page.add(conteudo)
        self.controle_tcc.carregar_tudo()
