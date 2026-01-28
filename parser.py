from __future__ import annotations

from typing import List, Tuple

from tokens import TokenType, Token
import ast_nodes as ast


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.current = 0
        self.errors: List[dict] = []

    def parse(self) -> Tuple[ast.Program, List[dict]]:
        statements: List[ast.Node] = []
        while not self._is_at_end():
            stmt = self._decl_or_stmt()
            if stmt is not None:
                statements.append(stmt)
        return ast.Program(body=statements, line=1), self.errors

    # -------------- helpers --------------
    def _is_at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]

    def _advance(self) -> Token:
        if not self._is_at_end():
            self.current += 1
        return self._previous()

    def _check(self, ttype: TokenType) -> bool:
        if self._is_at_end():
            return False
        return self._peek().type == ttype

    def _match(self, *types: TokenType) -> bool:
        for t in types:
            if self._check(t):
                self._advance()
                return True
        return False

    def _consume(self, ttype: TokenType, code: str) -> Token:
        if self._check(ttype):
            return self._advance()
        token = self._peek()
        self._error(code, token, expected=ttype)
        # simple recovery: do not advance here, caller can sync
        return token

    def _error(self, code: str, token: Token, expected: TokenType | None = None) -> None:
        self.errors.append(
            {
                "phase": "syn",
                "code": code,
                "line": token.line,
                "column": token.column,
                "context": {
                    "found": token.lexeme,
                    "expected": expected.name if expected else None,
                },
            }
        )
        self._synchronize()

    def _synchronize(self) -> None:
        # skip until after a semicolon or at the start of a new statement/block
        while not self._is_at_end():
            if self._previous().type == TokenType.SEMI:
                return
            if self._peek().type in (
                TokenType.INT_KW,
                TokenType.FLOAT_KW,
                TokenType.IF_KW,
                TokenType.WHILE_KW,
                TokenType.PRINT_KW,
                TokenType.LBRACE,
            ):
                return
            self._advance()

    # -------------- grammar --------------
    def _decl_or_stmt(self) -> ast.Node | None:
        if self._match(TokenType.INT_KW, TokenType.FLOAT_KW):
            type_token = self._previous()
            return self._var_decl(type_token)
        return self._stmt()

    def _var_decl(self, type_token: Token) -> ast.VarDecl | None:
        var_type = "int" if type_token.type == TokenType.INT_KW else "float"
        name_tok = self._consume(TokenType.IDENT, "EXPECTED_IDENT")
        init_expr = None
        if self._match(TokenType.ASSIGN):
            init_expr = self._expr()
        if not self._match(TokenType.SEMI):
            # specific missing semicolon error
            self._error("MISSING_SEMI", self._peek())
            return None
        return ast.VarDecl(
            var_type=var_type,
            name=name_tok.lexeme,
            init=init_expr,
            line=type_token.line,
        )

    def _stmt(self) -> ast.Node | None:
        if self._match(TokenType.IF_KW):
            return self._if_stmt(self._previous())
        if self._match(TokenType.WHILE_KW):
            return self._while_stmt(self._previous())
        if self._match(TokenType.PRINT_KW):
            return self._print_stmt(self._previous())
        if self._match(TokenType.LBRACE):
            return self._block(self._previous())
        return self._assign_stmt()

    def _assign_stmt(self) -> ast.Assign | None:
        if not self._check(TokenType.IDENT):
            token = self._peek()
            self._error("EXPECTED_STATEMENT", token)
            return None
        name_tok = self._advance()
        self._consume(TokenType.ASSIGN, "EXPECTED_ASSIGN")
        value = self._expr()
        if not self._match(TokenType.SEMI):
            self._error("MISSING_SEMI", self._peek())
            return None
        return ast.Assign(name=name_tok.lexeme, value=value, line=name_tok.line)

    def _if_stmt(self, if_tok: Token) -> ast.If | None:
        self._consume(TokenType.LPAREN, "EXPECTED_LPAREN")
        condition = self._expr()
        self._consume(TokenType.RPAREN, "EXPECTED_RPAREN")
        then_branch = self._stmt()
        else_branch = None
        if self._match(TokenType.ELSE_KW):
            else_branch = self._stmt()
        return ast.If(
            condition=condition,
            then_branch=then_branch,
            else_branch=else_branch,
            line=if_tok.line,
        )

    def _while_stmt(self, while_tok: Token) -> ast.While | None:
        self._consume(TokenType.LPAREN, "EXPECTED_LPAREN")
        condition = self._expr()
        self._consume(TokenType.RPAREN, "EXPECTED_RPAREN")
        body = self._stmt()
        return ast.While(condition=condition, body=body, line=while_tok.line)

    def _print_stmt(self, print_tok: Token) -> ast.Print | None:
        self._consume(TokenType.LPAREN, "EXPECTED_LPAREN")
        expr = self._expr()
        self._consume(TokenType.RPAREN, "EXPECTED_RPAREN")
        if not self._match(TokenType.SEMI):
            self._error("MISSING_SEMI", self._peek())
            return None
        return ast.Print(expression=expr, line=print_tok.line)

    def _block(self, lbrace: Token) -> ast.Block:
        statements: List[ast.Node] = []
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            stmt = self._decl_or_stmt()
            if stmt is not None:
                statements.append(stmt)
        self._consume(TokenType.RBRACE, "EXPECTED_RBRACE")
        return ast.Block(statements=statements, line=lbrace.line)

    # -------------- expressions --------------
    def _expr(self) -> ast.Node:
        return self._equality()

    def _equality(self) -> ast.Node:
        expr = self._comparison()
        while self._match(TokenType.EQ, TokenType.NEQ):
            op = self._previous()
            right = self._comparison()
            expr = ast.Binary(left=expr, operator=op.lexeme, right=right, line=op.line)
        return expr

    def _comparison(self) -> ast.Node:
        expr = self._term()
        while self._match(
            TokenType.LT,
            TokenType.GT,
            TokenType.LE,
            TokenType.GE,
        ):
            op = self._previous()
            right = self._term()
            expr = ast.Binary(left=expr, operator=op.lexeme, right=right, line=op.line)
        return expr

    def _term(self) -> ast.Node:
        expr = self._factor()
        while self._match(TokenType.PLUS, TokenType.MINUS):
            op = self._previous()
            right = self._factor()
            expr = ast.Binary(left=expr, operator=op.lexeme, right=right, line=op.line)
        return expr

    def _factor(self) -> ast.Node:
        expr = self._unary()
        while self._match(TokenType.STAR, TokenType.SLASH):
            op = self._previous()
            right = self._unary()
            expr = ast.Binary(left=expr, operator=op.lexeme, right=right, line=op.line)
        return expr

    def _unary(self) -> ast.Node:
        if self._match(TokenType.PLUS, TokenType.MINUS):
            op = self._previous()
            operand = self._unary()
            return ast.Unary(operator=op.lexeme, operand=operand, line=op.line)
        return self._primary()

    def _primary(self) -> ast.Node:
        tok = self._peek()
        if self._match(TokenType.NUM_INT):
            value = int(tok.lexeme)
            return ast.Literal(value=value, lit_type="int", line=tok.line)
        if self._match(TokenType.NUM_FLOAT):
            value = float(tok.lexeme)
            return ast.Literal(value=value, lit_type="float", line=tok.line)
        if self._match(TokenType.IDENT):
            return ast.Var(name=tok.lexeme, line=tok.line)
        if self._match(TokenType.LPAREN):
            expr = self._expr()
            self._consume(TokenType.RPAREN, "EXPECTED_RPAREN")
            return expr

        # unexpected token
        self._error("UNEXPECTED_TOKEN", tok)
        # return dummy literal to keep parsing
        return ast.Literal(value=0, lit_type="int", line=tok.line)

