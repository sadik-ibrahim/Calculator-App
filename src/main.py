import flet as ft
@ft.control
class CalcButton(ft.Button):
    expand: int = 1
@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_800
    color: ft.Colors = ft.Colors.WHITE
@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.PURPLE
    color: ft.Colors = ft.Colors.WHITE
@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_400
    color: ft.Colors = ft.Colors.BLACK
    
class CalculatorApp(ft.Column):
    def __init__(self):
        super().__init__()
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=40)
        self.controls = [
            ft.Container(
                width=350,
                bgcolor=ft.Colors.BLACK,
                border_radius=20,
                padding=20,
                content=ft.Column(
                    controls=[
                        ft.Row(controls=[self.result], alignment=ft.MainAxisAlignment.END),
                        ft.Row(controls=[
                        ExtraActionButton(content="AC"),
                        ExtraActionButton(content="+/-"),
                        ExtraActionButton(content="%"),
                        ActionButton(content="/"),
                    ]),
                    ft.Row(controls=[
                        DigitButton(content="7"),
                        DigitButton(content="8"),
                        DigitButton(content="9"),
                        ActionButton(content="*"),
                    ]),
                    ft.Row(controls=[
                        DigitButton(content="4"),
                        DigitButton(content="5"),
                        DigitButton(content="6"),
                        ActionButton(content="-"),
                    ]),
                    ft.Row(controls=[
                        DigitButton(content="1"),
                        DigitButton(content="2"),
                        DigitButton(content="3"),
                        ActionButton(content="+"),
                    ]),
                    ft.Row(controls=[
                        DigitButton(content="0", expand=2),
                        DigitButton(content="."),
                        ActionButton(content="="),
                    ]),
                    ]
                )
            )
        ]
        
def main(page: ft.Page):
    page.add(CalculatorApp())
    
if __name__ == "__main__":
    ft.run(main)