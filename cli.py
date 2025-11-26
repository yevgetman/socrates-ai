#!/usr/bin/env python
"""
Command-line interface for the Socrates Solver-Critic framework.

This CLI allows you to use the framework locally without the Django web server.
"""
import os
import sys
import json
import argparse
from pathlib import Path
from typing import Optional, Dict, Any

# Setup Django environment
django_project_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(django_project_dir))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'socrates.settings')

import django
django.setup()

from core.data_structures import ProblemSpec, SolutionResult
from core.agents import SolverAgent, CriticAgent, RefereeAgent
from core.llm_providers import get_provider


class LocalOrchestrator:
    """
    Local orchestrator that runs the Solver-Critic-Referee loop without database.
    Suitable for standalone CLI usage.
    """
    
    def __init__(
        self,
        solver_provider: str = 'openai',
        solver_model: Optional[str] = None,
        critic_provider: str = 'anthropic',
        critic_model: Optional[str] = None,
        referee_provider: str = 'openai',
        referee_model: Optional[str] = None,
        use_referee: bool = True,
        max_rounds: int = 3,
        min_confidence: float = 0.75,
        verbose: bool = True
    ):
        self.solver = SolverAgent(solver_provider, solver_model)
        self.critic = CriticAgent(critic_provider, critic_model)
        self.referee = RefereeAgent(referee_provider, referee_model) if use_referee else None
        self.max_rounds = max_rounds
        self.min_confidence = min_confidence
        self.verbose = verbose
    
    def log(self, message: str):
        """Print log message if verbose."""
        if self.verbose:
            print(f"[Socrates] {message}")
    
    def solve(self, problem_spec: ProblemSpec) -> SolutionResult:
        """Execute the solving process."""
        import time
        start_time = time.time()
        
        self.log(f"Starting solution process for problem: {problem_spec.domain}")
        self.log(f"Max rounds: {self.max_rounds}, Min confidence: {self.min_confidence}")
        
        history = []
        critique = None
        final_solution = None
        
        try:
            for round_num in range(1, self.max_rounds + 1):
                self.log(f"\n{'='*60}")
                self.log(f"Round {round_num}")
                self.log(f"{'='*60}")
                
                # Solver step
                self.log("Solver generating solution...")
                solver_response = self.solver.solve(problem_spec, history, critique)
                
                self.log(f"Solver confidence: {solver_response.confidence}")
                if self.verbose:
                    print(f"\n--- Solver Answer ---")
                    print(solver_response.answer)
                    print(f"\n--- Solver Reasoning ---")
                    print(solver_response.reasoning[:500] + "..." if len(solver_response.reasoning) > 500 else solver_response.reasoning)
                
                solver_dict = {
                    'reasoning': solver_response.reasoning,
                    'answer': solver_response.answer,
                    'code': solver_response.code,
                    'confidence': solver_response.confidence,
                }
                
                # Critic step
                self.log("\nCritic evaluating solution...")
                critic_response = self.critic.critique(
                    problem_spec,
                    solver_dict,
                    [],
                    self.min_confidence
                )
                
                self.log(f"Critic confidence: {critic_response.confidence}")
                self.log(f"Critic approved: {critic_response.approved}")
                if self.verbose and critic_response.issues:
                    print(f"\n--- Critic Issues ---")
                    for issue in critic_response.issues:
                        print(f"  - {issue}")
                
                # Check if approved
                if critic_response.approved:
                    self.log(f"\n✓ Solution approved in round {round_num}!")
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
                self.log("\n⚠ Failed to reach approved solution in max rounds")
                final_solution = solver_dict
                final_solution['confidence'] = critic_response.confidence
            
            # Referee step (optional)
            referee_review = None
            if self.referee and final_solution:
                self.log("\nReferee producing final report...")
                referee_review = self.referee.finalize(
                    problem_spec,
                    final_solution,
                    history
                )
                
                if self.verbose:
                    print(f"\n--- Referee Summary ---")
                    print(referee_review.summary)
            
            elapsed_time = time.time() - start_time
            self.log(f"\n✓ Solution process completed in {elapsed_time:.2f}s")
            
            return SolutionResult(
                problem_id=problem_spec.id,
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
            self.log(f"\n✗ Error: {str(e)}")
            return SolutionResult(
                problem_id=problem_spec.id,
                success=False,
                final_answer="",
                final_reasoning="",
                final_code=None,
                confidence_score=0.0,
                rounds_taken=0,
                error_message=str(e),
                execution_time=time.time() - start_time,
            )


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Socrates - Adversarial LLM Framework for Complex Problem Solving',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Solve a problem interactively
  python cli.py solve --domain math --interactive
  
  # Solve from a file
  python cli.py solve --domain physics --file problem.txt
  
  # Solve with custom configuration
  python cli.py solve --domain code --solver openai --critic anthropic --max-rounds 5
  
  # Save results to JSON
  python cli.py solve --domain math --file problem.txt --output result.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Solve command
    solve_parser = subparsers.add_parser('solve', help='Solve a problem')
    solve_parser.add_argument('--domain', required=True, 
                             choices=['math', 'physics', 'chemistry', 'economics', 'code', 'logic', 'other'],
                             help='Problem domain')
    solve_parser.add_argument('--description', type=str, help='Problem description')
    solve_parser.add_argument('--file', type=str, help='Read problem from file')
    solve_parser.add_argument('--interactive', action='store_true', help='Interactive mode')
    solve_parser.add_argument('--constraints', type=str, help='Problem constraints')
    
    # Model configuration
    solve_parser.add_argument('--solver', default='openai', choices=['openai', 'anthropic', 'gemini'],
                            help='Solver model provider')
    solve_parser.add_argument('--critic', default='anthropic', choices=['openai', 'anthropic', 'gemini'],
                            help='Critic model provider')
    solve_parser.add_argument('--referee', default='openai', choices=['openai', 'anthropic', 'gemini'],
                            help='Referee model provider')
    solve_parser.add_argument('--no-referee', action='store_true', help='Disable referee')
    solve_parser.add_argument('--max-rounds', type=int, default=3, help='Maximum rounds')
    solve_parser.add_argument('--min-confidence', type=float, default=0.75, help='Minimum confidence')
    
    # Output
    solve_parser.add_argument('--output', type=str, help='Save result to JSON file')
    solve_parser.add_argument('--quiet', action='store_true', help='Quiet mode (less verbose)')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Check API keys and configuration')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == 'status':
        print("Socrates Configuration Status")
        print("=" * 60)
        
        from django.conf import settings
        for provider, config in settings.LLM_PROVIDERS.items():
            has_key = bool(config['api_key'])
            status = "✓ Configured" if has_key else "✗ Missing"
            print(f"{provider.upper():12} : {status:15} Model: {config['default_model']}")
        
        return
    
    if args.command == 'solve':
        # Get problem description
        if args.interactive:
            print("Enter problem description (press Ctrl+D or Ctrl+Z when done):")
            description = sys.stdin.read().strip()
        elif args.file:
            with open(args.file, 'r') as f:
                description = f.read().strip()
        elif args.description:
            description = args.description
        else:
            print("Error: Must provide --description, --file, or --interactive")
            return
        
        # Create problem spec
        import uuid
        problem_spec = ProblemSpec(
            id=str(uuid.uuid4()),
            domain=args.domain,
            description=description,
            constraints=args.constraints,
        )
        
        # Create orchestrator
        orchestrator = LocalOrchestrator(
            solver_provider=args.solver,
            critic_provider=args.critic,
            referee_provider=args.referee,
            use_referee=not args.no_referee,
            max_rounds=args.max_rounds,
            min_confidence=args.min_confidence,
            verbose=not args.quiet,
        )
        
        # Solve
        result = orchestrator.solve(problem_spec)
        
        # Display result
        print("\n" + "=" * 60)
        print("FINAL RESULT")
        print("=" * 60)
        print(f"Success: {result.success}")
        print(f"Confidence: {result.confidence_score:.2f}")
        print(f"Rounds: {result.rounds_taken}")
        print(f"Time: {result.execution_time:.2f}s")
        
        if result.success:
            print(f"\nAnswer:\n{result.final_answer}")
            
            if result.final_code:
                print(f"\nCode:\n{result.final_code}")
            
            if result.referee_review:
                print(f"\nReferee Summary:\n{result.referee_review.summary}")
        else:
            print(f"\nError: {result.error_message}")
        
        # Save to file if requested
        if args.output:
            output_data = {
                'problem': {
                    'id': problem_spec.id,
                    'domain': problem_spec.domain,
                    'description': problem_spec.description,
                    'constraints': problem_spec.constraints,
                },
                'result': {
                    'success': result.success,
                    'final_answer': result.final_answer,
                    'final_reasoning': result.final_reasoning,
                    'final_code': result.final_code,
                    'confidence_score': result.confidence_score,
                    'rounds_taken': result.rounds_taken,
                    'execution_time': result.execution_time,
                    'error_message': result.error_message,
                },
            }
            
            if result.referee_review:
                output_data['referee'] = {
                    'summary': result.referee_review.summary,
                    'detailed_solution': result.referee_review.detailed_solution,
                    'validation_notes': result.referee_review.validation_notes,
                    'limitations_and_risks': result.referee_review.limitations_and_risks,
                    'final_confidence': result.referee_review.final_confidence,
                }
            
            with open(args.output, 'w') as f:
                json.dump(output_data, f, indent=2)
            
            print(f"\n✓ Result saved to {args.output}")


if __name__ == '__main__':
    main()
