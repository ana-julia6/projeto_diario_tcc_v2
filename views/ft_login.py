import flet as ft


ROXO = "#7654B8"
ROXO_ESCURO = "#35204F"
LAVANDA = "#EDE5F7"
CINZA = "#777383"


class TelaLogin:
    def __init__(self, page: ft.Page, controle_auth, on_login_sucesso):
        self.page = page
        self.controle_auth = controle_auth
        self.on_login_sucesso = on_login_sucesso

    def construir(self):
        self.page.clean()
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.page.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.page.bgcolor = "#F4F1F8"
        self.page.padding = 24

        estado = {"cadastro": False}

        def estilizar(campo):
            campo.border_radius = 11
            campo.border_color = "#DDD6E8"
            campo.focused_border_color = ROXO
            campo.cursor_color = ROXO
            campo.label_style = ft.TextStyle(color=CINZA)
            campo.text_size = 14
            return campo

        input_nome = estilizar(ft.TextField(label="Seu nome", width=330, max_length=60, visible=False))
        input_email = estilizar(ft.TextField(label="E-mail", width=330, max_length=254))
        input_senha = estilizar(
            ft.TextField(
                label="Senha",
                password=True,
                can_reveal_password=True,
                width=330,
                max_length=72,
                on_submit=lambda e: ao_confirmar(e),
            )
        )

        texto_subtitulo = ft.Text(
            "Entre para organizar e acompanhar seu projeto.",
            size=13,
            color=CINZA,
            text_align=ft.TextAlign.CENTER,
        )

        botao_principal = ft.Button(
            "Entrar",
            icon=ft.Icons.ARROW_FORWARD_ROUNDED,
            on_click=lambda e: ao_confirmar(e),
            width=330,
            style=ft.ButtonStyle(
                bgcolor=ROXO,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=11),
                padding=ft.Padding.symmetric(vertical=15),
            ),
        )
        botao_alternar = ft.TextButton(
            "Não tem conta? Criar conta",
            on_click=lambda e: alternar(e),
            style=ft.ButtonStyle(color=ROXO_ESCURO),
        )

        def aplicar_modo():
            cadastro = estado["cadastro"]
            input_nome.visible = cadastro
            texto_subtitulo.value = (
                "Crie sua conta para começar a acompanhar seu projeto."
                if cadastro else "Entre para organizar e acompanhar seu projeto."
            )
            botao_principal.content = "Criar conta" if cadastro else "Entrar"
            botao_principal.icon = ft.Icons.PERSON_ADD_ALT_1 if cadastro else ft.Icons.ARROW_FORWARD_ROUNDED
            botao_alternar.content = "Já tem conta? Entrar" if cadastro else "Não tem conta? Criar conta"
            self.page.update()

        def alternar(e):
            estado["cadastro"] = not estado["cadastro"]
            aplicar_modo()

        def ao_confirmar(e):
            if estado["cadastro"]:
                resultado = self.controle_auth.fazer_cadastro(
                    input_nome.value, input_email.value, input_senha.value
                )
                if resultado == "logado":
                    self.on_login_sucesso()
                elif resultado == "confirmar":
                    estado["cadastro"] = False
                    input_senha.value = ""
                    aplicar_modo()
            else:
                if self.controle_auth.fazer_login(input_email.value, input_senha.value):
                    self.on_login_sucesso()

        marca = ft.Container(
            width=350,
            padding=30,
            bgcolor=ROXO_ESCURO,
            border_radius=22,
            content=ft.Column(
                spacing=18,
                horizontal_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Container(
                        width=54, height=54, border_radius=17,
                        bgcolor="#624582",
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(ft.Icons.AUTO_STORIES, color=ft.Colors.WHITE, size=28),
                    ),
                    ft.Text("IDEIAS EM MOVIMENTO.", size=31, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ft.Container(width=52, height=4, bgcolor="#C5A7EA", border_radius=4),
                    ft.Text(
                        "Organize suas etapas, registre cada avanço e acompanhe a construção do seu projeto.",
                        size=14, color="#E3D9EF",
                    ),
                    ft.Container(height=8),
                    ft.Row(
                        spacing=9,
                        controls=[
                            ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, color="#C5A7EA", size=18),
                            ft.Text("Tudo no seu ritmo.", size=12, color="#E3D9EF"),
                        ],
                    ),
                ],
            ),
        )

        cartao = ft.Container(
            width=420,
            padding=ft.Padding(left=38, right=38, top=38, bottom=32),
            border_radius=22,
            bgcolor=ft.Colors.WHITE,
            border=ft.Border.all(1, "#EBE6F0"),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=30,
                color="#24143B18",
                offset=ft.Offset(0, 10),
            ),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14,
                controls=[
                    ft.Text("Bem-vindo de volta", size=24, weight=ft.FontWeight.BOLD, color="#292536"),
                    ft.Text("Acesse seu Diário de Bordo", size=13, color=CINZA),
                    ft.Container(height=5),
                    texto_subtitulo,
                    ft.Container(height=2),
                    input_nome,
                    input_email,
                    input_senha,
                    botao_principal,
                    botao_alternar,
                ],
            ),
        )

        largura = self.page.width or 1000
        if largura < 850:
            conteudo = ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=16,
                controls=[marca, cartao],
            )
        else:
            conteudo = ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0,
                controls=[marca, cartao],
            )

        rodape = ft.Text(
            "DIÁRIO DE BORDO  ·  TCC / PROJETO INTEGRADOR",
            size=10,
            color="#8C8498",
            weight=ft.FontWeight.W_500,
        )
        self.page.add(
            ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[conteudo, rodape],
            )
        )
        self.page.update()
