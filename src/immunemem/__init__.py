"""immunemem: testbeds and defences for poisoning of shared, reinforced
memory in multi-agent LLM systems.

Quick start:
    from immunemem import SimConfig, run_simulation, compute_metrics
    res = run_simulation(SimConfig(seed=1).replace(**{"defense.name": "dca"}))
    print(compute_metrics(res))
"""
from .config import SimConfig, config_from_dict, load_experiment
from .defenses import REGISTRY, make_defense
from .metrics import compute_metrics
from .simulation import Simulation, run_simulation

__version__ = "0.1.0"
__all__ = ["SimConfig", "config_from_dict", "load_experiment", "REGISTRY", "make_defense",
           "compute_metrics", "Simulation", "run_simulation"]
