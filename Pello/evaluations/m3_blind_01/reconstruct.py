"""UNEXECUTED fixed child entry point. No inference backend is permitted."""
import json
from pathlib import Path
import sys
from athis_autopilot.product_planning import ProductPlanningCore


class NoInference:
    def run(self, **kwargs):
        raise RuntimeError('Reconstruction must never submit inference')


if __name__ == '__main__':
    core = ProductPlanningCore(Path(sys.argv[1]), backend=NoInference())
    print(json.dumps(core.reconstruct_plan('m3-blind-01'), ensure_ascii=False))
