"""M02 — DSL parser/evaluator (BR-M02-01).

Whitelist estricta: min, max, if, floor, ceiling.
Sin loops, sin recursión definida por usuario, sin float.
"""
from __future__ import annotations

import re
from decimal import Decimal
from typing import Any

from .arithmetic import round_ceiling_peso, to_decimal

WHITELIST_FUNCS = {"min", "max", "if", "floor", "ceiling"}


class FormulaParseError(Exception):
    pass


class FormulaEvalError(Exception):
    pass


# ---------------- Tokenizer ----------------

_TOKEN_RE = re.compile(
    r"\s*(?:"
    r"(?P<NUMBER>\d+(?:\.\d+)?)"
    r"|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<CMP><=|>=|<|>|==|!=)"
    r"|(?P<OP>[+\-*/(),])"
    r")"
)


def _tokenize(src: str) -> list[tuple[str, str]]:
    tokens = []
    pos = 0
    while pos < len(src):
        m = _TOKEN_RE.match(src, pos)
        if not m:
            if src[pos].isspace():
                pos += 1
                continue
            raise FormulaParseError(f"Carácter inesperado en pos {pos}: {src[pos]!r}")
        val = m.group(m.lastgroup)
        if m.lastgroup == "NUMBER":
            tokens.append(("NUMBER", val))
        elif m.lastgroup == "IDENT":
            tokens.append(("IDENT", val))
        elif m.lastgroup == "CMP":
            tokens.append(("CMP", val))
        else:
            tokens.append(("OP", val))
        pos = m.end()
    tokens.append(("EOF", ""))
    return tokens


# ---------------- AST ----------------

class Node:
    pass


class Num(Node):
    def __init__(self, v: Decimal):
        self.v = v


class Var(Node):
    def __init__(self, name: str):
        self.name = name


class BinOp(Node):
    def __init__(self, op: str, l: Node, r: Node):
        self.op = op
        self.l = l
        self.r = r


class Unary(Node):
    def __init__(self, op: str, x: Node):
        self.op = op
        self.x = x


class Call(Node):
    def __init__(self, name: str, args: list[Node]):
        self.name = name
        self.args = args


# ---------------- Parser (recursive descent) ----------------

class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def peek(self):
        return self.tokens[self.i]

    def eat(self, *kinds):
        tok = self.tokens[self.i]
        if tok[0] in kinds or tok[1] in kinds:
            self.i += 1
            return tok
        raise FormulaParseError(f"Esperaba {kinds}, encontró {tok}")

    def parse(self) -> Node:
        node = self.comparison()
        if self.peek()[0] != "EOF":
            raise FormulaParseError(f"Tokens sobrantes: {self.peek()}")
        return node

    def comparison(self) -> Node:
        node = self.expr()
        while self.peek()[0] == "CMP":
            op = self.eat("CMP")[1]
            node = BinOp(op, node, self.expr())
        return node

    def expr(self) -> Node:
        node = self.term()
        while self.peek()[1] in ("+", "-"):
            op = self.eat("OP")[1]
            node = BinOp(op, node, self.term())
        return node

    def term(self) -> Node:
        node = self.factor()
        while self.peek()[1] in ("*", "/"):
            op = self.eat("OP")[1]
            node = BinOp(op, node, self.factor())
        return node

    def factor(self) -> Node:
        tok = self.peek()
        if tok[1] in ("+", "-"):
            op = self.eat("OP")[1]
            return Unary(op, self.factor())
        if tok[0] == "NUMBER":
            self.eat("NUMBER")
            return Num(Decimal(tok[1]))
        if tok[0] == "IDENT":
            self.eat("IDENT")
            if self.peek()[1] == "(":
                self.eat("OP")
                args = []
                if self.peek()[1] != ")":
                    args.append(self.comparison())
                    while self.peek()[1] == ",":
                        self.eat("OP")
                        args.append(self.comparison())
                self.eat("OP")  # )
                return Call(tok[1], args)
            return Var(tok[1])
        if tok[1] == "(":
            self.eat("OP")
            n = self.expr()
            self.eat("OP")  # )
            return n
        raise FormulaParseError(f"Token inesperado: {tok}")


def parse(src: str) -> Node:
    return _Parser(_tokenize(src)).parse()


# ---------------- Evaluator ----------------

def _eval(node: Node, env: dict[str, Decimal]) -> Decimal:
    if isinstance(node, Num):
        return node.v
    if isinstance(node, Var):
        if node.name not in env:
            raise FormulaEvalError(
                f"Variable desconocida: {node.name}. Disponibles: {sorted(env.keys())}"
            )
        return to_decimal(env[node.name])
    if isinstance(node, Unary):
        v = _eval(node.x, env)
        return -v if node.op == "-" else v
    if isinstance(node, BinOp):
        a = _eval(node.l, env)
        b = _eval(node.r, env)
        if node.op == "+":
            return a + b
        if node.op == "-":
            return a - b
        if node.op == "*":
            return a * b
        if node.op == "/":
            if b == 0:
                raise ZeroDivisionError("División por cero")
            return a / b
        if node.op == "<":
            return Decimal("1") if a < b else Decimal("0")
        if node.op == ">":
            return Decimal("1") if a > b else Decimal("0")
        if node.op == "<=":
            return Decimal("1") if a <= b else Decimal("0")
        if node.op == ">=":
            return Decimal("1") if a >= b else Decimal("0")
        if node.op == "==":
            return Decimal("1") if a == b else Decimal("0")
        if node.op == "!=":
            return Decimal("1") if a != b else Decimal("0")
        raise FormulaEvalError(f"Operador desconocido: {node.op}")
    if isinstance(node, Call):
        if node.name not in WHITELIST_FUNCS:
            raise FormulaEvalError(
                f"Función fuera de whitelist: {node.name}. Permitidas: {sorted(WHITELIST_FUNCS)}"
            )
        args = [_eval(a, env) for a in node.args]
        if node.name == "min":
            return min(args[0], args[1])
        if node.name == "max":
            return max(args[0], args[1])
        if node.name == "if":
            return args[1] if args[0] != 0 else args[2]
        if node.name == "floor":
            from decimal import ROUND_FLOOR
            return args[0].quantize(Decimal("1"), rounding=ROUND_FLOOR)
        if node.name == "ceiling":
            return round_ceiling_peso(args[0])
    raise FormulaEvalError(f"Nodo desconocido: {node}")


def evaluate(src: str, env: dict[str, Decimal]) -> Decimal:
    return _eval(parse(src), env)


def extract_identifiers(src: str) -> set[str]:
    """Devuelve los identificadores que NO son funciones (variables potenciales)."""
    out = set()
    def walk(n: Node):
        if isinstance(n, Var):
            out.add(n.name)
        elif isinstance(n, Unary):
            walk(n.x)
        elif isinstance(n, BinOp):
            walk(n.l); walk(n.r)
        elif isinstance(n, Call):
            for a in n.args:
                walk(a)
    walk(parse(src))
    return out
