from src.formatter import format_machine
from src.models import (
    ConcatNode,
    EpsilonNode,
    LiteralNode,
    OptionalNode,
    PlusNode,
    RegexNode,
    RegexSpec,
    StarNode,
    UnionNode,
)
from src.runtime.nfa import NFA

class REGEX:

    def __init__(self, name: str, expression: str, ast: RegexNode, alphabet: list[str] | None = None):
        if ast is None:
            raise ValueError(f"REGEX '{name}' requires a parsed AST.")

        self.name = name
        self.machine_type = "REGEX"
        self.expression = expression
        self.ast = ast

        inferred = self._collect_alphabet(ast)
        if alphabet is None:
            self.alphabet = inferred
        else:
            unique_alpha = list(dict.fromkeys(alphabet))
            for symbol in unique_alpha:
                if len(symbol) != 1:
                    raise ValueError(f"Alphabet symbol '{symbol}' must be a single character.")
            missing = [s for s in inferred if s not in unique_alpha]
            if missing:
                raise ValueError(f"Regex symbol '{missing[0]}' is not in the provided alphabet.")
            self.alphabet = unique_alpha

        self._alphabet_set = set(self.alphabet)
        self._nfa: NFA | None = None

    @staticmethod
    def _collect_alphabet(node: RegexNode) -> list[str]:
        symbols: list[str] = []
        seen: set[str] = set()

        def walk(curr: RegexNode):
            if isinstance(curr, LiteralNode):
                if curr.symbol not in seen:
                    seen.add(curr.symbol)
                    symbols.append(curr.symbol)
            elif isinstance(curr, EpsilonNode):
                return
            elif isinstance(curr, (ConcatNode, UnionNode)):
                walk(curr.left)
                walk(curr.right)
            elif isinstance(curr, (StarNode, PlusNode, OptionalNode)):
                walk(curr.child)
            else:
                raise TypeError(f"Unsupported regex AST node: {type(curr).__name__}")

        walk(node)
        return symbols

    @classmethod
    def from_spec(cls, spec: RegexSpec):
        if spec.ast is None:
            raise ValueError(f"RegexSpec '{spec.name}' has no parsed AST.")
        return cls(name=spec.name, expression=spec.expression, ast=spec.ast)

    def to_ash(self) -> str:
        return format_machine(self)