import json
import os
import ast
import operator
from datetime import datetime

from kivy.lang import Builder
from kivy.core.window import Window
from kivy.utils import platform

from kivymd.app import MDApp
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton

# En escritorio, tamaño de vista previa tipo móvil
if platform not in ("android", "ios"):
    Window.size = (390, 780)

KV = """
MDScreen:
    md_bg_color: app.bg

    MDBoxLayout:
        orientation: "vertical"
        padding: "16dp"
        spacing: "12dp"

        MDBoxLayout:
            size_hint_y: None
            height: "48dp"
            spacing: "8dp"
            MDLabel:
                text: "Calculadora"
                font_style: "H5"
                bold: True
                theme_text_color: "Custom"
                text_color: app.text_color
            MDIconButton:
                icon: "history"
                theme_icon_color: "Custom"
                icon_color: app.accent
                on_release: app.show_history()

        MDBoxLayout:
            orientation: "vertical"
            size_hint_y: None
            height: "190dp"
            padding: "12dp"
            spacing: "8dp"
            md_bg_color: app.panel

            MDLabel:
                id: expression
                text: app.expression
                halign: "right"
                valign: "bottom"
                font_size: "24sp"
                theme_text_color: "Custom"
                text_color: app.muted
                text_size: self.width, None

            MDLabel:
                id: result
                text: app.result_text
                halign: "right"
                valign: "middle"
                font_size: "42sp"
                bold: True
                theme_text_color: "Custom"
                text_color: app.text_color
                text_size: self.width, None

        MDGridLayout:
            cols: 4
            spacing: "10dp"
            row_default_height: "68dp"
            row_force_default: True

            CalcButton:
                text: "AC"
                special: True
                on_release: app.clear_all()
            CalcButton:
                text: "⌫"
                special: True
                on_release: app.backspace()
            CalcButton:
                text: "%"
                special: True
                on_release: app.add_symbol("%")
            CalcButton:
                text: "÷"
                operator: True
                on_release: app.add_symbol("/")

            CalcButton:
                text: "7"
                on_release: app.add_symbol("7")
            CalcButton:
                text: "8"
                on_release: app.add_symbol("8")
            CalcButton:
                text: "9"
                on_release: app.add_symbol("9")
            CalcButton:
                text: "×"
                operator: True
                on_release: app.add_symbol("*")

            CalcButton:
                text: "4"
                on_release: app.add_symbol("4")
            CalcButton:
                text: "5"
                on_release: app.add_symbol("5")
            CalcButton:
                text: "6"
                on_release: app.add_symbol("6")
            CalcButton:
                text: "−"
                operator: True
                on_release: app.add_symbol("-")

            CalcButton:
                text: "1"
                on_release: app.add_symbol("1")
            CalcButton:
                text: "2"
                on_release: app.add_symbol("2")
            CalcButton:
                text: "3"
                on_release: app.add_symbol("3")
            CalcButton:
                text: "+"
                operator: True
                on_release: app.add_symbol("+")

            CalcButton:
                text: "±"
                special: True
                on_release: app.toggle_sign()
            CalcButton:
                text: "0"
                on_release: app.add_symbol("0")
            CalcButton:
                text: "."
                on_release: app.add_symbol(".")
            CalcButton:
                text: "="
                equals: True
                on_release: app.calculate()

        MDBoxLayout:
            size_hint_y: None
            height: "42dp"
            MDLabel:
                text: "Historial guardado en este dispositivo"
                font_size: "12sp"
                theme_text_color: "Custom"
                text_color: app.muted
            MDFlatButton:
                text: "VER"
                text_color: app.accent
                on_release: app.show_history()

<CalcButton@MDRectangleFlatButton>:
    text: ""
    font_size: "23sp"
    bold: True
    size_hint: (1, 1)
    md_bg_color: app.button_bg
    line_color: app.button_bg
    theme_text_color: "Custom"
    text_color: app.text_color
    special: False
    operator: False
    equals: False
    on_release: pass
    canvas.before:
        Color:
            rgba: app.accent if self.operator or self.equals else (app.special_bg if self.special else app.button_bg)
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [16, 16, 16, 16]
"""

