from src.formatter import format_machine
from src.models import EPSILON, MachineSpec, Transition

class REGEX:
    def __init__(self, name: str, pattern: str, alphabet: list[str] | None = None):
        self.name = name
        self.pattern = pattern
        self.alphabet = alphabet if alphabet is not None else self._infer_alphabet(pattern)

    #work in progress