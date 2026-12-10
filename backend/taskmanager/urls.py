from django.contrib import admin
from django.urls import path, include
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from tasks import page_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', page_views.task_dashboard, name='home'),
    path('tasks/<int:task_id>/edit/', page_views.task_dashboard, name='task_edit'),
    path('tasks/<int:task_id>/toggle/', page_views.toggle_task, name='task_toggle'),
    path('tasks/<int:task_id>/delete/', page_views.delete_task, name='task_delete'),
    path('api/tasks/', include('tasks.urls')),
] + staticfiles_urlpatterns()
