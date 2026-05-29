from django import forms
from django.contrib.auth.models import User
from .models import Project, Task, TaskComment

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name','description','members']
        widgets = {
            'description': forms.Textarea(attrs={'rows':3}),
            'members': forms.CheckboxSelectMultiple(),
        }

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title','description','assigned_to','priority','status','due_date']
        widgets = {
            'description': forms.Textarea(attrs={'rows':3}),
            'due_date': forms.DateInput(attrs={'type':'date'}),
        }

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        if project:
            members = list(project.members.all()) + [project.owner]
            self.fields['assigned_to'].queryset = User.objects.filter(id__in=[u.id for u in members])

class TaskCommentForm(forms.ModelForm):
    content = forms.CharField(widget=forms.TextInput(attrs={'placeholder':'Add a comment...'}), label='')
    class Meta:
        model = TaskComment
        fields = ['content']
