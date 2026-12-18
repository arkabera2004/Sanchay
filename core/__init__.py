"""Thin core shim — see docs/sanchay/CORE_SHIM.md.

Offers only what accelerators/sanchay needs from the real wayam_core:
the @step decorator, Workflow, a per-run Ctx (log/needs_you/audit/llm),
an inbox of paused runs, and the /runs + /audit + /audit/verify endpoints.
Swap this package for the real wayam_core without changing accelerator code.
"""

from core.workflow import Ctx, Workflow, step

__all__ = ["Ctx", "Workflow", "step"]
