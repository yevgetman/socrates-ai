"""
Serializers for REST API.
"""
from rest_framework import serializers
from core.models import Problem, SolutionRound, Solution, ExecutionLog


class ProblemCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new problem."""
    
    class Meta:
        model = Problem
        fields = [
            'domain', 'description', 'constraints', 'inputs', 'required_outputs',
            'solver_provider', 'solver_model', 'critic_provider', 'critic_model',
            'referee_provider', 'referee_model', 'use_referee', 'max_rounds', 'min_confidence'
        ]
    
    def validate(self, data):
        """Validate provider names."""
        valid_providers = ['openai', 'anthropic', 'gemini']
        
        for field in ['solver_provider', 'critic_provider', 'referee_provider']:
            if field in data and data[field] not in valid_providers:
                raise serializers.ValidationError({
                    field: f"Invalid provider. Must be one of: {', '.join(valid_providers)}"
                })
        
        return data


class ProblemSerializer(serializers.ModelSerializer):
    """Serializer for problem details."""
    
    class Meta:
        model = Problem
        fields = '__all__'
        read_only_fields = ['id', 'status', 'created_at', 'started_at', 'completed_at', 'error_message']


class SolutionRoundSerializer(serializers.ModelSerializer):
    """Serializer for solution rounds."""
    
    class Meta:
        model = SolutionRound
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class SolutionSerializer(serializers.ModelSerializer):
    """Serializer for final solutions."""
    
    class Meta:
        model = Solution
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class ExecutionLogSerializer(serializers.ModelSerializer):
    """Serializer for execution logs."""
    
    class Meta:
        model = ExecutionLog
        fields = '__all__'
        read_only_fields = ['id', 'timestamp']


class ProblemDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer with related data."""
    
    rounds = SolutionRoundSerializer(many=True, read_only=True)
    solution = SolutionSerializer(read_only=True)
    logs = ExecutionLogSerializer(many=True, read_only=True)
    
    class Meta:
        model = Problem
        fields = '__all__'
        read_only_fields = ['id', 'status', 'created_at', 'started_at', 'completed_at', 'error_message']
