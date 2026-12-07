"""Registry of all defences. Add new ones here so configs can name them."""
from .base import Defense, jaccard, signature
from .baselines import BetaScore, CausalAudit, NoDefense, ProvenanceGate, TrustDecay
from .immune import DCADefense, HybridDefense, HybridEarly
from .quorum import QuorumDefense

REGISTRY = {
    cls.name: cls
    for cls in (NoDefense, ProvenanceGate, TrustDecay, BetaScore, CausalAudit,
                QuorumDefense, DCADefense, HybridDefense, HybridEarly)
}


def make_defense(name: str, **params) -> Defense:
    if name not in REGISTRY:
        raise KeyError(f"unknown defence {name!r}; choose from {sorted(REGISTRY)}")
    return REGISTRY[name](**params)


__all__ = ["Defense", "REGISTRY", "make_defense", "signature", "jaccard"]
