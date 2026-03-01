import math
import random

import flet as ft
from sympy import sympify


def format_result(value):
    #Format a SymPy result for display with correct precision
    try:
        f = float(value)
        #simpy can return -inf or inf, which are not valid results
        if not math.isfinite(f):
            return "Erro"
        # Show as integer if there is no decimal part
        if f == int(f):
            return str(int(f))
        # Up to 10 significant figures, stripping non significant zeros
        return f"{f:.10g}"
    except Exception:
        return "Erro"


def add_thousand_separator(s):
    #Add a space as thousand separator to a numeric string for display
    if not s or s == "Erro":
        return s
    parts = s.split(".")
    parts[0] = f"{int(parts[0]):,}".replace(",", " ")
    return ".".join(parts)


# Base button class for all calculator buttons
# expand=1 means all buttons take equal space by default


@ft.control
class CalcButton(ft.Button):
    expand: int = 1

# Digit buttons (0-9 and decimal point)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_900
    color: ft.Colors = ft.Colors.WHITE

# Operator buttons (+, -, *, /, =)


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.DEEP_ORANGE
    color: ft.Colors = ft.Colors.WHITE

# Extra action buttons (AC, +/-, %)


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_800
    color: ft.Colors = ft.Colors.ORANGE_200


class CalculatorApp(ft.Column):
    def __init__(self):
        super().__init__()

        # Current expression being built (e.g. "2+3*4")
        self.expression = ""

        # Flag to indicate if a new calculation is starting
        self.new_input = True

        # Display text for the full expression (above the result)
        self.expression_display = ft.Text(value="", color=ft.Colors.WHITE_54, size=22, text_align=ft.TextAlign.RIGHT)

        # Display text for the result
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=48)

        # Calculator layout
        self.controls = [
            ft.Container(
                width=380,
                bgcolor=ft.Colors.BLACK,
                border_radius=20,
                padding=ft.Padding.only(left=12, right=12, top=20, bottom=12),
                content=ft.Column(
                    spacing=8,
                    controls=[
                        # Expression display row (above result), aligned to the right
                        ft.Row(
                            controls=[self.expression_display],
                            alignment=ft.MainAxisAlignment.END
                        ),
                        # Result display row, aligned to the right
                        ft.Row(
                            controls=[self.result],
                            alignment=ft.MainAxisAlignment.END
                        ),
                        # Row A: √, n!, mod, rand
                        ft.Row(spacing=8, controls=[
                            ExtraActionButton(
                                content="√", on_click=self.button_clicked),
                            ExtraActionButton(
                                content="n!", on_click=self.button_clicked),
                            ExtraActionButton(
                                content="mod", on_click=self.button_clicked),
                            ExtraActionButton(
                                content="rand", on_click=self.button_clicked),
                        ]),
                        # Row B: CE, ⬅️, (, )
                        ft.Row(spacing=8, controls=[
                            ExtraActionButton(
                                content="CE", on_click=self.button_clicked),
                            ExtraActionButton(
                                content="⬅️", on_click=self.button_clicked),
                            ExtraActionButton(
                                content="(", on_click=self.button_clicked),
                            ExtraActionButton(
                                content=")", on_click=self.button_clicked),
                        ]),
                        # Row 1: AC, +/-, %, /
                        ft.Row(spacing=8, controls=[
                            ExtraActionButton(
                                content="AC", on_click=self.button_clicked),
                            ExtraActionButton(
                                content="+/-", on_click=self.button_clicked),
                            ExtraActionButton(
                                content="%", on_click=self.button_clicked),
                            ActionButton(
                                content="/", on_click=self.button_clicked),
                        ]),
                        # Row 2: 7, 8, 9, *
                        ft.Row(spacing=8, controls=[
                            DigitButton(
                                content="7", on_click=self.button_clicked),
                            DigitButton(
                                content="8", on_click=self.button_clicked),
                            DigitButton(
                                content="9", on_click=self.button_clicked),
                            ActionButton(
                                content="*", on_click=self.button_clicked),
                        ]),
                        # Row 3: 4, 5, 6, -
                        ft.Row(spacing=8, controls=[
                            DigitButton(
                                content="4", on_click=self.button_clicked),
                            DigitButton(
                                content="5", on_click=self.button_clicked),
                            DigitButton(
                                content="6", on_click=self.button_clicked),
                            ActionButton(
                                content="-", on_click=self.button_clicked),
                        ]),
                        # Row 4: 1, 2, 3, +
                        ft.Row(spacing=8, controls=[
                            DigitButton(
                                content="1", on_click=self.button_clicked),
                            DigitButton(
                                content="2", on_click=self.button_clicked),
                            DigitButton(
                                content="3", on_click=self.button_clicked),
                            ActionButton(
                                content="+", on_click=self.button_clicked),
                        ]),
                        # Row 5: 0 (double width), ., =
                        ft.Row(spacing=8, controls=[
                            DigitButton(content="0", expand=2,
                                        on_click=self.button_clicked),
                            DigitButton(
                                content=".", on_click=self.button_clicked),
                            ActionButton(
                                content="=", on_click=self.button_clicked),
                        ]),
                    ]
                )
            )
        ]

    def button_clicked(self, e):
        data = e.control.content

        if data == "AC":
            self.expression = ""
            self.new_input = True
            self.expression_display.value = ""
            self.result.value = "0"
            self.update()
        elif data == "CE":
            self.expression = ""
            self.new_input = True
            self.result.value = "0"
            self.update()
        elif data == "⬅️":
            self.expression = self.expression[0:-1]
            self.new_input = False
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.update()
        elif data in ["(", ")"]:
            self.expression += data
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.new_input = False
            self.update()
        elif data in ["+", "-", "*", "/"]:
            self.expression += data
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.new_input = False
            self.update()
        elif data == "=":
            expression_before_equals = self.expression
            try:
                equals = format_result(sympify(self.expression))
            except Exception:
                equals = "Erro"
            self.expression = equals
            self.expression_display.value = expression_before_equals + " ="
            self.result.value = add_thousand_separator(equals)
            self.new_input = True
            self.update()
        elif data == "+/-":
            self.expression = f"-({self.expression})"
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.new_input = False
            self.update()
        elif data == "%":
            self.expression = format_result(sympify(f"({self.expression})/100"))
            self.expression_display.value = self.expression
            self.result.value = add_thousand_separator(self.expression)
            self.new_input = False
            self.update()
        elif data == "√":
            try:
                result = format_result(sympify(f"sqrt({self.expression})"))
            except Exception:
                result = "Erro"
            self.expression_display.value = f"√({self.expression})"
            self.expression = result
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.update()
        elif data == "n!":
            try:
                result = format_result(sympify(f"factorial({self.expression})"))
            except Exception:
                result = "Erro"
            self.expression_display.value = f"({self.expression})!"
            self.expression = result
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.update()
        elif data == "mod":
            try:
                result = format_result(sympify(f"Abs({self.expression})"))
            except Exception:
                result = "Erro"
            self.expression_display.value = f"|{self.expression}|"
            self.expression = result
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.update()
        elif data == "rand":
            result = format_result(random.random())
            self.expression = result
            self.expression_display.value = "rand"
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.update()
        else:   #If number or Decimal point
            if self.new_input:
                self.expression = data
                self.new_input = False
            else:
                self.expression += data
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.update()


def main(page: ft.Page):
    page.add(CalculatorApp())


if __name__ == "__main__":
    ft.run(main)
