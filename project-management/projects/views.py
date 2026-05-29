from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project, Task, TaskComment
from .forms import ProjectForm, TaskForm, TaskCommentForm

@login_required
def dashboard(request):
    projects = Project.objects.filter(members=request.user) | Project.objects.filter(owner=request.user)
    projects = projects.distinct()
    my_tasks = Task.objects.filter(assigned_to=request.user).exclude(status='done')[:5]
    return render(request, 'projects/dashboard.html', {'projects': projects, 'my_tasks': my_tasks})

@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            form.save_m2m()
            messages.success(request, f'Project "{project.name}" created!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'New Project'})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    tasks_todo = project.tasks.filter(status='todo')
    tasks_inprogress = project.tasks.filter(status='in_progress')
    tasks_done = project.tasks.filter(status='done')
    return render(request, 'projects/project_detail.html', {
        'project': project,
        'tasks_todo': tasks_todo,
        'tasks_inprogress': tasks_inprogress,
        'tasks_done': tasks_done,
    })

@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated!')
            return redirect('project_detail', pk=pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'Edit Project'})

@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    project.delete()
    messages.info(request, 'Project deleted.')
    return redirect('dashboard')

@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, project=project)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.save()
            messages.success(request, f'Task "{task.title}" created!')
            return redirect('project_detail', pk=project_pk)
    else:
        form = TaskForm(project=project)
    return render(request, 'projects/task_form.html', {'form': form, 'project': project, 'title': 'New Task'})

@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    comment_form = TaskCommentForm()
    if request.method == 'POST':
        comment_form = TaskCommentForm(request.POST)
        if comment_form.is_valid():
            c = comment_form.save(commit=False)
            c.task = task
            c.author = request.user
            c.save()
            return redirect('task_detail', pk=pk)
    return render(request, 'projects/task_detail.html', {'task': task, 'comment_form': comment_form})

@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task, project=task.project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated!')
            return redirect('task_detail', pk=pk)
    else:
        form = TaskForm(instance=task, project=task.project)
    return render(request, 'projects/task_form.html', {'form': form, 'project': task.project, 'title': 'Edit Task'})

@login_required
def task_status_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    status = request.POST.get('status')
    if status in ['todo','in_progress','done']:
        task.status = status
        task.save()
    return redirect('project_detail', pk=task.project.pk)

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project_pk = task.project.pk
    task.delete()
    messages.info(request, 'Task deleted.')
    return redirect('project_detail', pk=project_pk)
