"""Ripple language interpreter."""


class RippleError(Exception):
    pass


# ---------------------------------------------------------------------------
# Lexer
# ---------------------------------------------------------------------------

KEYWORDS = {"let", "if", "else", "while", "fn", "return", "true", "false", "null"}


class Token:
    __slots__ = ("type", "value", "pos")

    def __init__(self, type_, value, pos):
        self.type = type_
        self.value = value
        self.pos = pos

    def __repr__(self):
        return f"Token({self.type!r}, {self.value!r})"


def tokenize(src):
    tokens = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            while i < n and src[i] != "\n":
                i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and src[j].isdigit():
                j += 1
            tokens.append(Token("INT", int(src[i:j]), i))
            i = j
            continue
        if c == '"':
            j = i + 1
            buf = []
            while True:
                if j >= n:
                    raise RippleError("unterminated string literal")
                ch = src[j]
                if ch == '"':
                    j += 1
                    break
                if ch == "\\":
                    if j + 1 >= n:
                        raise RippleError("unterminated string literal")
                    esc = src[j + 1]
                    if esc == '"':
                        buf.append('"')
                    elif esc == "\\":
                        buf.append("\\")
                    elif esc == "n":
                        buf.append("\n")
                    else:
                        raise RippleError(f"invalid escape sequence \\{esc}")
                    j += 2
                    continue
                buf.append(ch)
                j += 1
            tokens.append(Token("STR", "".join(buf), i))
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            word = src[i:j]
            if word in ("true", "false"):
                tokens.append(Token("BOOL", word == "true", i))
            elif word == "null":
                tokens.append(Token("NULL", None, i))
            elif word in KEYWORDS:
                tokens.append(Token(word, word, i))
            else:
                tokens.append(Token("IDENT", word, i))
            i = j
            continue
        # operators / punctuation
        two = src[i:i + 2]
        if two in ("==", "!=", "<=", ">=", "&&", "||"):
            tokens.append(Token(two, two, i))
            i += 2
            continue
        if c in "+-*/%<>=!(){};,":
            tokens.append(Token(c, c, i))
            i += 1
            continue
        raise RippleError(f"unexpected character {c!r} at position {i}")
    tokens.append(Token("EOF", None, n))
    return tokens


# ---------------------------------------------------------------------------
# AST nodes (simple tuples/classes)
# ---------------------------------------------------------------------------

class Node:
    pass


class NumLit(Node):
    def __init__(self, v):
        self.v = v


class StrLit(Node):
    def __init__(self, v):
        self.v = v


class BoolLit(Node):
    def __init__(self, v):
        self.v = v


class NullLit(Node):
    pass


class Ident(Node):
    def __init__(self, name):
        self.name = name


class Unary(Node):
    def __init__(self, op, expr):
        self.op = op
        self.expr = expr


class Binary(Node):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right


class Call(Node):
    def __init__(self, callee, args):
        self.callee = callee
        self.args = args


class FuncExpr(Node):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body


class LetStmt(Node):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr


class AssignStmt(Node):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr


class IfStmt(Node):
    def __init__(self, cond, then_block, else_block):
        self.cond = cond
        self.then_block = then_block
        self.else_block = else_block


class WhileStmt(Node):
    def __init__(self, cond, body):
        self.cond = cond
        self.body = body


class FuncDeclStmt(Node):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body


class ReturnStmt(Node):
    def __init__(self, expr):
        self.expr = expr


class ExprStmt(Node):
    def __init__(self, expr):
        self.expr = expr


