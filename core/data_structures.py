"""
Core data structures for the Solver-Critic framework.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime


@dataclass
class ProblemSpec:
    """Specification of a problem to be solved."""
    id: str
    domain: str
    description: str
    constraints: Optional[str] = None
    inputs: Optional[Dict[str, Any]] = None
    required_outputs: Optional[List[str]] = None


@dataclass
class ToolRequest:
    """Request to execute a tool or function."""
    tool_name: str
    parameters: Dict[str, Any]
    reasoning: str


@dataclass
class ToolResult:
    """Result from executing a tool."""
    tool_name: str
    success: bool
    result: Any
    error: Optional[str] = None
    execution_time: Optional[float] = None


@dataclass
class SolverResponse:
    """Response from the Solver agent."""
    reasoning: str
    answer: str
    code: Optional[str] = None
    tool_requests: Optional[List[ToolRequest]] = None
    confidence: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CriticResponse:
    """Response from the Critic agent."""
    feedback: str
    issues: List[str]
    confidence: float
    approved: bool
    suggestions: Optional[List[str]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RefereeResponse:
    """Response from the Referee agent."""
    summary: str
    detailed_solution: str
    validation_notes: str
    limitations_and_risks: str
    final_confidence: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionContext:
    """Context for a single execution round."""
    round_number: int
    problem: ProblemSpec
    history: List[Dict[str, Any]]
    tool_results: List[ToolResult] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SolutionResult:
    """Final result of the solving process."""
    problem_id: str
    success: bool
    final_answer: str
    final_reasoning: str
    final_code: Optional[str]
    confidence_score: float
    rounds_taken: int
    referee_review: Optional[RefereeResponse] = None
    error_message: Optional[str] = None
    execution_time: Optional[float] = None
