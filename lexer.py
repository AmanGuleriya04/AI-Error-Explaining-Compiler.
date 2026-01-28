from tokens import Token, TokenType


KEYWORDS = {
    "int": TokenType.INT_KW,
    "float": TokenType.FLOAT_KW,
    "if": TokenType.IF_KW,
    "else": TokenType.ELSE_KW,
    "while": TokenType.WHILE_KW,
    "print": TokenType.PRINT_KW,
}


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.start = 0
        self.current = 0
        self.line = 1
        self.col = 1
        self.errors = []

    def scan_tokens(self):
        tokens = []
        while not self._is_at_end():
            self.start = self.current
            token = self._scan_token()
            if token:
                tokens.append(token)
        tokens.append(Token(TokenType.EOF, "", self.line, self.col))
        return tokens

    def _is_at_end(self):
        return self.current >= len(self.source)

    def _advance(self):
        ch = self.source[self.current]
        self.current += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _peek(self):
        if self._is_at_end():
            return "\0"
        return self.source[self.current]

    def _match(self, expected):
        if self._is_at_end() or self.source[self.current] != expected:
            return False
        self.current += 1
        self.col += 1
        return True

    def _scan_token(self):
        c = self._advance()

        # skip whitespace
        if c in " \r\t":
            return None

        if c == "\n":
            return None

        # comments
        if c == "/" and self._peek() == "/":
            while self._peek() != "\n" and not self._is_at_end():
                self._advance()
            return None

        # single/double char tokens
        if c == "+":
            return self._make(TokenType.PLUS)
        if c == "-":
            return self._make(TokenType.MINUS)
        if c == "*":
            return self._make(TokenType.STAR)
        if c == "/":
            return self._make(TokenType.SLASH)
        if c == ";":
            return self._make(TokenType.SEMI)
        if c == ",":
            return self._make(TokenType.COMMA)
        if c == "(":
            return self._make(TokenType.LPAREN)
        if c == ")":
            return self._make(TokenType.RPAREN)
        if c == "{":
            return self._make(TokenType.LBRACE)
        if c == "}":
            return self._make(TokenType.RBRACE)
        if c == "=":
            return self._make(TokenType.EQ if self._match("=") else TokenType.ASSIGN)
        if c == "!":
            if self._match("="):
                return self._make(TokenType.NEQ)
        if c == "<":
            return self._make(TokenType.LE if self._match("=") else TokenType.LT)
        if c == ">":
            return self._make(TokenType.GE if self._match("=") else TokenType.GT)

        # number
        if c.isdigit():
            return self._number()

        # identifier / keyword
        if c.isalpha() or c == "_":
            return self._identifier()

        # invalid char
        self.errors.append(
            {
                "phase": "lex",
                "code": "INVALID_CHAR",
                "line": self.line,
                "column": self.col,
                "context": {"char": c},
            }
        )
        return Token(TokenType.INVALID, c, self.line, self.col)

    def _make(self, ttype):
        text = self.source[self.start:self.current]
        return Token(ttype, text, self.line, self.col)

    def _number(self):
        has_dot = False
        while self._peek().isdigit() or (self._peek() == "." and not has_dot):
            if self._peek() == ".":
                has_dot = True
            self._advance()
        text = self.source[self.start:self.current]
        ttype = TokenType.NUM_FLOAT if has_dot else TokenType.NUM_INT
        return Token(ttype, text, self.line, self.col)

    def _identifier(self):
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()
        text = self.source[self.start:self.current]
        ttype = KEYWORDS.get(text, TokenType.IDENT)
        return Token(ttype, text, self.line, self.col)

