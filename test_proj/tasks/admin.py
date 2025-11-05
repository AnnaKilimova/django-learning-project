from django.contrib import admin
from .models import Task, BillingAddress
# Register your models here.

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'is_completed', 'deadline', 'created_at', 'user']
    list_filter = ['is_completed', 'category', 'user']

admin.site.register(BillingAddress)
