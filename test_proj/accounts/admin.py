from django.contrib import admin
from django import forms
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import ReadOnlyPasswordHashField
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from .models import TaskUser, BillingAddress

# admin.site.register(TaskUser)
admin.site.register(BillingAddress)
admin.site.register(Permission)
admin.site.register(ContentType)

class DateInput(forms.DateInput):
    input_type = 'date'


# class BillingAdressInline(admin.StackedInline):
class BillingAdressInline(admin.TabularInline):
    model = BillingAddress
    extra = 0
    max_num = 2
    fields = ('city', 'street', 'postal_code')


class TaskUserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField(label='Current password', help_text='Encrypted version of password')
    new_password1 = forms.CharField(
        label='New password',
        widget=forms.PasswordInput,
        required=False,
        help_text='Leave this field blank if you do not wish to change your password'
    )
    new_password2 = forms.CharField(
        label='Password confirmation',
        widget=forms.PasswordInput,
        required=False,
    )

    class Meta:
        model = TaskUser
        fields = '__all__'
        widgets = {
            'date_of_birth': DateInput()
        }


@admin.register(TaskUser)
class TaskUserAdmin(UserAdmin):
    inlines = [BillingAdressInline]
    list_display = ('email', 'phone_number', 'is_active')
    ordering = ('-date_joined',)
    form = TaskUserChangeForm

    fieldsets = (
        ('Personal data',
         {'fields': ('email', 'first_name', 'last_name', 'is_active', 'phone_number', 'date_of_birth', 'profile_picture')}),
        ('Password reset', {'fields': ('new_password1', 'new_password2'), 'classes': ('collapse',)}),
        ('Permissions',
         {'fields': ('is_staff', 'is_superuser', 'user_permissions', 'groups'), 'classes': ('collapse',)}),
    )
