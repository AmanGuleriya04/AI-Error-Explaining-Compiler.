class ErrorEngine:
    def __init__(self, mode: str = "beginner"):
        self.mode = mode

    def explain(self, raw_error: dict) -> dict:
        code = raw_error.get("code", "UNKNOWN")
        line = raw_error.get("line", 0)
        context = raw_error.get("context", {}) or {}

        base = {
            "line": line,
            "severity": "Critical",
            "code": code,
        }

        if code == "MISSING_SEMI":
            what = "Missing semicolon at the end of a statement."
            why = (
                "Every statement in this language must end with a ';'. "
                "The compiler reached the next token but did not find a semicolon."
            )
            fix = "Add a ';' at the end of the statement on this line."
        elif code == "UNDECLARED_VAR":
            name = context.get("name", "<unknown>")
            what = f"Variable '{name}' is used before it is declared."
            why = (
                "You must declare a variable with its type (for example, 'int x;') "
                "before you can use it in expressions or assignments."
            )
            fix = (
                f"Declare the variable '{name}' with an appropriate type before this line, "
                "or correct the name if it is misspelled."
            )
        elif code == "TYPE_MISMATCH":
            lhs = context.get("lhs_type", "?")
            rhs = context.get("rhs_type", "?")
            what = "Type mismatch in assignment or expression."
            why = (
                f"The left side has type '{lhs}' but the right side has type '{rhs}', "
                "which are not compatible in this language."
            )
            fix = "Change the variable type or convert the value so both sides have compatible types."
        elif code == "INVALID_CHAR":
            ch = context.get("char", "?")
            what = f"Invalid character '{ch}' in the source code."
            why = (
                "This character is not part of the language syntax, so the lexer "
                "does not know how to interpret it."
            )
            fix = "Remove this character or replace it with a valid symbol or identifier."
        else:
            what = raw_error.get("message", "Unknown error.")
            why = "The compiler detected an error it cannot classify in detail."
            fix = "Check the syntax and types near this line."

        if self.mode == "beginner":
            view = (
                f"Line {line} [{base['severity']}]\n"
                f"What happened: {what}\n"
                f"Why it happened: {why}\n"
                f"How to fix: {fix}\n"
            )
        else:
            view = f"line {line}: error ({code}): {what}"

        base.update(
            {
                "what": what,
                "why": why,
                "how_to_fix": fix,
                "view": view,
            }
        )
        return base

