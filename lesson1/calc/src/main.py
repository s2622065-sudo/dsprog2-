from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


# 科学計算用のボタンクラスを追加
@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_800
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.is_scientific = False  # 科学計算モードの状態管理
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=24)

        # 科学計算用のボタンパネル（初期状態は非表示）
        self.sci_panel = ft.Column(
            visible=False,
            expand=2,
            controls=[
                ft.Row(
                    controls=[
                        ScientificButton(content="sin", on_click=self.button_clicked),
                        ScientificButton(content="cos", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="tan", on_click=self.button_clicked),
                        ScientificButton(content="log", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="√", on_click=self.button_clicked),
                        ScientificButton(content="x²", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="π", on_click=self.button_clicked),
                        ScientificButton(content="e", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="1/x", on_click=self.button_clicked),
                        ScientificButton(content="n!", on_click=self.button_clicked),
                    ]
                ),
            ],
        )

        # 標準の電卓パネル
        self.std_panel = ft.Column(
            expand=4,
            controls=[
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ],
        )

        self.content = ft.Column(
            controls=[
                # 上部バー：モード切替ボタンと計算結果表示
                ft.Row(
                    controls=[
                        ft.Button(
                            content="Sci",
                            bgcolor=ft.Colors.BLUE_GREY_700,
                            color=ft.Colors.WHITE,
                            on_click=self.toggle_mode,
                        ),
                        self.result,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                # メインボタンエリア（左に科学計算パネル、右に標準パネル）
                ft.Row(
                    controls=[
                        self.sci_panel,
                        self.std_panel,
                    ]
                ),
            ]
        )

    def toggle_mode(self, e):
        """通常モードと科学計算モードを切り替える"""
        self.is_scientific = not self.is_scientific
        self.sci_panel.visible = self.is_scientific
        # 科学計算モード時は横幅を広げる
        self.width = 520 if self.is_scientific else 350
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data == "%":
            self.result.value = str(self.format_number(float(self.result.value) / 100))
            self.reset()

        elif data == "+/-":
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)
            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        # --- ここから科学計算の処理 ---
        elif data in ("sin", "cos", "tan", "log", "√", "x²", "π", "e", "1/x", "n!"):
            self.handle_scientific(data)

        self.update()

    def handle_scientific(self, data):
        """科学計算ボタンの処理"""
        try:
            val = float(self.result.value)

            if data == "π":
                res = math.pi
            elif data == "e":
                res = math.e
            elif data == "sin":
                # 度数法（deg）として計算する場合は math.radians(val) を使用
                res = math.sin(math.radians(val))
            elif data == "cos":
                res = math.cos(math.radians(val))
            elif data == "tan":
                res = math.tan(math.radians(val))
            elif data == "log":
                if val <= 0:
                    self.result.value = "Error"
                    return
                res = math.log10(val)
            elif data == "√":
                if val < 0:
                    self.result.value = "Error"
                    return
                res = math.sqrt(val)
            elif data == "x²":
                res = val**2
            elif data == "1/x":
                if val == 0:
                    self.result.value = "Error"
                    return
                res = 1 / val
            elif data == "n!":
                if val < 0 or val % 1 != 0:
                    self.result.value = "Error"
                    return
                res = math.factorial(int(val))

            # 浮動小数点の誤差対策（例: sin(180) が極小値になるのを防ぐ）
            res = round(res, 10)
            self.result.value = str(self.format_number(res))
            self.new_operand = True

        except Exception:
            self.result.value = "Error"
            self.reset()

    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)
        elif operator == "-":
            return self.format_number(operand1 - operand2)
        elif operator == "*":
            return self.format_number(operand1 * operand2)
        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)