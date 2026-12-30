# PersonaLab V2

```mermaid
flowchart TD
  Public[GitHub Pages] --> Sandbox[In-memory simulated demo]
  UI[React research workspace] --> API[FastAPI loopback]
  API --> DB[(SQLite snapshots)]
  API --> Queue[Bounded queue]
  Queue --> Agent[Guided Agent or Explorer]
  Agent --> Planner[Rules or validated model index]
  Planner --> Agent
  Agent --> Browser[Isolated Chromium]
  Browser --> Gate[Origin and DNS checked GET transport]
  Agent --> Local[Local evidence]
  Local --> Report[Evaluation and batch exports]
  DB --> Report
```

The static site has no connection to run APIs. The workstation uses a single server process, SQLite JSON documents and a semaphore shared by independent browser sessions. Restart marks unfinished jobs interrupted. A single batch groups personas and repeats.

The guided agent consumes a supplied list. Explorer derives a bounded menu from visible elements and tracks previous choices. The planner can return only an index and enumerated basis plus optional structured comments. Element handles and destination checks remain inside browser code. A model response cannot verify success. Explicit browser conditions end a test. Unscored journeys require human review.

Queue limits, model counters, session controls and daily UTC budgets live in lab/queue.py. Credentials supplied through Settings are memory-only. API errors, evidence files and deployment rules are described in SECURITY.md. See LIMITATIONS.md for evaluation boundaries.
