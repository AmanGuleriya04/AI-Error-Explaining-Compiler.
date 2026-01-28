from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Union


@dataclass
class Node:
    line: int


@dataclass
class Program(Node):
    body: List[Node]


@dataclass
class VarDecl(Node):
    var_type: str  # "int" or "float"
    name: str
    init: Optional[Node]  # expression or None


@dataclass
class Assign(Node):
    name: str
    value: Node


@dataclass
class If(Node):
    condition: Node
    then_branch: Node
    else_branch: Optional[Node]


@dataclass
class While(Node):
    condition: Node
    body: Node


@dataclass
class Print(Node):
    expression: Node


@dataclass
class Block(Node):
    statements: List[Node]


@dataclass
class Binary(Node):
    left: Node
    operator: str
    right: Node


@dataclass
class Unary(Node):
    operator: str
    operand: Node


@dataclass
class Literal(Node):
    value: Union[int, float]
    lit_type: str  # "int" or "float"


@dataclass
class Var(Node):
    name: str

