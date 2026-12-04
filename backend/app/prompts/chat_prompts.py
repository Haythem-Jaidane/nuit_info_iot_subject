from __future__ import annotations

import calendar
from pathlib import Path
from typing import Any

from ..models import ChatRequest, Person

_TEMPLATE_DIR = Path(__file__).parent / "templates"
_PERSONAL_SYSTEM_TEMPLATE = (_TEMPLATE_DIR / "chat_personal_system.txt").read_text(encoding="utf-8").strip()
_TIMELINE_SYSTEM_TEMPLATE = (_TEMPLATE_DIR / "chat_timeline_system.txt").read_text(encoding="utf-8").strip()
_SIM_DATE_TEMPLATE = (_TEMPLATE_DIR / "chat_sim_date.txt").read_text(encoding="utf-8").strip()
_IMPOSTOR_INSTRUCTIONS = (_TEMPLATE_DIR / "chat_impostor_instructions.txt").read_text(encoding="utf-8").strip()


def build_chat_messages(
    request: ChatRequest,
    *,
    person: Person | None,
    subject_context: str,
    knowledge_context: str,
    context: str,
    year_policy: str,
    is_impostor: bool = False,
) -> list[dict[str, str]]:
    from langchain_core.messages import AIMessage, HumanMessage
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

    sim_date = _format_sim_date(request.year, request.month)
    sim_date_line = f"{_SIM_DATE_TEMPLATE.format(sim_date=sim_date)}\n\n" if sim_date else ""

    if person is not None:
        system_template = _PERSONAL_SYSTEM_TEMPLATE
        template_vars: dict[str, Any] = {
            "person_name": person.name,
            "call_sign": person.call_sign,
            "person_role": person.role,
            "person_origin": person.origin,
            "sim_date_block": sim_date_line,
            "imposter_instructions": _IMPOSTOR_INSTRUCTIONS if is_impostor else "",
            "year_policy": year_policy,
            "subject_context": subject_context,
            "knowledge_context": knowledge_context or "(no matching records)",
            "context": context or "(none)",
            "question": request.message,
        }
    else:
        system_template = _TIMELINE_SYSTEM_TEMPLATE
        template_vars = {
            "sim_date_block": sim_date_line,
            "year_policy": year_policy,
            "knowledge_context": knowledge_context or "(no matching records)",
            "context": context or "(none)",
            "question": request.message,
        }

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_template),
            MessagesPlaceholder("history"),
            ("human", "{question}"),
        ]
    )
    history = [
        HumanMessage(content=message.content)
        if message.role == "user"
        else AIMessage(content=message.content)
        for message in request.history
    ]
    prompt_messages = prompt.format_messages(history=history, **template_vars)
    return [
        {
            "role": {"system": "system", "human": "user", "ai": "assistant"}[message.type],
            "content": message.content,
        }
        for message in prompt_messages
    ]


def _format_sim_date(year: int | None, month: int | None) -> str:
    if year is None:
        return ""
    if month is None:
        return str(year)
    return f"{year:04d}-{month:02d} ({calendar.month_name[month]} {year})"
