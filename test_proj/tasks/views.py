from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import  ListView, CreateView
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from .models import Task
from .forms import TaskForm

@login_required
def task_list(request):
    tasks = []
    if request.user.is_superuser:
        tasks = Task.objects.all()
    else:
        tasks = Task.objects.filter(user=request.user)
    return render(request, 'tasks/task_list.html', {'tasks': tasks})

class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'
    raise_exception = True
    admin_only = False

    def get_queryset(self):
        if self.request.user.is_superuser and self.admin_only:
            return Task.objects.all()
        return Task.objects.filter(user=self.request.user)

class AdminTaskView(TaskListView):
    admin_only = True
    can_edit = False
    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data()
        context['can_edit'] = self.can_edit
        return context

class AdminFullPermissionsTaskView(AdminTaskView, PermissionRequiredMixin):
    permission_required = 'accounts.can_edit_or_delete_task'
    admin_only = True
    can_edit = True

class UserTaskView(TaskListView):
    pass

@login_required
@permission_required('accounts.can_add_new_tasks', raise_exception=True)
def create_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('task_list')
    else:
        form = TaskForm(user=request.user)
    return render(request, 'tasks/task_form.html', {'form': form})

@login_required
@permission_required('accounts.can_edit_or_delete_task', raise_exception=True)
def update_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user, instance=task)
        if form.is_valid():
            form.save()
            return redirect('task_list')
    else:
        form = TaskForm(instance=task, user=request.user)
    return render(request, 'tasks/task_update_form.html', {'form': form})

@login_required
@permission_required('accounts.can_edit_or_delete_task', raise_exception=True)
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})
