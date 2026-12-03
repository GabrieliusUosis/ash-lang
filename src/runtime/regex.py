from src.formatter import format_machine
from src.models import (
    ConcatNode,
    EPSILON,
    EpsilonNode,
    LiteralNode,
    OptionalNode,
    PlusNode,
    RegexNode,
    RegexSpec,
    StarNode,
    Transition,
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

    def to_nfa(self) -> NFA:
        if self._nfa is not None:
            return self._nfa

        states: list[str] = []
        transitions: list[Transition] = []

        def new_state() -> str:
            state = f"q{len(states)}"
            states.append(state)
            return state

        # Thompson's Construction: each fragment (start, end) has 0 incoming to start and 0 outgoing from end
        def build(node: RegexNode) -> tuple[str, str]:
            if isinstance(node, EpsilonNode):
                start, end = new_state(), new_state()
                transitions.append(Transition(start, EPSILON, end))
                return start, end

            if isinstance(node, LiteralNode):
                start, end = new_state(), new_state()
                transitions.append(Transition(start, node.symbol, end))
                return start, end

            if isinstance(node, ConcatNode):
                l_start, l_end = build(node.left)
                r_start, r_end = build(node.right)
                transitions.append(Transition(l_end, EPSILON, r_start))
                return l_start, r_end

            if isinstance(node, UnionNode):
                start, end = new_state(), new_state()
                l_start, l_end = build(node.left)
                r_start, r_end = build(node.right)
                transitions.extend([
                    Transition(start, EPSILON, l_start),
                    Transition(start, EPSILON, r_start),
                    Transition(l_end, EPSILON, end),
                    Transition(r_end, EPSILON, end),
                ])
                return start, end

            if isinstance(node, StarNode):
                start, end = new_state(), new_state()
                c_start, c_end = build(node.child)
                transitions.extend([
                    Transition(start, EPSILON, c_start),
                    Transition(start, EPSILON, end),
                    Transition(c_end, EPSILON, c_start),
                    Transition(c_end, EPSILON, end),
                ])
                return start, end

            if isinstance(node, PlusNode):
                start, end = new_state(), new_state()
                c_start, c_end = build(node.child)
                transitions.extend([
                    Transition(start, EPSILON, c_start),
                    Transition(c_end, EPSILON, c_start),
                    Transition(c_end, EPSILON, end),
                ])
                return start, end

            if isinstance(node, OptionalNode):
                start, end = new_state(), new_state()
                c_start, c_end = build(node.child)
                transitions.extend([
                    Transition(start, EPSILON, c_start),
                    Transition(start, EPSILON, end),
                    Transition(c_end, EPSILON, end),
                ])
                return start, end

            raise TypeError(f"Unsupported regex AST node: {type(node).__name__}")

        start_state, accept_state = build(self.ast)
        self._nfa = NFA(
            name=self.name,
            states=states,
            alphabet=self.alphabet,
            start=start_state,
            accept=[accept_state],
            transitions=transitions,
        )
        return self._nfa

    def simulate(self, word: str) -> bool:
        if any(symbol not in self._alphabet_set for symbol in word):
            return False
        return self.to_nfa().simulate(word)

    def trace(self, word: str) -> tuple[bool, list[tuple[set[str], str, set[str]]]]:
        nfa = self.to_nfa()
        current_states = nfa.epsilon_closure({nfa.start})
        path: list[tuple[set[str], str, set[str]]] = []

        for symbol in word:
            if symbol not in self._alphabet_set:
                return False, path
            next_states = nfa.step(current_states, symbol)
            if not next_states:
                return False, path

            path.append((current_states, symbol, next_states))
            current_states = next_states

        return bool(current_states & nfa.accept), path

    def to_ash(self) -> str:
        return format_machine(self)