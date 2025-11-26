"""
Celery tasks for background processing.
"""
from celery import shared_task
from django.utils import timezone
import logging
from .models import Problem
from .orchestrator import FrameworkOrchestrator

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def solve_problem_task(self, problem_id: str):
    """
    Background task to solve a problem using the Solver-Critic-Referee framework.
    
    Args:
        problem_id: UUID of the problem to solve
    
    Returns:
        dict: Result summary
    """
    try:
        logger.info(f"Starting task for problem {problem_id}")
        
        # Get problem from database
        problem = Problem.objects.get(id=problem_id)
        
        if problem.status != 'pending':
            logger.warning(f"Problem {problem_id} is not in pending status: {problem.status}")
            return {
                'success': False,
                'error': f'Problem status is {problem.status}, expected pending'
            }
        
        # Create orchestrator and solve
        orchestrator = FrameworkOrchestrator(problem)
        result = orchestrator.solve()
        
        logger.info(f"Completed task for problem {problem_id}")
        
        return {
            'success': result.success,
            'problem_id': result.problem_id,
            'confidence_score': result.confidence_score,
            'rounds_taken': result.rounds_taken,
            'execution_time': result.execution_time,
            'error_message': result.error_message,
        }
    
    except Problem.DoesNotExist:
        logger.error(f"Problem {problem_id} not found")
        return {
            'success': False,
            'error': f'Problem {problem_id} not found'
        }
    
    except Exception as e:
        logger.error(f"Error in task for problem {problem_id}: {str(e)}")
        
        # Try to update problem status
        try:
            problem = Problem.objects.get(id=problem_id)
            problem.status = 'failed'
            problem.error_message = str(e)
            problem.completed_at = timezone.now()
            problem.save()
        except:
            pass
        
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task
def cleanup_old_problems(days: int = 30):
    """
    Cleanup old completed or failed problems.
    
    Args:
        days: Number of days to keep
    """
    from datetime import timedelta
    
    cutoff_date = timezone.now() - timedelta(days=days)
    
    old_problems = Problem.objects.filter(
        completed_at__lt=cutoff_date,
        status__in=['completed', 'failed']
    )
    
    count = old_problems.count()
    old_problems.delete()
    
    logger.info(f"Cleaned up {count} old problems")
    
    return {
        'success': True,
        'count': count
    }
