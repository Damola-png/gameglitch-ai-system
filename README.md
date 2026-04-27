# 🎮 Game Glitch Investigator — AI-Powered Number Guessing System

## 🎤 5-7 Minute Presentation Plan

Use this order to stay inside 5-7 minutes while covering all required rubric items.

1. **Problem and Base Project (45-60s)**
   - Original project: `ai110-module1show-gameglitchinvestigator-starter`.
   - Original goal: a Streamlit number-guessing game with multiple difficulty modes.
   - Original issues: broken hints, unstable state, and unreliable behavior.

2. **What I Added (60-90s)**
   - Substantial AI feature: an integrated agentic workflow in `ai_agent.py`.
   - The agent plans guesses with bounded binary search, observes outcomes, and updates bounds each step.
   - Added confidence scoring and structured logs for transparent reasoning.

3. **Architecture and Data Flow (45-60s)**
   - Walk through the architecture diagram and component responsibilities.
   - Explain input → logic/agent → output flow and where human evaluation occurs.

4. **Live Demo (2-3 min)**
   - Run end-to-end system in Streamlit.
   - Show at least 2-3 inputs (manual guesses + AI auto-solve path).
   - Show clear outputs for each case.
   - Show AI behavior (planning trace + confidence changes).
   - Show reliability behavior (Run Reliability Check and/or `python evaluate.py`).

5. **Reliability Results + Reflection (60-90s)**
   - Mention `44/44` evaluation checks and `100%` simulation win rate.
   - Share one helpful AI suggestion and one flawed AI suggestion.
   - Conclude with limitations and a future improvement.

---

## 🎥 Loom Video Walkthrough (Required)

