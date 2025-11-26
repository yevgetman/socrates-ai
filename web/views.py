"""
Web views for the Solver-Critic framework.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView
from django.urls import reverse_lazy
from core.models import Problem, SolutionRound, Solution
from core.tasks import solve_problem_task
from .forms import ProblemForm


def index(request):
    """Home page."""
    recent_problems = Problem.objects.all().order_by('-created_at')[:5]
    
    stats = {
        'total_problems': Problem.objects.count(),
        'completed': Problem.objects.filter(status='completed').count(),
        'running': Problem.objects.filter(status='running').count(),
        'failed': Problem.objects.filter(status='failed').count(),
    }
    
    context = {
        'recent_problems': recent_problems,
        'stats': stats,
    }
    
    return render(request, 'web/index.html', context)


class ProblemListView(ListView):
    """List all problems."""
    model = Problem
    template_name = 'web/problem_list.html'
    context_object_name = 'problems'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by domain
        domain = self.request.GET.get('domain')
        if domain:
            queryset = queryset.filter(domain=domain)
        
        return queryset


class ProblemDetailView(DetailView):
    """View problem details, rounds, and solution."""
    model = Problem
    template_name = 'web/problem_detail.html'
    context_object_name = 'problem'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        problem = self.object
        
        # Get rounds
        context['rounds'] = problem.rounds.all()
        
        # Get solution if exists
        if hasattr(problem, 'solution'):
            context['solution'] = problem.solution
        
        # Get logs
        context['logs'] = problem.logs.all()
        
        return context


class ProblemCreateView(CreateView):
    """Create a new problem."""
    model = Problem
    form_class = ProblemForm
    template_name = 'web/problem_form.html'
    
    def form_valid(self, form):
        problem = form.save()
        
        # Submit to background task queue
        task = solve_problem_task.delay(str(problem.id))
        
        messages.success(
            self.request,
            f'Problem submitted successfully! Task ID: {task.id}'
        )
        
        return redirect('web:problem_detail', pk=problem.id)


def problem_retry(request, pk):
    """Retry a failed problem."""
    problem = get_object_or_404(Problem, pk=pk)
    
    if problem.status not in ['failed', 'completed']:
        messages.error(request, f'Cannot retry problem with status: {problem.status}')
        return redirect('web:problem_detail', pk=pk)
    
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
    
    messages.success(request, f'Problem resubmitted for solving! Task ID: {task.id}')
    
    return redirect('web:problem_detail', pk=pk)


def problem_delete(request, pk):
    """Delete a problem."""
    problem = get_object_or_404(Problem, pk=pk)
    
    if request.method == 'POST':
        problem.delete()
        messages.success(request, 'Problem deleted successfully')
        return redirect('web:problem_list')
    
    return render(request, 'web/problem_confirm_delete.html', {'problem': problem})
