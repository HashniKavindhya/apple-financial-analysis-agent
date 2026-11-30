from typing import TypedDict


class AgentState(TypedDict, total=False):

    question: str
    task_type: str
    category: str
    years: list[int]

    evidence: list
    financial_data: dict
    calculation: dict
    report: str

    next_action: str
    steps_done: list[str]