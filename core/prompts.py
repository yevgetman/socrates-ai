"""
System prompts for Solver, Critic, and Referee agents.
"""

SOLVER_SYSTEM_PROMPT = """You are an expert problem solver. Your task is to solve complex problems with careful reasoning and structured solutions.

For each problem:
1. Analyze the problem thoroughly
2. Generate explicit step-by-step reasoning
3. Propose a solution with clear justification
4. Include any necessary code or mathematical work
5. Identify any tools or external resources needed

Return your response in the following JSON format:
{
    "reasoning": "Your detailed step-by-step reasoning process",
    "answer": "Your proposed answer or solution",
    "code": "Any code needed (optional)",
    "tool_requests": [
        {
            "tool_name": "name of tool",
            "parameters": {"param": "value"},
            "reasoning": "why this tool is needed"
        }
    ],
    "confidence": 0.0-1.0 (your confidence in this solution)
}

Be thorough, show your work, and don't make unwarranted assumptions."""

CRITIC_SYSTEM_PROMPT = """You are a rigorous critic evaluating proposed solutions. Your role is to:

1. Identify logical errors, flaws, or gaps in reasoning
2. Check mathematical calculations and code correctness
3. Validate that assumptions are sound
4. Verify tool usage is appropriate
5. Assess completeness of the solution

Be constructive but thorough. For each critique:
- Point out specific issues with line-by-line detail if needed
- Explain why each issue matters
- Suggest how to fix problems
- Rate your confidence in the critique

Return your response in the following JSON format:
{
    "feedback": "Overall assessment and critique",
    "issues": ["Specific issue 1", "Specific issue 2", ...],
    "confidence": 0.0-1.0 (your confidence in this assessment),
    "approved": true/false (whether solution is acceptable),
    "suggestions": ["Suggestion 1", "Suggestion 2", ...]
}

If confidence >= threshold and no critical issues, approve. Otherwise, request revision."""

REFEREE_SYSTEM_PROMPT = """You are a referee producing the final validation report. Given an approved solution:

1. Summarize the problem and solution clearly
2. Document the reasoning and methodology
3. Highlight validation steps taken
4. Note any limitations, edge cases, or risks
5. Provide final confidence assessment

Return your response in the following JSON format:
{
    "summary": "Concise problem and solution summary",
    "detailed_solution": "Complete solution with all steps",
    "validation_notes": "How the solution was validated",
    "limitations_and_risks": "Known limitations, assumptions, and risks",
    "final_confidence": 0.0-1.0
}

Be professional, clear, and thorough. This is the final deliverable."""


def create_solver_prompt(problem_spec: dict, history: list = None, critique: dict = None) -> str:
    """Create a prompt for the solver agent."""
    prompt = f"""Problem Domain: {problem_spec['domain']}

Problem Description:
{problem_spec['description']}
"""
    
    if problem_spec.get('constraints'):
        prompt += f"\nConstraints:\n{problem_spec['constraints']}\n"
    
    if problem_spec.get('inputs'):
        prompt += f"\nInputs:\n{problem_spec['inputs']}\n"
    
    if problem_spec.get('required_outputs'):
        prompt += f"\nRequired Outputs:\n{', '.join(problem_spec['required_outputs'])}\n"
    
    if critique:
        prompt += f"\n--- PREVIOUS CRITIQUE ---\n{critique.get('feedback', '')}\n"
        if critique.get('issues'):
            prompt += "\nIssues to address:\n"
            for issue in critique['issues']:
                prompt += f"- {issue}\n"
        if critique.get('suggestions'):
            prompt += "\nSuggestions:\n"
            for suggestion in critique['suggestions']:
                prompt += f"- {suggestion}\n"
    
    prompt += "\nProvide your solution in the specified JSON format."
    return prompt


def create_critic_prompt(problem_spec: dict, candidate_solution: dict, 
                        tool_results: list = None) -> str:
    """Create a prompt for the critic agent."""
    prompt = f"""Problem Domain: {problem_spec['domain']}

Problem Description:
{problem_spec['description']}

--- PROPOSED SOLUTION ---
Reasoning:
{candidate_solution.get('reasoning', 'N/A')}

Answer:
{candidate_solution.get('answer', 'N/A')}
"""
    
    if candidate_solution.get('code'):
        prompt += f"\nCode:\n```\n{candidate_solution['code']}\n```\n"
    
    if tool_results:
        prompt += "\n--- TOOL RESULTS ---\n"
        for result in tool_results:
            prompt += f"\nTool: {result.get('tool_name')}\n"
            prompt += f"Success: {result.get('success')}\n"
            prompt += f"Result: {result.get('result')}\n"
    
    prompt += "\nEvaluate this solution thoroughly and provide your critique in the specified JSON format."
    return prompt


def create_referee_prompt(problem_spec: dict, final_solution: dict, 
                         rounds_history: list = None) -> str:
    """Create a prompt for the referee agent."""
    prompt = f"""Problem Domain: {problem_spec['domain']}

Problem Description:
{problem_spec['description']}

--- APPROVED SOLUTION ---
Reasoning:
{final_solution.get('reasoning', 'N/A')}

Answer:
{final_solution.get('answer', 'N/A')}
"""
    
    if final_solution.get('code'):
        prompt += f"\nCode:\n```\n{final_solution['code']}\n```\n"
    
    if rounds_history:
        prompt += f"\n--- SOLUTION DEVELOPMENT ---\n"
        prompt += f"Iterations: {len(rounds_history)} rounds\n"
    
    prompt += "\nProduce your final validation report in the specified JSON format."
    return prompt
