from django.urls import path
from .views import task_list, create_task, update_task, delete_task, UserTaskView, AdminTaskView, AdminFullPermissionsTaskView

urlpatterns = [
    path('', task_list, name='task_list'),
    path('list/', task_list, name='task_list'),
    path('create/', create_task, name='create_task'),
    path('<int:task_id>/update/', update_task, name='update_task'),
    path('<int:task_id>/delete/', delete_task, name='delete_task'),
    path('list_users/', UserTaskView.as_view(), name='tasks_list_cbv'),
    path('list_admin/', AdminTaskView.as_view(), name='tasks_list_admin_cbv'),
    path('full_list_permissions/', AdminFullPermissionsTaskView.as_view(), name='full_list_permissions')

]