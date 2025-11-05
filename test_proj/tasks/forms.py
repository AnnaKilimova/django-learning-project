from django import forms
from .models import Task
from categories.models import Category
from datetime import datetime, timezone
from django.core.exceptions import ValidationError

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'category', 'deadline', 'is_completed']
        widgets = {
            'title': forms.TelInput(attrs={'placeholder': 'Enter the name of the task', 'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'deadline': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        }
        labels = {
            'title': "Task's name",
            'category': "Category",
            'is_completed': "Executed",
            'deadline': "Deadline"
        }
        help_texts = {
            'title': "Enter a short name for the task",
        }
        error_messages = {
            'title': {
                'required': "The task title is mandatory",
            }
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.user = user  # ← сохраняем в self
        if user:
            if user.is_superuser:
                self.fields['category'].queryset = Category.objects.all()
            else:
                self.fields['category'].queryset = Category.objects.filter(user=user)
            self.fields['category'].empty_label = "No categories"
        self.initial['user'] = user
        if not self.instance.pk:
            self.initial['deadline'] = datetime.now().strftime('%Y-%m-%dT%H:%M')


    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 3:
            raise ValidationError('The task name must consist of more than 2 characters')

        # user = getattr(self, 'user', None)
        user = self.instance.user if self.instance.pk else self.initial.get('user')

        if user and Task.objects.filter(user=user, title=title).exclude(pk=self.instance.pk).exists():
            raise ValidationError('A task with this name already exists')

        return title

    def clean_deadline(self):
        deadline = self.cleaned_data.get('deadline')
        if deadline and deadline < datetime.now().replace(tzinfo=timezone.utc):
            raise ValidationError("The deadline cannot be in the past")
        return deadline

    def clean(self):
        cleaned_data = super().clean()
        return cleaned_data