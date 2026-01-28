from __future__ import annotations

from typing import Dict, List, Optional

import ast_nodes as ast


class SemanticAnalyzer:
    def __init__(self) -> None:
        self.scopes: List[Dict[str, str]] = [dict()]  # stack of {name: type}
        self.errors: List[dict] = []

    # public API
    def analyze(self, program: ast.Program) -> List[dict]:
        self._visit(program)
        return self.errors

    # -------------- scope helpers --------------
    def _begin_scope(self) -> None:
        self.scopes.append({})

    def _end_scope(self) -> None:
        self.scopes.pop()

    def _declare(self, name: str, var_type: str, line: int) -> None:
        current = self.scopes[-1]
        if name in current:
            self.errors.append(
                {
                    "phase": "sem",
                    "code": "REDECLARATION",
                    "line": line,
                    "column": 0,
                    "context": {"name": name},
                }
            )
        else:
            current[name] = var_type

    def _resolve(self, name: str, line: int) -> Optional[str]:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        self.errors.append(
            {
                "phase": "sem",
                "code": "UNDECLARED_VAR",
                "line": line,
                "column": 0,
                "context": {"name": name},
            }
        )
        return None

    # -------------- visiting --------------
    def _visit(self, node: ast.Node) -> Optional[str]:
        if isinstance(node, ast.Program):
            for stmt in node.body:
                self._visit(stmt)
        elif isinstance(node, ast.VarDecl):
            self._declare(node.name, node.var_type, node.line)
            if node.init is not None:
                init_type = self._visit(node.init)
                if init_type is not None and init_type != node.var_type:
                    self._type_mismatch(node.line, node.var_type, init_type)
        elif isinstance(node, ast.Assign):
            var_type = self._resolve(node.name, node.line)
            value_type = self._visit(node.value)
            if var_type is not None and value_type is not None and var_type != value_type:
                self._type_mismatch(node.line, var_type, value_type)
        elif isinstance(node, ast.If):
            self._visit(node.condition)
            if node.then_branch is not None:
                self._visit(node.then_branch)
            if node.else_branch is not None:
                self._visit(node.else_branch)
        elif isinstance(node, ast.While):
            self._visit(node.condition)
            self._visit(node.body)
        elif isinstance(node, ast.Print):
            self._visit(node.expression)
        elif isinstance(node, ast.Block):
            self._begin_scope()
            for stmt in node.statements:
                self._visit(stmt)
            self._end_scope()
        elif isinstance(node, ast.Binary):
            left = self._visit(node.left)
            right = self._visit(node.right)
            # simple numeric promotion: if any side is float -> float
            if left == "float" or right == "float":
                return "float"
            return "int"
        elif isinstance(node, ast.Unary):
            return self._visit(node.operand)
        elif isinstance(node, ast.Literal):
            return node.lit_type
        elif isinstance(node, ast.Var):
            return self._resolve(node.name, node.line)
        return None

    def _type_mismatch(self, line: int, lhs_type: str, rhs_type: str) -> None:
        self.errors.append(
            {
                "phase": "sem",
                "code": "TYPE_MISMATCH",
                "line": line,
                "column": 0,
                "context": {"lhs_type": lhs_type, "rhs_type": rhs_type},
            }
        )

