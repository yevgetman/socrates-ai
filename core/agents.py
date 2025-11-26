"""
Agent implementations for Solver, Critic, and Referee.
"""
import json
import logging
from typing import Dict, Any, Optional, List
from .data_structures import (
    ProblemSpec, SolverResponse, CriticResponse, RefereeResponse,
    ToolRequest, ToolResult
)
from .llm_providers import get_provider
from .prompts import (
    SOLVER_SYSTEM_PROMPT, CRITIC_SYSTEM_PROMPT, REFEREE_SYSTEM_PROMPT,
    create_solver_prompt, create_critic_prompt, create_referee_prompt
)

logger = logging.getLogger(__name__)


class SolverAgent:
    """Agent that proposes solutions to problems."""
    
    def __init__(self, provider_name: str = 'openai', model: Optional[str] = None):
        self.provider = get_provider(provider_name, model)
        self.provider_name = provider_name
    
    def solve(self, problem_spec: ProblemSpec, history: List[Dict] = None,
              critique: Optional[Dict] = None) -> SolverResponse:
        """Generate a solution for the given problem."""
        try:
            # Prepare messages
            problem_dict = {
                'domain': problem_spec.domain,
                'description': problem_spec.description,
                'constraints': problem_spec.constraints,
                'inputs': problem_spec.inputs,
                'required_outputs': problem_spec.required_outputs,
            }
            
            messages = [
                self.provider.format_system_message(SOLVER_SYSTEM_PROMPT),
                self.provider.format_user_message(
                    create_solver_prompt(problem_dict, history, critique)
                )
            ]
            
            # Generate response
            response = self.provider.generate(messages, temperature=0.7, max_tokens=4000)
            
            if not response['success']:
                raise Exception(f"LLM generation failed: {response.get('error')}")
            
            # Parse JSON response
            content = response['content']
            try:
                # Try to extract JSON from markdown code blocks if present
                if '```json' in content:
                    content = content.split('```json')[1].split('```')[0].strip()
                elif '```' in content:
                    content = content.split('```')[1].split('```')[0].strip()
                
                parsed = json.loads(content)
            except json.JSONDecodeError:
                # If JSON parsing fails, wrap the response
                logger.warning("Failed to parse JSON response, wrapping as plain text")
                parsed = {
                    'reasoning': content,
                    'answer': content,
                    'confidence': 0.5,
                }
            
            # Create SolverResponse
            tool_requests = None
            if parsed.get('tool_requests'):
                tool_requests = [
                    ToolRequest(**tr) for tr in parsed['tool_requests']
                ]
            
            return SolverResponse(
                reasoning=parsed.get('reasoning', ''),
                answer=parsed.get('answer', ''),
                code=parsed.get('code'),
                tool_requests=tool_requests,
                confidence=parsed.get('confidence', 0.5),
                metadata={
                    'provider': self.provider_name,
                    'model': self.provider.model,
                    'tokens_used': response.get('tokens_used', 0),
                    'response_time': response.get('response_time', 0),
                }
            )
        
        except Exception as e:
            logger.error(f"Solver error: {str(e)}")
            return SolverResponse(
                reasoning=f"Error occurred: {str(e)}",
                answer="Failed to generate solution",
                confidence=0.0,
                metadata={'error': str(e)}
            )


