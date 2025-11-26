"""
Orchestration logic for the Solver-Critic-Referee framework.
"""
import logging
import time
from typing import Dict, Any, Optional, List
from .data_structures import ProblemSpec, SolutionResult, ExecutionContext
from .agents import SolverAgent, CriticAgent, RefereeAgent
from .models import Problem, SolutionRound, Solution, ExecutionLog
from django.utils import timezone

logger = logging.getLogger(__name__)


class FrameworkOrchestrator:
    """Orchestrates the Solver-Critic-Referee loop."""
    
    def __init__(self, problem: Problem):
        self.problem = problem
        self.solver = SolverAgent(
            provider_name=problem.solver_provider,
            model=problem.solver_model
        )
        self.critic = CriticAgent(
            provider_name=problem.critic_provider,
            model=problem.critic_model
        )
        if problem.use_referee:
            self.referee = RefereeAgent(
                provider_name=problem.referee_provider,
                model=problem.referee_model
            )
        else:
            self.referee = None
    
    def log(self, message: str, level: str = 'info', context: Dict = None,
            round_obj: Optional[SolutionRound] = None):
        """Log execution information."""
        ExecutionLog.objects.create(
            problem=self.problem,
            round=round_obj,
            level=level,
            message=message,
            context=context
        )
        logger.log(getattr(logging, level.upper()), message)
    
    def solve(self) -> SolutionResult:
        """Execute the complete solving process."""
        start_time = time.time()
        
        try:
            # Update problem status
            self.problem.status = 'running'
            self.problem.started_at = timezone.now()
            self.problem.save()
            
            self.log("Starting solution process", context={
                'max_rounds': self.problem.max_rounds,
                'min_confidence': self.problem.min_confidence,
            })
            
            # Create problem spec
            problem_spec = ProblemSpec(
                id=str(self.problem.id),
                domain=self.problem.domain,
                description=self.problem.description,
                constraints=self.problem.constraints,
                inputs=self.problem.inputs,
                required_outputs=self.problem.required_outputs,
            )
            
            # Execute solver-critic loop
            history = []
            critique = None
            final_solution = None
            
            for round_num in range(1, self.problem.max_rounds + 1):
                self.log(f"Starting round {round_num}", context={'round': round_num})
                
                # Solver step
                self.log(f"Solver generating solution (round {round_num})")
                solver_response = self.solver.solve(problem_spec, history, critique)
                
                solver_dict = {
                    'reasoning': solver_response.reasoning,
                    'answer': solver_response.answer,
                    'code': solver_response.code,
                    'confidence': solver_response.confidence,
                }
                
                # Execute any tool requests (placeholder - can be extended)
                tool_results = []
                if solver_response.tool_requests:
                    self.log(f"Executing {len(solver_response.tool_requests)} tool requests")
                    # Tool execution logic would go here
                
                # Critic step
                self.log(f"Critic evaluating solution (round {round_num})")
                critic_response = self.critic.critique(
                    problem_spec,
                    solver_dict,
                    tool_results,
                    self.problem.min_confidence
                )
                
                # Save round to database
                round_obj = SolutionRound.objects.create(
                    problem=self.problem,
                    round_number=round_num,
                    solver_reasoning=solver_response.reasoning,
                    solver_answer=solver_response.answer,
                    solver_code=solver_response.code,
                    solver_tool_requests=[
                        {'tool_name': tr.tool_name, 'parameters': tr.parameters}
                        for tr in (solver_response.tool_requests or [])
                    ],
                    solver_response_time=solver_response.metadata.get('response_time'),
                    critic_feedback=critic_response.feedback,
                    critic_issues=critic_response.issues,
                    critic_confidence=critic_response.confidence,
                    critic_approved=critic_response.approved,
                    critic_response_time=critic_response.metadata.get('response_time'),
                    tool_results=[
                        {
                            'tool_name': tr.tool_name,
                            'success': tr.success,
                            'result': str(tr.result)
                        }
                        for tr in tool_results
                    ] if tool_results else None,
                )
                
                self.log(
                    f"Round {round_num} complete",
                    context={
                        'approved': critic_response.approved,
                        'confidence': critic_response.confidence,
                        'issues_count': len(critic_response.issues),
                    },
                    round_obj=round_obj
                )
                
                # Check if approved
                if critic_response.approved:
                    self.log(f"Solution approved in round {round_num}")
                    final_solution = solver_dict
                    final_solution['confidence'] = critic_response.confidence
                    break
                
                # Prepare for next round
                critique = {
                    'feedback': critic_response.feedback,
                    'issues': critic_response.issues,
                    'suggestions': critic_response.suggestions,
                }
                history.append({
                    'round': round_num,
                    'solver': solver_dict,
                    'critic': {
                        'feedback': critic_response.feedback,
                        'confidence': critic_response.confidence,
                    }
                })
            
            # Check if we have a solution
            if not final_solution:
                self.log("Failed to reach approved solution", level='warning')
                final_solution = solver_dict  # Use last attempt
                final_solution['confidence'] = critic_response.confidence
            
            # Referee step (optional)
            referee_review = None
            if self.referee and final_solution:
                self.log("Referee producing final report")
                referee_review = self.referee.finalize(
                    problem_spec,
                    final_solution,
                    history
                )
            
            # Save final solution
            solution = Solution.objects.create(
                problem=self.problem,
                final_answer=final_solution['answer'],
                final_reasoning=final_solution['reasoning'],
                final_code=final_solution.get('code'),
                confidence_score=final_solution['confidence'],
                rounds_taken=len(history),
                referee_summary=referee_review.summary if referee_review else None,
                referee_validation_notes=referee_review.validation_notes if referee_review else None,
                referee_limitations=referee_review.limitations_and_risks if referee_review else None,
                referee_response_time=referee_review.metadata.get('response_time') if referee_review else None,
            )
            
            # Update problem status
            self.problem.status = 'completed'
            self.problem.completed_at = timezone.now()
            self.problem.save()
            
            elapsed_time = time.time() - start_time
            self.log(f"Solution process completed in {elapsed_time:.2f}s", context={
                'elapsed_time': elapsed_time,
                'rounds': len(history),
            })
            
            return SolutionResult(
                problem_id=str(self.problem.id),
                success=True,
                final_answer=final_solution['answer'],
                final_reasoning=final_solution['reasoning'],
                final_code=final_solution.get('code'),
                confidence_score=final_solution['confidence'],
                rounds_taken=len(history),
                referee_review=referee_review,
                execution_time=elapsed_time,
            )
        
        except Exception as e:
            self.log(f"Error in solution process: {str(e)}", level='error', context={
                'error': str(e),
                'error_type': type(e).__name__,
            })
            
            self.problem.status = 'failed'
            self.problem.error_message = str(e)
            self.problem.completed_at = timezone.now()
            self.problem.save()
            
            return SolutionResult(
                problem_id=str(self.problem.id),
                success=False,
                final_answer="",
                final_reasoning="",
                final_code=None,
                confidence_score=0.0,
                rounds_taken=0,
                error_message=str(e),
                execution_time=time.time() - start_time,
            )
