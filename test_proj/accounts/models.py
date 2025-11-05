from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone

# Create your models here.
class TaskUserManager(BaseUserManager):
    def create_user(self, email, phone_number, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field is mandatory.')
        if not phone_number:
            raise ValueError('The Phone number field is mandatory.')
        
        email = self.normalize_email(email)
        user = self.model(email=email, phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuer must have "is_staff=True"')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuer must have "is_superuser=True"')
        
        return self.create_user(email, phone_number, password, **extra_fields)
    
        
class TaskUser(AbstractBaseUser, PermissionsMixin):
    email = models.CharField(unique=True, verbose_name='Email address')
    phone_number = models.CharField(max_length=10, unique=True, verbose_name='Phone number')
    first_name = models.CharField(max_length=30, blank=True, verbose_name='Name')
    last_name = models.CharField(max_length=50, blank=True, verbose_name='Surname')
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date of birth")
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    is_staff = models.BooleanField(default=False, verbose_name='Staff')
    is_active = models.BooleanField(default=True, verbose_name='Active')
    date_joined = models.DateTimeField(auto_now_add=True, verbose_name='Registration date')
    prefered_language =models.CharField(max_length=10, choices=[
        ('en-GB', 'English (UK)n')
    ], default='en-GB', verbose_name='Language')



    objects = TaskUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['phone_number']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        permissions = [
            ('can_add_new_tasks', 'Can create new tasks'),
            ('can_delete_tasks', 'Can delete tasks'),
        ]

    def __str__(self):
        return self.email
    
    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def get_full_name(self):
        return self.full_name
class BillingAddress(models.Model):
    user = models.ForeignKey(TaskUser, on_delete=models.CASCADE, related_name='adresses')
    city = models.CharField(max_length=100, verbose_name='City')
    street = models.CharField(max_length=150, verbose_name='Street')
    postal_code = models.CharField(max_length=10, verbose_name='Post Code')

    class Meta:
        verbose_name = 'Billing Address'
        verbose_name_plural = 'Billing Addresses'

    def __str__(self):
        return f'{self.city}, {self.street}'