class Block(Node):
    def __init__(self, stmts):
        self.stmts = stmts


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def check(self, type_):
        return self.peek().type == type_

    def expect(self, type_):
        tok = self.peek()
        if tok.type != type_:
            raise RippleError(
                f"expected {type_!r} but got {tok.type!r} at position {tok.pos}"
            )
        return self.advance()

    def parse_program(self):
        stmts = []
        while not self.check("EOF"):
            stmts.append(self.parse_stmt())
        return Block(stmts)

    def parse_block(self):
        self.expect("{")
        stmts = []
        while not self.check("}"):
            stmts.append(self.parse_stmt())
        self.expect("}")
        return Block(stmts)

    def parse_stmt(self):
        tok = self.peek()
        if tok.type == "let":
            self.advance()
            name = self.expect("IDENT").value
            self.expect("=")
            expr = self.parse_expr()
            self.expect(";")
            return LetStmt(name, expr)
        if tok.type == "if":
            self.advance()
            self.expect("(")
            cond = self.parse_expr()
            self.expect(")")
            then_block = self.parse_block()
            else_block = None
            if self.check("else"):
                self.advance()
                else_block = self.parse_block()
            return IfStmt(cond, then_block, else_block)
        if tok.type == "while":
            self.advance()
            self.expect("(")
            cond = self.parse_expr()
            self.expect(")")
            body = self.parse_block()
            return WhileStmt(cond, body)
        if tok.type == "fn":
            self.advance()
            name = self.expect("IDENT").value
            self.expect("(")
            params = []
            if not self.check(")"):
                params.append(self.expect("IDENT").value)
                while self.check(","):
                    self.advance()
                    params.append(self.expect("IDENT").value)
            self.expect(")")
            body = self.parse_block()
            return FuncDeclStmt(name, params, body)
        if tok.type == "return":
            self.advance()
            expr = None
            if not self.check(";"):
                expr = self.parse_expr()
            self.expect(";")
            return ReturnStmt(expr)
        if tok.type == "IDENT" and self.tokens[self.pos + 1].type == "=":
            name = self.advance().value
            self.advance()  # '='
            expr = self.parse_expr()
            self.expect(";")
            return AssignStmt(name, expr)
        # expression statement
        expr = self.parse_expr()
        self.expect(";")
        return ExprStmt(expr)

    # expr parsing, precedence climbing
    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        left = self.parse_and()
        while self.check("||"):
            self.advance()
            right = self.parse_and()
            left = Binary("||", left, right)
        return left

    def parse_and(self):
        left = self.parse_eq()
        while self.check("&&"):
            self.advance()
            right = self.parse_eq()
            left = Binary("&&", left, right)
        return left

    def parse_eq(self):
        left = self.parse_rel()
        while self.check("==") or self.check("!="):
            op = self.advance().type
            right = self.parse_rel()
            left = Binary(op, left, right)
        return left

    def parse_rel(self):
        left = self.parse_add()
        while self.peek().type in ("<", "<=", ">", ">="):
            op = self.advance().type
            right = self.parse_add()
            left = Binary(op, left, right)
        return left

    def parse_add(self):
        left = self.parse_mul()
        while self.peek().type in ("+", "-"):
            op = self.advance().type
            right = self.parse_mul()
            left = Binary(op, left, right)
        return left

    def parse_mul(self):
        left = self.parse_unary()
        while self.peek().type in ("*", "/", "%"):
            op = self.advance().type
            right = self.parse_unary()
            left = Binary(op, left, right)
        return left

    def parse_unary(self):
        if self.peek().type in ("!", "-"):
            op = self.advance().type
            expr = self.parse_unary()
            return Unary(op, expr)
        return self.parse_call()

    def parse_call(self):
        expr = self.parse_primary()
        while True:
            if self.check("("):
                self.advance()
                args = []
                if not self.check(")"):
                    args.append(self.parse_expr())
                    while self.check(","):
                        self.advance()
                        args.append(self.parse_expr())
                self.expect(")")
                expr = Call(expr, args)
            else:
                break
        return expr

    def parse_primary(self):
        tok = self.peek()
        if tok.type == "INT":
            self.advance()
            return NumLit(tok.value)
        if tok.type == "STR":
            self.advance()
            return StrLit(tok.value)
        if tok.type == "BOOL":
            self.advance()
            return BoolLit(tok.value)
        if tok.type == "NULL":
            self.advance()
            return NullLit()
        if tok.type == "IDENT":
            self.advance()
            return Ident(tok.value)
        if tok.type == "(":
            self.advance()
            expr = self.parse_expr()
            self.expect(")")
            return expr
        raise RippleError(f"unexpected token {tok.type!r} at position {tok.pos}")


