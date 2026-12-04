from __future__ import annotations

import json
from pathlib import Path
from string import Template
from typing import Any

_TEMPLATE_DIR = Path(__file__).parent / "templates"


def _read_prompt(name: str) -> str:
    return (_TEMPLATE_DIR / name).read_text(encoding="utf-8").strip()


def build_year_event_messages(
    year: int,
    context: list[dict[str, Any]],
    has_historical_records: bool,
) -> list[dict[str, str]]:
    is_historical = has_historical_records
    mode_name = "year_event_historical_mode.txt" if is_historical else "year_event_fictional_mode.txt"
    task_name = "year_event_historical_task.txt" if is_historical else "year_event_fictional_task.txt"
    system_prompt = Template(_read_prompt("year_event_system.txt")).substitute(
        year=year,
        mode=_read_prompt(mode_name),
    )
    task = _read_prompt(task_name)
    user_prompt = Template(_read_prompt("year_event_user.txt")).substitute(
        year=year,
        reference_records=json.dumps(context, ensure_ascii=False),
        task=json.dumps(task, ensure_ascii=False),
    )
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
