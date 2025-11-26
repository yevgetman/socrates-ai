# Solver + Critic (+ Referee) Correctness Framework

## 1. Architecture Overview

The system solves real-world correctness-heavy problems using: -
**Solver**: Proposes structured solutions with reasoning & tool calls. -
**Critic**: Checks logic, tools, assumptions; demands revisions. -
**Referee (optional)**: Produces a final validated report.

## 2. Core Data Structures

``` python
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

@dataclass
class ProblemSpec:
    id: str
    domain: str
    description: str
    constraints: Optional[str] = None
    inputs: Optional[Dict[str, Any]] = None
    required_outputs: Optional[List[str]] = None
```

## 3. Solver Agent

### System Prompt Summary

-   Generate explicit reasoning.
-   Use tools as needed.
-   Return JSON with reasoning, answer, code, tool requests.

### Solver Step (Pseudo-code)

``` python
def solver_step(problem, history, critique=None):
    ...
```

## 4. Critic Agent

### System Prompt Summary

-   Identify errors, missing logic, faulty math/code.
-   Validate tool results.
-   Rate confidence and provide actionable fixes.

### Critic Step (Pseudo-code)

``` python
def critic_step(problem, candidate, tool_results, history):
    ...
```

## 5. Orchestration Loop

### Main Loop

``` python
def solve_with_critique(problem, max_rounds=3, min_confidence=0.75):
    ...
```

## 6. Optional Referee

Produces: - Summary - Detailed solution - Validation notes - Limitations
& risks

### Referee Step (Pseudo-code)

``` python
def referee_finalize(result):
    ...
```

## 7. Domain Specialization

### Math

-   Symbolic tools, numeric sanity checks.

### Physics

-   Dimensional analysis, simulation.

### Economics

-   Model simulation, sensitivity analysis.

### Code

-   Unit tests, execution, edge-case validation.

## 8. Recommended Next Steps

-   Implement core loop.
-   Add domain-specific tools.
-   Enhance prompts.
-   Test on real problems iteratively.
