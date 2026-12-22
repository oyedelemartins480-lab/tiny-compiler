"""Lexer, parser and interpreter for a mini language: let, print, while, arithmetic."""
import operator, re, sys

TOKENS = re.compile(r"\s*(?:(\d+)|([A-Za-z_]\w*)|(==|!=|<=|>=|[-+*/<>=(){};]))")
OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.floordiv,
       "<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge,
       "==": operator.eq, "!=": operator.ne}
LEVELS = [("==", "!=", "<", ">", "<=", ">="), ("+", "-"), ("*", "/")]


def lex(src):
    src, pos, out = src.rstrip(), 0, []
    while pos < len(src):
        m = TOKENS.match(src, pos)
        if not m:
            raise SyntaxError(f"bad character near {src[pos:pos + 10]!r}")
        num, name, sym = m.groups()
        out.append(int(num) if num else name or sym)
        pos = m.end()
    return out + [None]


class Parser:
    def __init__(self, src):
        self.t, self.i = lex(src), 0

    def take(self, expect=None):
        tok = self.t[self.i]
        if expect and tok != expect:
            raise SyntaxError(f"expected {expect!r}, got {tok!r}")
        self.i += 1
        return tok

    def program(self, end=None):
        body = []
        while self.t[self.i] != end:
            body.append(self.statement())
        return body

    def statement(self):
        word = self.take()
        if word == "while":
            cond = self.expr()
            self.take("{")
            body = self.program("}")
            self.take("}")
            return ("while", cond, body)
        if word == "print":
            node = ("print", self.expr())
        elif word == "let":
            name = self.take()
            self.take("=")
            node = ("let", name, self.expr())
        else:
            raise SyntaxError(f"unknown statement {word!r}")
        self.take(";")
        return node

    def expr(self, level=0):
        if level == len(LEVELS):
            tok = self.take()
            if tok == "(":
                node = self.expr()
                self.take(")")
                return node
            if tok is None or not (isinstance(tok, int) or tok.isidentifier()):
                raise SyntaxError(f"unexpected {tok!r}")
            return tok
        node = self.expr(level + 1)
        while self.t[self.i] in LEVELS[level]:
            node = (self.take(), node, self.expr(level + 1))
        return node


def evaluate(node, env):
    if isinstance(node, int):
        return node
    if isinstance(node, str):
        return env[node]
    op, a, b = node
    return OPS[op](evaluate(a, env), evaluate(b, env))


def execute(body, env, out):
    for node in body:
        if node[0] == "let":
            env[node[1]] = evaluate(node[2], env)
        elif node[0] == "print":
            out.append(evaluate(node[1], env))
        else:
            while evaluate(node[1], env):
                execute(node[2], env, out)


def run(src):
    out = []
    execute(Parser(src).program(), {}, out)
    return out


SAMPLE = """
let a = 0; let b = 1; let n = 0;
while n < 8 { print a; let t = a + b; let a = b; let b = t; let n = n + 1; }
"""

if __name__ == "__main__":
    print(*run(open(sys.argv[1]).read() if len(sys.argv) > 1 else SAMPLE), sep="\n")
