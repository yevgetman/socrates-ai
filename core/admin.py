"""
Admin interface for the Solver-Critic framework.
"""
from django.contrib import admin
from .models import Problem, SolutionRound, Solution, ExecutionLog


@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = ['id', 'domain', 'status', 'created_at', 'completed_at']
    list_filter = ['status', 'domain', 'solver_provider', 'critic_provider']
    search_fields = ['description', 'domain']
    readonly_fields = ['id', 'created_at', 'started_at', 'completed_at']
    
    fieldsets = [
        ('Problem Details', {
            'fields': ['id', 'domain', 'description', 'constraints', 'inputs', 'required_outputs']
        }),
        ('Model Configuration', {
            'fields': [
                'solver_provider', 'solver_model',
                'critic_provider', 'critic_model',
                'referee_provider', 'referee_model',
                'use_referee', 'max_rounds', 'min_confidence'
            ]
        }),
        ('Execution Status', {
            'fields': ['status', 'created_at', 'started_at', 'completed_at', 'error_message']
        }),
    ]


@admin.register(SolutionRound)
class SolutionRoundAdmin(admin.ModelAdmin):
    list_display = ['id', 'problem', 'round_number', 'critic_confidence', 'critic_approved', 'created_at']
    list_filter = ['critic_approved', 'problem__domain']
    search_fields = ['problem__description', 'solver_reasoning', 'critic_feedback']
    readonly_fields = ['id', 'created_at']


@admin.register(Solution)
class SolutionAdmin(admin.ModelAdmin):
    list_display = ['id', 'problem', 'confidence_score', 'rounds_taken', 'created_at']
    search_fields = ['problem__description', 'final_answer', 'final_reasoning']
    readonly_fields = ['id', 'created_at']


@admin.register(ExecutionLog)
class ExecutionLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'level', 'problem', 'round', 'message_preview']
    list_filter = ['level', 'problem__domain']
    search_fields = ['message']
    readonly_fields = ['id', 'timestamp']
    
    def message_preview(self, obj):
        return obj.message[:100]
    message_preview.short_description = 'Message'
