import asyncio
import json
import math
import random
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import duckdb
import flet as ft
from sympy import sympify

PARQUET_PATH = Path.home() / ".tp1_calculadora" / "history.parquet"


def _write_parquet(data: list[dict], path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("CREATE TABLE h (idx INT, timestamp VARCHAR, expression VARCHAR, result VARCHAR)")
    rows = [(d["index"], d["timestamp"], d["expression"], d["result"]) for d in data]
    con.executemany("INSERT INTO h VALUES (?, ?, ?, ?)", rows)
    con.execute(f"COPY h TO '{path.as_posix()}' (FORMAT PARQUET)")
    con.close()


def _read_parquet(path: Path) -> list[dict]:
    if not path.exists():
        return []
    con = duckdb.connect()
    rows = con.execute(f"SELECT * FROM read_parquet('{path.as_posix()}') ORDER BY idx").fetchall()
    con.close()
    return [{"index": r[0], "timestamp": r[1], "expression": r[2], "result": r[3]} for r in rows]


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
    pass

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


@dataclass
class HistoryRecord:
    index: int
    timestamp: datetime
    expression: str
    result: str


class HistoryRecordView(ft.Container):
    def __init__(self, entry: HistoryRecord, on_delete, on_copy):
        super().__init__()
        self.bgcolor = ft.Colors.GREY_900
        self.border_radius = 8
        self.padding = 0
        self.border = ft.Border.all(1, ft.Colors.WHITE_12)
        self.clip_behavior = ft.ClipBehavior.ANTI_ALIAS
        self.content = ft.Row(
            spacing=0,
            controls=[
                ft.Container(width=4, bgcolor=ft.Colors.DEEP_ORANGE),
                ft.Container(
                    expand=True,
                    padding=ft.Padding.only(left=12, right=4, top=10, bottom=10),
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(entry.result, color=ft.Colors.WHITE, size=22),
                                    ft.Text(entry.expression, color=ft.Colors.WHITE_54, size=13),
                                    ft.Text(
                                        f"#{entry.index} · {entry.timestamp.strftime('%d/%m %H:%M')}",
                                        color=ft.Colors.WHITE_38,
                                        size=11,
                                    ),
                                ],
                            ),
                            ft.Column(
                                spacing=0,
                                controls=[
                                    ft.IconButton(icon=ft.Icons.COPY_ALL, icon_color=ft.Colors.ORANGE_200, icon_size=18, on_click=on_copy),
                                    ft.IconButton(icon=ft.Icons.REMOVE_CIRCLE_OUTLINE, icon_color=ft.Colors.ORANGE_200, icon_size=18, on_click=on_delete),
                                ],
                            ),
                        ],
                    ),
                ),
            ],
        )