# ---------------------------------------------------------------------------
# Runtime
# ---------------------------------------------------------------------------

class Environment:
    __slots__ = ("vars", "parent", "in_function")

    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent
        self.in_function = False

    def declare(self, name, value):
        if name in self.vars:
            raise RippleError(f"redeclaration of {name!r} in same scope")
        self.vars[name] = value

    def get(self, name):
        env = self
        while env is not None:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        raise RippleError(f"undeclared variable {name!r}")

    def set(self, name, value):
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        raise RippleError(f"assignment to undeclared variable {name!r}")


class RippleFunction:
    def __init__(self, name, params, body, closure):
        self.name = name
        self.params = params
        self.body = body
        self.closure = closure


class BuiltinFunction:
    def __init__(self, name, fn):
        self.name = name
        self.fn = fn


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


def is_truthy(v):
    if v is False or v is None:
        return False
    return True


def type_name(v):
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int"
    if isinstance(v, str):
        return "str"
    if v is None:
        return "null"
    if isinstance(v, (RippleFunction, BuiltinFunction)):
        return "function"
    return "unknown"


class Interpreter:
    def __init__(self):
        self.output = []
        self.global_env = Environment()
        self.global_env.declare("print", BuiltinFunction("print", self._builtin_print))
        self.global_env.declare("len", BuiltinFunction("len", self._builtin_len))

    def _builtin_print(self, args):
        if len(args) != 1:
            raise RippleError("print() expects 1 argument")
        self.output.append(args[0])
        return None

    def _builtin_len(self, args):
        if len(args) != 1:
            raise RippleError("len() expects 1 argument")
        v = args[0]
        if not isinstance(v, str):
            raise RippleError("len() expects a string argument")
        return len(v)

    def run(self, src):
        tokens = tokenize(src)
        parser = Parser(tokens)
        program = parser.parse_program()
        self.exec_block_stmts(program.stmts, self.global_env)
        return self.output

    def exec_block(self, block, parent_env):
        env = Environment(parent_env)
        self.exec_block_stmts(block.stmts, env)

    def exec_block_stmts(self, stmts, env):
        for stmt in stmts:
            self.exec_stmt(stmt, env)

    def exec_stmt(self, stmt, env):
        t = type(stmt)
        if t is LetStmt:
            value = self.eval_expr(stmt.expr, env)
            env.declare(stmt.name, value)
        elif t is AssignStmt:
            value = self.eval_expr(stmt.expr, env)
            env.set(stmt.name, value)
        elif t is IfStmt:
            cond = self.eval_expr(stmt.cond, env)
            if is_truthy(cond):
                self.exec_block(stmt.then_block, env)
            elif stmt.else_block is not None:
                self.exec_block(stmt.else_block, env)
        elif t is WhileStmt:
            while is_truthy(self.eval_expr(stmt.cond, env)):
                self.exec_block(stmt.body, env)
        elif t is FuncDeclStmt:
            func = RippleFunction(stmt.name, stmt.params, stmt.body, env)
            env.declare(stmt.name, func)
        elif t is ReturnStmt:
            if not env_in_function(env):
                raise RippleError("return outside of function")
            value = None
            if stmt.expr is not None:
                value = self.eval_expr(stmt.expr, env)
            raise ReturnSignal(value)
        elif t is ExprStmt:
            self.eval_expr(stmt.expr, env)
        else:
            raise RippleError(f"unknown statement type {t}")

    def eval_expr(self, node, env):
        t = type(node)
        if t is NumLit:
            return node.v
        if t is StrLit:
            return node.v
        if t is BoolLit:
            return node.v
        if t is NullLit:
            return None
        if t is Ident:
            return env.get(node.name)
        if t is Unary:
            return self.eval_unary(node, env)
        if t is Binary:
            return self.eval_binary(node, env)
        if t is Call:
            return self.eval_call(node, env)
        raise RippleError(f"unknown expression type {t}")

    def eval_unary(self, node, env):
        if node.op == "!":
            v = self.eval_expr(node.expr, env)
            return not is_truthy(v)
        if node.op == "-":
            v = self.eval_expr(node.expr, env)
            if isinstance(v, bool) or not isinstance(v, int):
                raise RippleError("unary - requires int operand")
            return -v
        raise RippleError(f"unknown unary operator {node.op}")

    def eval_binary(self, node, env):
        op = node.op
        if op == "&&":
            left = self.eval_expr(node.left, env)
            if not is_truthy(left):
                return False
            right = self.eval_expr(node.right, env)
            return is_truthy(right)
        if op == "||":
            left = self.eval_expr(node.left, env)
            if is_truthy(left):
                return True
            right = self.eval_expr(node.right, env)
            return is_truthy(right)

        left = self.eval_expr(node.left, env)
        right = self.eval_expr(node.right, env)

        if op == "==":
            return ripple_eq(left, right)
        if op == "!=":
            return not ripple_eq(left, right)

        if op == "+":
            if is_int(left) and is_int(right):
                return left + right
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            raise RippleError("+ requires two ints or two strings")

        if op in ("-", "*", "/", "%"):
            if not (is_int(left) and is_int(right)):
                raise RippleError(f"{op} requires two ints")
            if op == "-":
                return left - right
            if op == "*":
                return left * right
            if op == "/":
                if right == 0:
                    raise RippleError("division by zero")
                q = abs(left) // abs(right)
                if (left < 0) != (right < 0):
                    q = -q
                return q
            if op == "%":
                if right == 0:
                    raise RippleError("modulo by zero")
                r = abs(left) % abs(right)
                if left < 0:
                    r = -r
                return r

        if op in ("<", "<=", ">", ">="):
            if is_int(left) and is_int(right):
                pass
            elif isinstance(left, str) and isinstance(right, str):
                pass
            else:
                raise RippleError(f"{op} requires two ints or two strings")
            if op == "<":
                return left < right
            if op == "<=":
                return left <= right
            if op == ">":
                return left > right
            if op == ">=":
                return left >= right

        raise RippleError(f"unknown binary operator {op}")

    def eval_call(self, node, env):
        callee = self.eval_expr(node.callee, env)
        args = [self.eval_expr(a, env) for a in node.args]
        return self.call_function(callee, args)

    def call_function(self, callee, args):
        if isinstance(callee, BuiltinFunction):
            return callee.fn(args)
        if isinstance(callee, RippleFunction):
            if len(args) != len(callee.params):
                raise RippleError(
                    f"function {callee.name!r} expects {len(callee.params)} "
                    f"arguments but got {len(args)}"
                )
            call_env = Environment(callee.closure)
            call_env.in_function = True
            for pname, pval in zip(callee.params, args):
                call_env.declare(pname, pval)
            try:
                self.exec_block_stmts(callee.body.stmts, call_env)
            except ReturnSignal as r:
                return r.value
            return None
        raise RippleError("attempted to call a non-function value")


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def ripple_eq(left, right):
    lt = type_name(left)
    rt = type_name(right)
    if lt != rt:
        return False
    if lt == "function":
        return left is right
    return left == right


def env_in_function(env):
    e = env
    while e is not None:
        if getattr(e, "in_function", False):
            return True
        e = e.parent
    return False


def run(src):
    interp = Interpreter()
    return interp.run(src)
