import flet as ft
from models.model_atividade import AtividadeTCC


def criar_card_atividade(atividade: AtividadeTCC, on_mudar_status, on_remover) -> ft.Container:
    estilos = {
        "Pendente": ("#F8EFE2", "#A87535", "#E6C99F"),
        "Em andamento": ("#EAF0F8", "#557CA8", "#C8D8EB"),
        "Concluído": ("#E8F2ED", "#4E8A70", "#C5DFD1"),
    }
    fundo_status, cor_status, cor_borda = estilos.get(
        atividade.status, ("#F1F0F3", "#777487", "#DEDCE3")
    )
    titulo_etapa = getattr(atividade, "titulo_etapa", None) or f"Etapa #{atividade.etapa_id}"

    dropdown_status = ft.Dropdown(
        value=atividade.status,
        width=165,
        dense=True,
        options=[
            ft.DropdownOption(key="Pendente", text="Pendente"),
            ft.DropdownOption(key="Em andamento", text="Em andamento"),
            ft.DropdownOption(key="Concluído", text="Concluído"),
        ],
        on_select=lambda e: on_mudar_status(atividade, e.control.value),
        border_radius=9,
        border_color="#DED9E8",
        focused_border_color="#7256A8",
    )

    return ft.Container(
        padding=15,
        border=ft.Border.all(1, "#ECE9F1"),
        border_radius=13,
        bgcolor=ft.Colors.WHITE,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            wrap=True,
            spacing=12,
            run_spacing=10,
            controls=[
                ft.Column(
                    spacing=7,
                    width=520,
                    controls=[
                        ft.Row(
                            spacing=8,
                            wrap=True,
                            controls=[
                                ft.Container(
                                    padding=ft.Padding.symmetric(horizontal=9, vertical=5),
                                    bgcolor="#F0EBF8",
                                    border_radius=7,
                                    content=ft.Text(
                                        titulo_etapa,
                                        size=11,
                                        weight=ft.FontWeight.BOLD,
                                        color="#60478D",
                                    ),
                                ),
                                ft.Container(
                                    padding=ft.Padding.symmetric(horizontal=9, vertical=5),
                                    bgcolor=fundo_status,
                                    border_radius=7,
                                    content=ft.Text(
                                        atividade.status,
                                        size=11,
                                        weight=ft.FontWeight.BOLD,
                                        color=cor_status,
                                    ),
                                ),
                            ],
                        ),
                        ft.Text(atividade.descricao, size=14, color="#292638"),
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.Icon(ft.Icons.SCHEDULE, size=14, color="#8B8795"),
                                ft.Text(
                                    f"{atividade.horas_gastas:.1f} horas dedicadas",
                                    size=11,
                                    color="#777487",
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    spacing=5,
                    controls=[
                        dropdown_status,
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color="#C36C75",
                            tooltip="Excluir atividade",
                            on_click=lambda e: on_remover(atividade),
                        ),
                    ],
                ),
            ],
        ),
    )
