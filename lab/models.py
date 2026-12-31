from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=600)]
URL = Annotated[str, StringConstraints(min_length=8, max_length=1024)]
Mode = Literal["DETERMINISTIC", "LOCAL_AI", "EXTERNAL_AI"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Project(Input):
    name: Name
    url: URL


class Persona(Input):
    name: Name
    age_range: Note = ""
    literacy: Note = ""
    goals: Note = ""
    constraints: Note = ""
    accessibility: Note = ""
    knowledge: Note = ""
    language: Name = "en-US"
    strategy: Literal["direct", "careful", "keyboard", "quick", "inspect"] = "direct"
    assumptions: Note = ""
    attention: Note = "Single goal"
    pressure: Note = "Normal"
    risk: Note = "Low"
    exploration: Note = "Goal oriented"
    interaction: Note = "Pointer"
    familiarity: Note = "Unspecified"
    reading: Note = "Scan before acting"
    tolerance: Note = "Reassess once"
    decision: Note = "Prefer clear labels"
    motivation: Note = "Complete the objective"


class Action(Input):
    kind: Literal["click", "fill", "scroll", "key", "wait", "check", "inspect"]
    target: Note = ""
    value: Literal[
        "",
        "PersonaLab Test",
        "Atlas",
        "demo@example.invalid",
        "Tab",
        "Escape",
        "ArrowDown",
        "ArrowUp",
    ] = ""


class Condition(Input):
    kind: Literal["text", "path", "visible", "title"]
    value: Name


class Criterion(Input):
    kind: Literal["text", "path", "visible", "title", "hash", "region", "action", "changed"]
    value: Name


class Task(Input):
    intent: Literal["auto", "navigation", "information", "compare", "search"] = "auto"
    entity: Note = ""
    requirements: list[Criterion] = Field(default_factory=list, max_length=8)
    project_id: Name
    title: Name
    description: Note = ""
    url: URL
    allowed_domain: Name
    start: Condition | None = None
    milestone: Condition | None = None
    allowed_actions: list[
        Literal[
            "click",
            "navigate",
            "scroll",
            "select",
            "fill",
            "wait",
            "key",
            "back",
            "inspect",
            "check",
            "finish",
            "blocker",
        ]
    ] = Field(
        default_factory=lambda: "click navigate scroll select fill wait key back inspect check finish blocker".split(),
        min_length=1,
        max_length=12,
    )
    exploration: Literal["guided", "autonomous"] = "guided"
    viewport: Literal["1280x800", "390x844", "1440x900"] = "1280x800"
    language: Literal["en", "zh-CN", "zh-TW"] = "en"
    success: Condition | None = None
    failure: Condition | None = None
    expected: Note = ""
    steps: list[Action] = Field(default_factory=list, max_length=24)
    test_data: bool = False
    max_steps: int = Field(12, ge=1, le=30)
    duration: int = Field(45, ge=2, le=180)

    @model_validator(mode="after")
    def limits(self):
        if self.exploration == "guided" and not self.success:
            raise ValueError("Guided tests require an observable success condition")
        if self.exploration == "autonomous" and (self.steps or not self.description):
            raise ValueError("Supply a goal without a script")
        for action in self.steps:
            if action.kind == "fill" and (
                not self.test_data
                or action.value not in {"Atlas", "PersonaLab Test", "demo@example.invalid"}
            ):
                raise ValueError("Authorize fictional data before using fill")
            if action.kind in {"click", "check", "fill", "wait"} and not action.target:
                raise ValueError("A target is required")
            if action.kind == "key" and action.value not in {
                "Tab",
                "Escape",
                "ArrowUp",
                "ArrowDown",
            }:
                raise ValueError("Select a safe navigation key")
        if len(self.steps) + 1 > self.max_steps:
            raise ValueError("Step limit must include the initial visit")
        return self


class Launch(Input):
    authorized_calls: int = Field(0, ge=0, le=600)
    observation: Literal["text", "vision"] = "text"
    vision_consent: bool = False
    task_id: Name
    persona_ids: list[Name] = Field(min_length=1, max_length=5)
    mode: Mode = "DETERMINISTIC"
    repeats: int = Field(1, ge=1, le=5)
    screenshots: bool = True
    trace: bool = False
    explain: bool = False
    transmit: bool = False
    calls: int = Field(6, ge=1, le=24)
