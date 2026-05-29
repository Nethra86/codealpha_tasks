from django.contrib import admin
from .models import Project, Task, TaskComment

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name','owner','task_count','created_at']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title','project','assigned_to','priority','status','due_date']
    list_filter = ['status','priority']

@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ['author','task','created_at']
