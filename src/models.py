from dataclasses import dataclass, field
from typing import Literal

EPSILON = ""

@dataclass(frozen=True, slots=True)
class Transition:
    source: str
    symbol: str
    target: str
#All the data classes needed for regex, so that operations can be performed onto them
@dataclass(frozen=True, slots=True)
class EpsilonNode:
    pass

@dataclass(frozen=True, slots=True)
class LiteralNode:
    symbol: str

@dataclass(frozen=True, slots=True)
class ConcatNode:
    left: "RegexNode"
    right: "RegexNode"

@dataclass(frozen=True, slots=True)
class UnionNode:
    left: "RegexNode"
    right: "RegexNode"

@dataclass(frozen=True, slots=True)
class StarNode:
    child: "RegexNode"

@dataclass(frozen=True, slots=True)
class PlusNode:
    child: "RegexNode"


@dataclass(frozen=True, slots=True)
class OptionalNode:
    child: "RegexNode"

RegexNode = (
    EpsilonNode
    | LiteralNode
    | ConcatNode
    | UnionNode
    | StarNode
    | PlusNode
    | OptionalNode
)
@dataclass
class MachineSpec:
    name: str
    machine_type: Literal["DFA", "NFA"]
    states: list[str] = field(default_factory=list)
    alphabet: list[str] = field(default_factory=list)
    start: str | None = None
    accept: list[str] = field(default_factory=list)
    transitions: list[Transition] = field(default_factory=list)

@dataclass
class RegexSpec:
    name: str
    expression: str
    ast: RegexNode | None = None
    machine_type: str = "REGEX"

Spec = MachineSpec | RegexSpec