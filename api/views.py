"""
API views for the Solver-Critic framework.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.models import Problem, SolutionRound, Solution, ExecutionLog
from core.tasks import solve_problem_task
from .serializers import (
    ProblemSerializer, ProblemCreateSerializer, ProblemDetailSerializer,
    SolutionRoundSerializer, SolutionSerializer, ExecutionLogSerializer
)


class ProblemViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing problems.
    
    list: Get all problems
    create: Create a new problem and start solving
    retrieve: Get problem details with rounds and solution
    destroy: Delete a problem
    """
    
    queryset = Problem.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ProblemCreateSerializer
        elif self.action == 'retrieve':
            return ProblemDetailSerializer
        return ProblemSerializer
    
    def create(self, request, *args, **kwargs):
        """Create a new problem and submit to background queue."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        problem = serializer.save()
        
        # Submit to background task queue
        task = solve_problem_task.delay(str(problem.id))
        
        return Response({
            'id': str(problem.id),
            'status': problem.status,
            'task_id': task.id,
            'message': 'Problem submitted for solving',
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        """Get the current status of a problem."""
        problem = self.get_object()
        
        data = {
            'id': str(problem.id),
            'status': problem.status,
            'created_at': problem.created_at,
            'started_at': problem.started_at,
            'completed_at': problem.completed_at,
            'error_message': problem.error_message,
        }
        
        if problem.status == 'completed' and hasattr(problem, 'solution'):
            data['solution'] = {
                'confidence_score': problem.solution.confidence_score,
                'rounds_taken': problem.solution.rounds_taken,
            }
        
        return Response(data)
    
    @action(detail=True, methods=['get'])
    def rounds(self, request, pk=None):
        """Get all solution rounds for a problem."""
        problem = self.get_object()
        rounds = problem.rounds.all()
        serializer = SolutionRoundSerializer(rounds, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def logs(self, request, pk=None):
        """Get execution logs for a problem."""
        problem = self.get_object()
        logs = problem.logs.all()
        
        # Optional filtering by level
        level = request.query_params.get('level')
        if level:
            logs = logs.filter(level=level)
        
        serializer = ExecutionLogSerializer(logs, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        """Retry solving a failed problem."""
        problem = self.get_object()
        
        if problem.status not in ['failed', 'completed']:
            return Response({
                'error': f'Cannot retry problem with status: {problem.status}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Reset problem status
        problem.status = 'pending'
        problem.error_message = None
        problem.started_at = None
        problem.completed_at = None
        problem.save()
        
        # Delete previous solution and rounds if they exist
        if hasattr(problem, 'solution'):
            problem.solution.delete()
        problem.rounds.all().delete()
        
        # Submit to background task queue
        task = solve_problem_task.delay(str(problem.id))
        
        return Response({
            'id': str(problem.id),
            'status': problem.status,
            'task_id': task.id,
            'message': 'Problem resubmitted for solving',
        })


class SolutionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for viewing solutions.
    
    list: Get all solutions
    retrieve: Get a specific solution
    """
    
    queryset = Solution.objects.all()
    serializer_class = SolutionSerializer


class SolutionRoundViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for viewing solution rounds.
    
    list: Get all rounds
    retrieve: Get a specific round
    """
    
    queryset = SolutionRound.objects.all()
    serializer_class = SolutionRoundSerializer
    
    def get_queryset(self):
        """Filter by problem if provided."""
        queryset = super().get_queryset()
        problem_id = self.request.query_params.get('problem_id')
        if problem_id:
            queryset = queryset.filter(problem_id=problem_id)
        return queryset
