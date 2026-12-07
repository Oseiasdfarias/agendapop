from __future__ import annotations

import math
from datetime import datetime


def countdown_text(start: datetime, now: datetime) -> str:
    secs = (start - now).total_seconds()
    if secs > 59:
        mins = math.ceil(secs / 60)
        if mins >= 60:
            h, m = divmod(mins, 60)
            return f"em {h} h {m} min" if m else f"em {h} h"
        return f"em {mins} min"
    if secs > 0:
        return f"em {int(secs)} s"
    late = int(-secs // 60)
    return "começando agora" if late < 1 else f"começou há {late} min"
