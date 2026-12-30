from .models import Persona

DEFAULTS = [
    Persona(
        name="Older Beginner",
        age_range="60+ (scenario only)",
        literacy="New to this interface",
        goals="Find the requested information",
        constraints="Check each transition",
        strategy="careful",
        assumptions="Pause to read before each action. This is an explicit scenario choice unrelated to age.",
    ),
    Persona(
        name="Digital Native",
        literacy="Familiar with web navigation",
        goals="Follow a known sequence",
        strategy="direct",
        assumptions="Follow the supplied steps without added inspection.",
    ),
    Persona(
        name="Time-Constrained User",
        constraints="Limited time",
        goals="Complete the goal quickly",
        strategy="quick",
        assumptions="Use half the time allowance and stop on a missing control.",
    ),
    Persona(
        name="Accessibility-Oriented User",
        accessibility="Keyboard focus check",
        goals="Review focus and accessible names",
        strategy="keyboard",
        assumptions="Probe the first Tab stop. Scripted clicks remain pointer actions.",
    ),
    Persona(
        name="Domain Expert",
        knowledge="Familiar with the subject",
        goals="Inspect available controls first",
        strategy="inspect",
        assumptions="Take a separate DOM observation before progressing.",
    ),
]


for profile, values in zip(
    DEFAULTS,
    [
        ("Plain labels", "Step by step", "New", "Low"),
        ("Familiar shortcuts", "Direct", "Frequent", "Normal"),
        ("Shortest path", "Direct", "Regular", "High"),
        ("Accessible names", "Keyboard", "Regular", "Normal"),
        ("Precise terminology", "Inspect details", "Advanced", "Normal"),
    ],
):
    profile.exploration, profile.interaction, profile.familiarity, profile.pressure = values
    profile.reading = {
        "inspect": "Read supporting detail",
        "quick": "Skim headings",
        "keyboard": "Check accessible labels",
        "careful": "Read each transition",
    }.get(profile.strategy, "Scan familiar labels")
    profile.tolerance = "Stop on error" if profile.strategy == "quick" else "Reassess once"
    profile.decision = profile.exploration
    profile.motivation = profile.goals
    profile.attention = profile.constraints or "Single goal"


def seed(store):
    defaults = {p.name: p for p in DEFAULTS}
    for old in store.all("persona"):
        if "reading" not in old:
            store.put(
                "persona",
                {**defaults.get(old["name"], Persona(name=old["name"])).model_dump(), **old},
            )
    if not store.all("meta"):
        for p in reversed(DEFAULTS):
            store.put("persona", p.model_dump())
        store.put("meta", {"id": "initial", "seeded": True})


def routes(app):
    @app.get("/api/personas")
    async def all_personas():
        return app.state.store.all("persona")

    @app.post("/api/personas", status_code=201)
    async def create(data: Persona):
        return app.state.store.put("persona", data.model_dump())

    @app.put("/api/personas/{id}")
    async def update(id: str, data: Persona):
        old = app.state.store.get("persona", id)
        return app.state.store.put("persona", {**old, **data.model_dump(exclude_unset=True)})

    @app.post("/api/personas/{id}/copy")
    async def copy(id: str):
        old = app.state.store.get("persona", id)
        payload = {k: old[k] for k in Persona.model_fields}
        payload["name"] = old["name"][:110] + " copy"
        return app.state.store.put("persona", payload)

    @app.delete("/api/personas/{id}")
    async def remove(id: str):
        app.state.store.remove("persona", id)
        return {"removed": True}
