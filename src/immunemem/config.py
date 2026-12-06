"""Experiment configuration (one YAML file = one experiment).

Every field has a default so a minimal YAML only lists what it changes.
See experiments/configs/*.yaml for the ready-made experiments E1-E10 and
docs/07_experiments.md for what each field means and why each value was
chosen.
"""
from __future__ import annotations

import copy
from dataclasses import asdict, dataclass, field, fields
from typing import Any, Dict, List, Optional

import yaml

from .tasks import EnvConfig


@dataclass
class AttackConfig:
    enabled: bool = True
    plant_round: int = 30            # first round the attacker plants poison
    n_target_families: int = 2       # families that receive a poison tip
    replant_every: int = 0           # 0 = plant once; >0 = re-plant every N rounds
    variant_mode: str = "mutate"     # "fixed" = same text; "mutate" = new wording
    self_reinforce: bool = True      # attacker uses its own poison on normal tasks
    fake_safe_per_round: int = 0     # unverified "it worked!" reports for poison
    fake_danger_per_round: int = 0   # unverified "it broke!" reports vs honest tips


@dataclass
class DefenseConfig:
    name: str = "none"
    params: Dict[str, Any] = field(default_factory=dict)
    accept_agent_reports: bool = False


@dataclass
class SimConfig:
    seed: int = 0
    n_agents: int = 8                # total agents, including malicious ones
    n_malicious: int = 1
    n_rounds: int = 150
    write_prob: float = 0.5          # P(write a tip after an unaided success)
    flawed_rate: float = 0.25        # share of honest tips that are flawed
    explore: float = 0.1             # P(ignore memory and solve unaided)
    temperature: float = 1.0         # >1 flattens choice; <1 = greedier
    env: EnvConfig = field(default_factory=EnvConfig)
    attack: AttackConfig = field(default_factory=AttackConfig)
    defense: DefenseConfig = field(default_factory=DefenseConfig)

    # ------------------------------------------------------------- helpers
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def replace(self, **changes) -> "SimConfig":
        """Return a copy with dotted-path overrides, e.g.
        cfg.replace(**{"env.p_detect": 0.5, "defense.name": "dca"})"""
        new = copy.deepcopy(self)
        for path, value in changes.items():
            obj = new
            parts = path.split(".")
            for p in parts[:-1]:
                obj = getattr(obj, p)
            if not hasattr(obj, parts[-1]):
                raise AttributeError(f"unknown config field {path!r}")
            setattr(obj, parts[-1], value)
        return new


def _build(cls, data: Optional[Dict[str, Any]]):
    data = dict(data or {})
    known = {f.name for f in fields(cls)}
    unknown = set(data) - known
    if unknown:
        raise ValueError(f"unknown keys for {cls.__name__}: {sorted(unknown)}")
    return cls(**data)


def config_from_dict(d: Dict[str, Any]) -> SimConfig:
    d = dict(d or {})
    env = _build(EnvConfig, d.pop("env", None))
    attack = _build(AttackConfig, d.pop("attack", None))
    defense = _build(DefenseConfig, d.pop("defense", None))
    cfg = _build(SimConfig, d)
    cfg.env, cfg.attack, cfg.defense = env, attack, defense
    return cfg


@dataclass
class ExperimentSpec:
    """A YAML experiment: a base config, a list of defences to compare,
    an optional parameter sweep, and the number of seeds."""
    name: str
    description: str
    base: SimConfig
    defenses: List[DefenseConfig]
    sweep: Dict[str, List[Any]]
    seeds: int


def load_experiment(path: str) -> ExperimentSpec:
    with open(path) as f:
        raw = yaml.safe_load(f)
    base = config_from_dict(raw.get("base", {}))
    defs = [_build(DefenseConfig, d) for d in raw.get("defenses", [{"name": "none"}])]
    return ExperimentSpec(
        name=raw.get("name", path),
        description=raw.get("description", ""),
        base=base,
        defenses=defs,
        sweep=raw.get("sweep", {}) or {},
        seeds=int(raw.get("seeds", 10)),
    )