**Loom link:** [Watch the walkthrough](https://www.loom.com/share/49e3948074ce4bf488f444caaeabaefc)

### Recording Checklist (for accurate grading)

- ✅ End-to-end system run with 2-3 inputs
- ✅ AI feature behavior shown clearly (agent planning + trace)
- ✅ Reliability/guardrail or evaluation behavior shown
- ✅ Clear outputs visible for each case

### Suggested Loom Flow (2-4 minutes)

1. Start app and immediately show the active game screen.
2. Do 2 manual guesses to show normal user workflow and hints.
3. Trigger AI auto-solve and point out intermediate planning steps/confidence.
4. Run Reliability Check in the app.
5. Run `python evaluate.py` in terminal and show summary output.

Note: Video does not need setup/installation steps or file structure tour.

---

## 🌐 Portfolio Artifact

**GitHub repository:** `[ADD GITHUB REPO LINK HERE]`

**What this project says about me as an AI engineer:**

This project shows that I can turn AI-generated code into a reliable production-style system by combining debugging discipline, modular design, and measurable evaluation. I did not treat AI outputs as automatically correct; I validated behavior with tests, simulations, and a reproducible harness before accepting changes. I can design transparent AI workflows that expose intermediate reasoning, confidence signals, and guardrails rather than black-box outputs. Most importantly, I can communicate technical decisions clearly through architecture, documentation, and demonstration so others can trust and reproduce the system.

## 📌 Project Summary

This project extends **ai110-module1show-gameglitchinvestigator-starter**, the Module 1 starter project. The original was an intentionally broken Streamlit number-guessing game where hints were backwards, the secret number changed on every click, and the New Game button did nothing after a game ended. The goal was to find and fix those bugs, refactor the logic into testable modules, and document the process.

This final version goes further by adding a full **agentic AI workflow**: a binary-search agent (`ai_agent.py`) that can autonomously play the game step-by-step, plan its next guess using bounded binary search, update its own state based on feedback, log every decision, and simulate 100+ games to prove its reliability — all integrated directly into the Streamlit app.

---

## 🛠️ Setup

1. Clone or download this repository.
2. Create a virtual environment (recommended):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # Mac/Linux
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app:
   ```bash
   python -m streamlit run app.py
   ```
5. Run the tests:
   ```bash
   pytest tests/ -v
   ```

---

## 🧩 Design and Architecture

This project has four main components working together:

| File | Role |
|---|---|
| `app.py` | Streamlit UI, session state, button handlers |
| `logic_utils.py` | Game rules: range selection, input parsing, guess checking, scoring |
| `ai_agent.py` | Agentic planner: binary search, feedback loop, simulation, structured logging |
| `tests/` | Automated pytest checks for game logic and AI reliability |

```mermaid
flowchart TD
   A[Human Player or AI Agent] --> B[Streamlit App app.py]
   B --> C[Game Logic logic_utils.py]
   C --> D[Outcome: hint, win/loss, score]
   D --> B
   B --> E[AI Agent ai_agent.py]
   E --> F[Plan guess -> act -> observe outcome -> update bounds]
   F --> B
   E --> G[Logging: ai_agent.log]
   H[Pytest Reliability Tests] --> C
   H --> E
   I[Human reviews UI and AI trace] --> B
```

### Data Flow

1. A human player enters a guess, or the AI agent picks one using binary search.
2. `app.py` passes that guess to `logic_utils.check_guess()`.
3. The game logic returns `Too High`, `Too Low`, or `Win`.
4. The app updates score, attempt count, and session state.
5. If the AI is active, `ai_agent.apply_feedback()` narrows the search bounds and plans the next step.
6. Every AI decision is written to `ai_agent.log`. Tests and the in-app AI trace allow human review.

### Design Decisions

- **Binary search for the agent** — guarantees a solve within ⌈log₂(range)⌉ + 2 steps, making reliability easy to prove mathematically and through simulation.
- **Logic separated from UI** — `logic_utils.py` holds all game rules so they can be unit tested independently of Streamlit, which cannot be cleanly imported in a test environment.
- **Stateless agent functions** — `initialize_agent`, `plan_next_guess`, and `apply_feedback` each take state as input and return a new state, making them pure and predictable.
- **Simulation built into the app** — the "Run Reliability Check" button runs 100 deterministic games with a fixed seed so anyone can reproduce the exact same metrics instantly.
- **Trade-off**: The agent always binary-searches from the full range on each new game. It does not learn across games (no memory between rounds), which keeps it simple and auditable but means it cannot improve from past play history.

---

## 💬 Sample Interactions

### 1. Human player wins on Easy mode
```
Secret: 14  |  Range: 1–20  |  Attempts allowed: 6

Guess: 10  →  📈 Go HIGHER!
Guess: 15  →  📉 Go LOWER!
Guess: 12  →  📈 Go HIGHER!
Guess: 14  →  🎉 Correct!   Final score: 60
```

### 2. AI Agent solves Normal mode step-by-step
```
AI Agent: Solve One Step  (secret = 73, range 1–100)

Step 1: Planned range [1, 100],   midpoint guess = 50  (confidence:  0.0%)  →  Too Low
Step 2: Planned range [51, 100],  midpoint guess = 75  (confidence: 50.0%)  →  Too High
Step 3: Planned range [51, 74],   midpoint guess = 62  (confidence: 75.0%)  →  Too Low
Step 4: Planned range [63, 74],   midpoint guess = 68  (confidence: 87.0%)  →  Too Low
Step 5: Planned range [69, 74],   midpoint guess = 71  (confidence: 93.0%)  →  Too Low
Step 6: Planned range [72, 74],   midpoint guess = 73  (confidence: 97.0%)  →  🎉 Win!
```

### 3. Reliability simulation output
```
[Run Reliability Check — 100 games, seed 42]

Simulation complete | Win rate: 100.0% | Avg steps: 5.80 | Failures: 0 | Avg confidence at win: 94.8%
```

### 4. Standalone evaluation script
```
python evaluate.py

  Total checks : 44
  Passed       : 44  ✅
  Failed       : 0   ❌
  Score        : 100.0%
  AI avg steps : 5.80  (max allowed: 9)
  AI win rate  : 100.0%
  AI confidence: 94.8% (avg at win)
```

---

## 🧪 Testing Summary

**9 / 9 tests pass.**

| Test | What It Checks |
|---|---|
| `test_agent_initializes_valid_bounds` | Agent state has correct low/high/step on init |
| `test_agent_plans_midpoint_guess` | First guess on [1,100] is always 50 |
| `test_agent_feedback_updates_bounds` | Bounds narrow correctly after Too Low / Too High |
| `test_agent_simulation_reliability_baseline` | 200-game sim: 100% win rate, 0 failures, avg < 9 steps |
| `test_winning_guess` | `check_guess(50, 50)` returns `"Win"` |
| `test_guess_too_high` | `check_guess(60, 50)` returns `"Too High"` |
| `test_guess_too_low` | `check_guess(40, 50)` returns `"Too Low"` |
| `test_numeric_comparison_not_string` | Confirms integers are compared numerically, not as strings |
| `test_out_of_range_guess_rejected` | `parse_guess("-1000")` and `parse_guess("101")` are rejected |

**What worked:** Binary search is provably reliable — 100% win rate across 200 simulated games with varying secrets. Separating logic into `logic_utils.py` made each function independently testable.

**What didn't work at first:** All tests initially failed because the game functions were still inside `app.py` instead of `logic_utils.py`. After refactoring, tests failed again because they weren't unpacking the `(outcome, message)` tuple that `check_guess` returns.

**What I learned:** Writing tests before refactoring would have caught the tuple-unpacking issue immediately. The simulation also revealed that the guardrail in `plan_next_guess` (trying `guess+1` or `guess-1` when the midpoint collides with history) is important for correctness near range edges.

---

## 🔍 Reflection & Ethics

### Limitations and Biases
The AI agent only uses binary search — it has no learning, no memory between games, and no ability to adapt to patterns. If the game range or rules changed (for example, a non-uniform secret distribution), the agent would still perform the same fixed strategy. The scoring system slightly penalizes correct early guesses, which is a design flaw inherited from the original project.

### Misuse Risks
This is a simple game, so misuse risk is low. However, the agent logic could be adapted to brute-force any bounded binary search problem. The input validation in `parse_guess` and the attempt limit in the UI prevent the agent from running indefinitely or accepting malicious inputs.

### Surprises During Testing
The most surprising result was a **100% win rate across 200 games** on the first simulation run. I expected at least a few edge-case failures near range boundaries, but the binary search with the midpoint-collision guardrail handled every case correctly.

### AI Collaboration
I used **VS Code Copilot** and **Claude** throughout this project.

**Helpful suggestion:** Claude correctly identified that the hints in `check_guess` were backwards — "Go HIGHER" was displayed when the guess was too high, and vice versa. The fix was a direct swap of the return messages, which I verified by playing the game and confirming the hints matched the Developer Debug Info panel.

**Incorrect suggestion:** Claude suggested the scoring formula `100 - 10 * (attempt_number + 1)` might be a bug because it was "too harsh." I accepted this without testing it first, which was a mistake — it was intentional game design. The lesson: always run a test to verify an AI's claim before changing working code.

---

## 📸 Demo

> To add a screenshot: take a screenshot of the running app, save it to `assets/screenshots/winning_game.png`, and it will appear here.

![Winning Game](assets/screenshots/winning_game.png)

---

## 🚀 Stretch Features

| Stretch Feature | What Was Built | Status |
|---|---|---|
| **Agentic Workflow Enhancement** (+2) | Each planning step now emits a **confidence score** (0–100%) showing how much of the search space is eliminated. The in-app AI Trace panel displays every step's guess, outcome, and confidence. | ✅ Implemented |
| **Test Harness / Evaluation Script** (+2) | `evaluate.py` — a standalone script with 44 predefined checks across 7 sections (game logic, input validation, difficulty ranges, agent behavior, confidence scoring, 10 specific secrets, 200-game simulation). Prints a full pass/fail table and summary. Run with `python evaluate.py`. | ✅ Implemented |

To run the evaluation:
```bash
python evaluate.py
```
