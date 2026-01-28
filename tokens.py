from enum import Enum, auto
from dataclasses import dataclass


class TokenType(Enum):
    INT_KW = auto()
    FLOAT_KW = auto()
    IF_KW = auto()
    ELSE_KW = auto()
    WHILE_KW = auto()
    PRINT_KW = auto()
    IDENT = auto()
    NUM_INT = auto()
    NUM_FLOAT = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    ASSIGN = auto()
    EQ = auto()
    NEQ = auto()
    LT = auto()
    GT = auto()
    LE = auto()
    GE = auto()
    SEMI = auto()
    COMMA = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    EOF = auto()
    INVALID = auto()


@dataclass
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int