class SafeEvaluator(ast.NodeVisitor):
    """Evalúa solo operaciones matemáticas permitidas; no usa eval()."""
    OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def visit_Expression(self, node):
        return self.visit(node.body)

    def visit_Constant(self, node):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Dato no permitido")

    def visit_BinOp(self, node):
        op = self.OPS.get(type(node.op))
        if not op:
            raise ValueError("Operación no permitida")
        left, right = self.visit(node.left), self.visit(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponente demasiado grande")
        return op(left, right)

    def visit_UnaryOp(self, node):
        op = self.OPS.get(type(node.op))
        if not op:
            raise ValueError("Operación no permitida")
        return op(self.visit(node.operand))

    def generic_visit(self, node):
        raise ValueError("Expresión no válida")


class CalculatorApp(MDApp):
    expression = ""
    result_text = "0"

    bg = (0.07, 0.08, 0.11, 1)
    panel = (0.12, 0.14, 0.18, 1)
    button_bg = (0.16, 0.18, 0.22, 1)
    special_bg = (0.24, 0.27, 0.32, 1)
    accent = (0.35, 0.62, 0.98, 1)
    text_color = (0.96, 0.97, 1, 1)
    muted = (0.65, 0.69, 0.76, 1)

    def build(self):
        self.title = "Calculadora con historial"
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"
        self.history_path = os.path.join(self.user_data_dir, "historial.json")
        self.history = self.load_history()
        return Builder.load_string(KV)

    def load_history(self):
        try:
            with open(self.history_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

    def save_history(self):
        try:
            with open(self.history_path, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def refresh(self):
        self.root.ids.expression.text = self.expression
        self.root.ids.result.text = self.result_text

    def add_symbol(self, symbol):
        if self.result_text != "0" and not self.expression and symbol not in "+-*/":
            self.expression = self.result_text
        if symbol == "%":
            if self.expression:
                self.expression += "/100"
        elif symbol == ".":
            # Evita puntos repetidos en el número actual
            current = self.expression.split("+")[-1].split("-")[-1].split("*")[-1].split("/")[-1]
            if "." not in current:
                self.expression += "."
        else:
            self.expression += symbol
        self.result_text = "0"
        self.refresh()

    def clear_all(self):
        self.expression = ""
        self.result_text = "0"
        self.refresh()

    def backspace(self):
        self.expression = self.expression[:-1]
        self.refresh()

    def toggle_sign(self):
        if self.expression:
            self.expression = "(-1)*(" + self.expression + ")"
        else:
            self.result_text = str(-float(self.result_text))
        self.refresh()

    def calculate(self):
        if not self.expression:
            return
        try:
            tree = ast.parse(self.expression, mode="eval")
            value = SafeEvaluator().visit(tree)
            if isinstance(value, float) and (value.is_integer()):
                value = int(value)
            result = str(value)
            item = {
                "expression": self.expression.replace("*", "×").replace("/", "÷"),
                "result": result,
                "date": datetime.now().strftime("%d/%m/%Y %H:%M")
            }
            self.history.insert(0, item)
            self.history = self.history[:100]
            self.save_history()
            self.result_text = result
            self.expression = self.expression.replace("*", "×").replace("/", "÷") + " ="
            self.refresh()
        except ZeroDivisionError:
            self.result_text = "No se puede dividir por 0"
            self.refresh()
        except Exception:
            self.result_text = "Expresión inválida"
            self.refresh()

    def show_history(self):
        if not self.history:
            content = "Todavía no hay cálculos guardados."
        else:
            content = "\n\n".join(
                f"{entry.get('expression', '')} = {entry.get('result', '')}\n{entry.get('date', '')}"
                for entry in self.history[:15]
            )
        self.dialog = MDDialog(
            title="Historial",
            text=content,
            buttons=[
                MDFlatButton(text="BORRAR HISTORIAL", on_release=self.clear_history),
                MDFlatButton(text="CERRAR", on_release=lambda *_: self.dialog.dismiss()),
            ],
        )
        self.dialog.open()

    def clear_history(self, *_):
        self.history = []
        self.save_history()
        self.dialog.dismiss()
        self.dialog = MDDialog(
            title="Historial",
            text="El historial se borró correctamente.",
            buttons=[MDFlatButton(text="OK", on_release=lambda *_: self.dialog.dismiss())],
        )
        self.dialog.open()


if __name__ == "__main__":
    CalculatorApp().run()
