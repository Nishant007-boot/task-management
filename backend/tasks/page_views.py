from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import TaskForm
from .models import Task


def task_dashboard(request, task_id=None):
    editing_task = get_object_or_404(Task, pk=task_id) if task_id else None

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=editing_task)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Task updated successfully.' if editing_task else 'Task added successfully.',
            )
            return redirect('home')
    else:
        form = TaskForm(instance=editing_task)

    all_tasks = Task.objects.all()
    filter_status = request.GET.get('status', 'all')
    if filter_status == 'pending':
        tasks = all_tasks.filter(is_completed=False)
    elif filter_status == 'completed':
        tasks = all_tasks.filter(is_completed=True)
    else:
        filter_status = 'all'
        tasks = all_tasks

    context = {
        'tasks': tasks,
        'form': form,
        'editing_task': editing_task,
        'filter_status': filter_status,
        'total_count': all_tasks.count(),
        'pending_count': all_tasks.filter(is_completed=False).count(),
        'completed_count': all_tasks.filter(is_completed=True).count(),
    }
    return render(request, 'index.html', context)


@require_POST
def toggle_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    task.is_completed = not task.is_completed
    task.save(update_fields=['is_completed'])
    messages.success(request, 'Task status updated.')
    return redirect('home')


@require_http_methods(['GET', 'POST'])
def delete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully.')
        return redirect('home')
    return render(request, 'confirm_delete.html', {'task': task})
