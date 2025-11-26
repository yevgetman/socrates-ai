"""
Forms for the web interface.
"""
from django import forms
from core.models import Problem


class ProblemForm(forms.ModelForm):
    """Form for creating a new problem."""
    
    DOMAIN_CHOICES = [
        ('', 'Select a domain...'),
        ('math', 'Mathematics'),
        ('physics', 'Physics'),
        ('chemistry', 'Chemistry'),
        ('economics', 'Economics'),
        ('code', 'Code/Programming'),
        ('logic', 'Logic & Reasoning'),
        ('other', 'Other'),
    ]
    
    PROVIDER_CHOICES = [
        ('openai', 'OpenAI GPT-4'),
        ('anthropic', 'Anthropic Claude'),
        ('gemini', 'Google Gemini'),
    ]
    
    domain = forms.ChoiceField(
        choices=DOMAIN_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=True
    )
    
    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 6,
            'placeholder': 'Describe the problem in detail...'
        }),
        required=True
    )
    
    constraints = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Any constraints or special requirements (optional)...'
        }),
        required=False
    )
    
    solver_provider = forms.ChoiceField(
        choices=PROVIDER_CHOICES,
        initial='openai',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Solver Model Provider'
    )
    
    critic_provider = forms.ChoiceField(
        choices=PROVIDER_CHOICES,
        initial='anthropic',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Critic Model Provider'
    )
    
    referee_provider = forms.ChoiceField(
        choices=PROVIDER_CHOICES,
        initial='openai',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Referee Model Provider'
    )
    
    use_referee = forms.BooleanField(
        initial=True,
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Use Referee for final validation'
    )
    
    max_rounds = forms.IntegerField(
        initial=3,
        min_value=1,
        max_value=10,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label='Maximum Solver-Critic Rounds'
    )
    
    min_confidence = forms.FloatField(
        initial=0.75,
        min_value=0.0,
        max_value=1.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.05'}),
        label='Minimum Confidence Threshold'
    )
    
    class Meta:
        model = Problem
        fields = [
            'domain', 'description', 'constraints',
            'solver_provider', 'critic_provider', 'referee_provider',
            'use_referee', 'max_rounds', 'min_confidence'
        ]
