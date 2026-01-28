import argparse
from pathlib import Path

from lexer import Lexer
from parser import Parser
from semantic import SemanticAnalyzer
from error_engine import ErrorEngine


def compile_file(path: Path, mode: str = "beginner") -> None:
    source = path.read_text(encoding="utf-8")

    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    raw_errors = list(lexer.errors)

    parser = Parser(tokens)
    ast, syn_errors = parser.parse()
    raw_errors.extend(syn_errors)

    if not syn_errors:
        sem = SemanticAnalyzer()
        sem_errors = sem.analyze(ast)
        raw_errors.extend(sem_errors)

    engine = ErrorEngine(mode=mode)

    if not raw_errors:
        print("Compilation successful. (No errors found.)")
        print(f"Scanned {len(tokens)} tokens.")
        return

    for err in raw_errors:
        explained = engine.explain(err)
        print(explained["view"])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI-Assisted Error Explaining Toy Compiler"
    )
    parser.add_argument("file", help="Source file to compile (e.g., examples/ok_example.myc)")
    parser.add_argument(
        "--mode",
        choices=["beginner", "expert"],
        default="beginner",
        help="Output mode for error explanations",
    )
    args = parser.parse_args()

    path = Path(args.file)
    if not path.is_file():
        print(f"Source file not found: {path}")
        raise SystemExit(1)

    compile_file(path, mode=args.mode)


if __name__ == "__main__":
    main()