class CriticAgent:
    """Agent that evaluates and critiques solutions."""
    
    def __init__(self, provider_name: str = 'anthropic', model: Optional[str] = None):
        self.provider = get_provider(provider_name, model)
        self.provider_name = provider_name
    
    def critique(self, problem_spec: ProblemSpec, candidate_solution: Dict,
                 tool_results: List[ToolResult] = None, 
                 min_confidence: float = 0.75) -> CriticResponse:
        """Evaluate a candidate solution."""
        try:
            # Prepare messages
            problem_dict = {
                'domain': problem_spec.domain,
                'description': problem_spec.description,
                'constraints': problem_spec.constraints,
            }
            
            tool_results_list = None
            if tool_results:
                tool_results_list = [
                    {
                        'tool_name': tr.tool_name,
                        'success': tr.success,
                        'result': tr.result,
                        'error': tr.error,
                    } for tr in tool_results
                ]
            
            messages = [
                self.provider.format_system_message(CRITIC_SYSTEM_PROMPT),
                self.provider.format_user_message(
                    create_critic_prompt(problem_dict, candidate_solution, tool_results_list)
                )
            ]
            
            # Generate response
            response = self.provider.generate(messages, temperature=0.5, max_tokens=3000)
            
            if not response['success']:
                raise Exception(f"LLM generation failed: {response.get('error')}")
            
            # Parse JSON response
            content = response['content']
            try:
                # Try to extract JSON from markdown code blocks if present
                if '```json' in content:
                    content = content.split('```json')[1].split('```')[0].strip()
                elif '```' in content:
                    content = content.split('```')[1].split('```')[0].strip()
                
                parsed = json.loads(content)
            except json.JSONDecodeError:
                logger.warning("Failed to parse JSON response, wrapping as plain text")
                parsed = {
                    'feedback': content,
                    'issues': ['Failed to parse structured critique'],
                    'confidence': 0.3,
                    'approved': False,
                }
            
            # Determine approval
            confidence = parsed.get('confidence', 0.0)
            issues = parsed.get('issues', [])
            approved = confidence >= min_confidence and len(issues) == 0
            
            # Override approval if explicitly set
            if 'approved' in parsed:
                approved = parsed['approved']
            
            return CriticResponse(
                feedback=parsed.get('feedback', ''),
                issues=issues,
                confidence=confidence,
                approved=approved,
                suggestions=parsed.get('suggestions'),
                metadata={
                    'provider': self.provider_name,
                    'model': self.provider.model,
                    'tokens_used': response.get('tokens_used', 0),
                    'response_time': response.get('response_time', 0),
                }
            )
        
        except Exception as e:
            logger.error(f"Critic error: {str(e)}")
            return CriticResponse(
                feedback=f"Error occurred: {str(e)}",
                issues=[str(e)],
                confidence=0.0,
                approved=False,
                metadata={'error': str(e)}
            )


class RefereeAgent:
    """Agent that produces final validation and report."""
    
    def __init__(self, provider_name: str = 'openai', model: Optional[str] = None):
        self.provider = get_provider(provider_name, model)
        self.provider_name = provider_name
    
    def finalize(self, problem_spec: ProblemSpec, final_solution: Dict,
                 rounds_history: List[Dict] = None) -> RefereeResponse:
        """Produce final validation report."""
        try:
            # Prepare messages
            problem_dict = {
                'domain': problem_spec.domain,
                'description': problem_spec.description,
                'constraints': problem_spec.constraints,
            }
            
            messages = [
                self.provider.format_system_message(REFEREE_SYSTEM_PROMPT),
                self.provider.format_user_message(
                    create_referee_prompt(problem_dict, final_solution, rounds_history)
                )
            ]
            
            # Generate response
            response = self.provider.generate(messages, temperature=0.3, max_tokens=3000)
            
            if not response['success']:
                raise Exception(f"LLM generation failed: {response.get('error')}")
            
            # Parse JSON response
            content = response['content']
            try:
                # Try to extract JSON from markdown code blocks if present
                if '```json' in content:
                    content = content.split('```json')[1].split('```')[0].strip()
                elif '```' in content:
                    content = content.split('```')[1].split('```')[0].strip()
                
                parsed = json.loads(content)
            except json.JSONDecodeError:
                logger.warning("Failed to parse JSON response, using plain text")
                parsed = {
                    'summary': content[:500],
                    'detailed_solution': content,
                    'validation_notes': 'Automated validation',
                    'limitations_and_risks': 'Unknown',
                    'final_confidence': 0.7,
                }
            
            return RefereeResponse(
                summary=parsed.get('summary', ''),
                detailed_solution=parsed.get('detailed_solution', ''),
                validation_notes=parsed.get('validation_notes', ''),
                limitations_and_risks=parsed.get('limitations_and_risks', ''),
                final_confidence=parsed.get('final_confidence', 0.7),
                metadata={
                    'provider': self.provider_name,
                    'model': self.provider.model,
                    'tokens_used': response.get('tokens_used', 0),
                    'response_time': response.get('response_time', 0),
                }
            )
        
        except Exception as e:
            logger.error(f"Referee error: {str(e)}")
            return RefereeResponse(
                summary=f"Error occurred: {str(e)}",
                detailed_solution=str(final_solution),
                validation_notes="Failed to complete validation",
                limitations_and_risks=f"Error: {str(e)}",
                final_confidence=0.0,
                metadata={'error': str(e)}
            )