class CalculatorApp(ft.Column):
    def __init__(self, fullscreen=False):
        super().__init__()

        if fullscreen:
            self.expand = True

        # Button height: taller on mobile, default on desktop
        self._bh = 55 if fullscreen else None

        # Current expression being built (e.g. "2+3*4")
        self.expression = ""

        # Flag to indicate if a new calculation is starting
        self.new_input = True

        # History state
        self.history: list[HistoryRecord] = []
        self.next_index = 1
        self.history_list = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)
        self.history_panel = ft.Container(
            expand=True if fullscreen else None,
            width=None if fullscreen else 380,
            bgcolor=ft.Colors.BLACK,
            border_radius=None if fullscreen else 20,
            padding=ft.Padding.only(left=12, right=12, top=20, bottom=70 if fullscreen else 12),
            visible=False,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text("Histórico", color=ft.Colors.ORANGE_200, size=24, weight=ft.FontWeight.W_600),
                            ft.IconButton(icon=ft.Icons.CLOSE, icon_color=ft.Colors.WHITE, on_click=self.toggle_history),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Divider(height=1, color=ft.Colors.WHITE_12),
                    self.history_list,
                ],
            ),
        )

        # Display text for the full expression (above the result)
        self.expression_display = ft.Text(value="", color=ft.Colors.WHITE_54, size=22, text_align=ft.TextAlign.RIGHT)

        # Display text for the result
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=48)

        # Calculator layout
        self.controls = [
            ft.Container(
                expand=True if fullscreen else None,
                width=None if fullscreen else 380,
                bgcolor=ft.Colors.BLACK,
                border_radius=None if fullscreen else 20,
                padding=ft.Padding.only(left=12, right=12, top=20, bottom=70 if fullscreen else 12),
                content=ft.Column(
                    expand=True if fullscreen else None,
                    spacing=8,
                    controls=[
                        # History toggle button, top-right
                        ft.Row(
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.HISTORY,
                                    icon_color=ft.Colors.WHITE,
                                    on_click=self.toggle_history,
                                )
                            ],
                            alignment=ft.MainAxisAlignment.END,
                        ),
                        # Spacer: pushes display and buttons to the bottom on fullscreen
                        ft.Container(expand=True if fullscreen else None),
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
                        # Row A: √, n!, mod, ⬅️
                        ft.Row(spacing=8, height=60 if fullscreen else None, controls=[
                            ExtraActionButton(
                                content="√", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content="n!", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content="mod", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content="⌫", on_click=self.button_clicked, height=self._bh),
                        ]),
                        # Row B: CE, rand, (, )
                        ft.Row(spacing=8, height=60 if fullscreen else None, controls=[
                            ExtraActionButton(
                                content="CE", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content="rand", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content="(", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content=")", on_click=self.button_clicked, height=self._bh),
                        ]),
                        # Row 1: AC, +/-, %, /
                        ft.Row(spacing=8, height=60 if fullscreen else None, controls=[
                            ExtraActionButton(
                                content="AC", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content="+/-", on_click=self.button_clicked, height=self._bh),
                            ExtraActionButton(
                                content="%", on_click=self.button_clicked, height=self._bh),
                            ActionButton(
                                content="/", on_click=self.button_clicked, height=self._bh),
                        ]),
                        # Row 2: 7, 8, 9, *
                        ft.Row(spacing=8, height=60 if fullscreen else None, controls=[
                            DigitButton(
                                content="7", on_click=self.button_clicked, height=self._bh),
                            DigitButton(
                                content="8", on_click=self.button_clicked, height=self._bh),
                            DigitButton(
                                content="9", on_click=self.button_clicked, height=self._bh),
                            ActionButton(
                                content="*", on_click=self.button_clicked, height=self._bh),
                        ]),
                        # Row 3: 4, 5, 6, -
                        ft.Row(spacing=8, height=60 if fullscreen else None, controls=[
                            DigitButton(
                                content="4", on_click=self.button_clicked, height=self._bh),
                            DigitButton(
                                content="5", on_click=self.button_clicked, height=self._bh),
                            DigitButton(
                                content="6", on_click=self.button_clicked, height=self._bh),
                            ActionButton(
                                content="-", on_click=self.button_clicked, height=self._bh),
                        ]),
                        # Row 4: 1, 2, 3, +
                        ft.Row(spacing=8, height=60 if fullscreen else None, controls=[
                            DigitButton(
                                content="1", on_click=self.button_clicked, height=self._bh),
                            DigitButton(
                                content="2", on_click=self.button_clicked, height=self._bh),
                            DigitButton(
                                content="3", on_click=self.button_clicked, height=self._bh),
                            ActionButton(
                                content="+", on_click=self.button_clicked, height=self._bh),
                        ]),
                        # Row 5: 0 (double width), ., =
                        ft.Row(spacing=8, height=60 if fullscreen else None, controls=[
                            DigitButton(content="0", expand=2,
                                        on_click=self.button_clicked, height=self._bh),
                            DigitButton(
                                content=".", on_click=self.button_clicked, height=self._bh),
                            ActionButton(
                                content="=", on_click=self.button_clicked, height=self._bh),
                        ]),
                    ]
                )
            ),
            self.history_panel,
        ]

    def button_clicked(self, e):
        data = e.control.content

        if data == "AC":
            self.expression = ""
            self.new_input = True
            self.expression_display.value = ""
            self.result.value = "0"
            self.expression_display.update()
            self.result.update()
        elif data == "CE":
            self.expression = ""
            self.new_input = True
            self.result.value = "0"
            self.expression_display.update()
            self.result.update()
        elif data == "⌫":
            self.expression = self.expression[0:-1]
            self.new_input = False
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.expression_display.update()
            self.result.update()
        elif data in ["(", ")"]:
            self.expression += data
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.new_input = False
            self.expression_display.update()
            self.result.update()
        elif data in ["+", "-", "*", "/"]:
            self.expression += data
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.new_input = False
            self.expression_display.update()
            self.result.update()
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
            if equals != "Erro":
                self.add_to_history(expression_before_equals, equals)
            self.expression_display.update()
            self.result.update()
        elif data == "+/-":
            self.expression = f"-({self.expression})"
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.new_input = False
            self.expression_display.update()
            self.result.update()
        elif data == "%":
            self.expression = format_result(sympify(f"({self.expression})/100"))
            self.expression_display.value = self.expression
            self.result.value = add_thousand_separator(self.expression)
            self.new_input = False
            self.expression_display.update()
            self.result.update()
        elif data == "√":
            try:
                result = format_result(sympify(f"sqrt({self.expression})"))
            except Exception:
                result = "Erro"
            self.expression_display.value = f"√({self.expression})"
            if result != "Erro":
                self.add_to_history(f"√({self.expression})", result)
            self.expression = result
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.expression_display.update()
            self.result.update()
        elif data == "n!":
            try:
                result = format_result(sympify(f"factorial({self.expression})"))
            except Exception:
                result = "Erro"
            self.expression_display.value = f"({self.expression})!"
            if result != "Erro":
                self.add_to_history(f"({self.expression})!", result)
            self.expression = result
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.expression_display.update()
            self.result.update()
        elif data == "mod":
            try:
                result = format_result(sympify(f"Abs({self.expression})"))
            except Exception:
                result = "Erro"
            self.expression_display.value = f"|{self.expression}|"
            if result != "Erro":
                self.add_to_history(f"|{self.expression}|", result)
            self.expression = result
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.expression_display.update()
            self.result.update()
        elif data == "rand":
            result = format_result(random.random())
            self.expression = result
            self.expression_display.value = "rand"
            self.result.value = add_thousand_separator(result)
            self.new_input = True
            self.expression_display.update()
            self.result.update()
        else:   #If number or Decimal point
            if self.new_input:
                self.expression = data
                self.new_input = False
            else:
                self.expression += data
            self.expression_display.value = self.expression
            self.result.value = self.expression
            self.expression_display.update()
            self.result.update()

    def toggle_history(self, _):
        showing = not self.history_panel.visible
        self.history_panel.visible = showing
        self.controls[0].visible = not showing
        if showing:
            self.history_list.update()
        self.update()

    def _make_entry_view(self, entry: HistoryRecord) -> HistoryRecordView:
        def on_delete(_):
            self._delete_entry(entry)

        def on_copy(_):
            self._copy_result(entry)

        return HistoryRecordView(entry, on_delete=on_delete, on_copy=on_copy)

    def add_to_history(self, expression: str, result: str):
        entry = HistoryRecord(
            index=self.next_index,
            timestamp=datetime.now(),
            expression=expression,
            result=result,
        )
        self.next_index += 1
        self.history.append(entry)
        self.history_list.controls.insert(0, self._make_entry_view(entry))

        # Auto-delete oldest when over 10 entries
        if len(self.history) > 10:
            self.history.pop(0)
            self.history_list.controls.pop()

        if self.history_panel.visible:
            self.history_list.update()
        self._save_history()

    def _load_history(self):
        async def do_load():
            data = await asyncio.to_thread(_read_parquet, PARQUET_PATH)
            if not data:
                raw = await ft.SharedPreferences().get("calc.history")
                if not raw:
                    return
                data = json.loads(raw)
            for item in data:
                entry = HistoryRecord(
                    index=item["index"],
                    timestamp=datetime.fromisoformat(item["timestamp"]),
                    expression=item["expression"],
                    result=item["result"],
                )
                self.history.append(entry)
                if entry.index >= self.next_index:
                    self.next_index = entry.index + 1
                self.history_list.controls.insert(0, self._make_entry_view(entry))
        self.page.run_task(do_load)

    def did_mount(self):
        self._load_history()

    def _delete_entry(self, entry: HistoryRecord):
        idx = self.history.index(entry)
        control_idx = len(self.history) - 1 - idx
        self.history.remove(entry)
        self.history_list.controls.pop(control_idx)
        self.history_list.update()
        self._save_history()

    def _copy_result(self, entry: HistoryRecord):
        async def do_copy():
            try:
                await ft.Clipboard().set(entry.result)
                self.page.show_dialog(ft.SnackBar(ft.Text("Resultado copiado!")))
            except Exception:
                self.page.show_dialog(ft.SnackBar(ft.Text("Não foi possível copiar.")))
        self.page.run_task(do_copy)

    def _save_history(self):
        async def do_save():
            data = []
            for entry in self.history:
                data.append({
                    "index": entry.index,
                    "timestamp": entry.timestamp.isoformat(),
                    "expression": entry.expression,
                    "result": entry.result,
                })
            await ft.SharedPreferences().set("calc.history", json.dumps(data))
            try:
                await asyncio.to_thread(_write_parquet, data, PARQUET_PATH)
            except Exception:
                pass
        self.page.run_task(do_save)


def main(page: ft.Page):
    mobile = page.platform in [ft.PagePlatform.ANDROID, ft.PagePlatform.IOS]
    if mobile:
        page.padding = 0
        page.bgcolor = ft.Colors.BLACK
    page.add(CalculatorApp(fullscreen=mobile))


if __name__ == "__main__":
    ft.run(main, assets_dir="../assets", view=ft.AppView.WEB_BROWSER)
