from django.core.validators import RegexValidator
from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser, PermissionsMixin
from django.conf import settings


class CustomUserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError("Phone_number kiritilishi shart")
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password, **extra_fields):
        extra_fields.setdefault('is_admin', True)
        extra_fields.setdefault('is_staff', True)

        if extra_fields.get('is_admin') is not True:
            raise ValueError("Superuser is_admin = True bo'lishi kerak")
        if extra_fields.get('is_staff') is not True:
            raise ValueError("Superuser is_staff = True bo'lishi kerak")

        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    phone_regex = RegexValidator(
        regex=r'^\+9989\d{8}$',
        message="Telefon raqam tog'ri formatda bo'lishi kerak"
    )
    phone_number = models.CharField(max_length=13, unique=True)
    sms_kod = models.CharField(max_length=4, null=True, blank=True)
    password = models.CharField(max_length=128)  # uzunlik qo‘ydim
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_teacher = models.BooleanField(default=False)
    is_student = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []

    def __str__(self):
        return f"{self.email} - {self.phone_number}"

    @property
    def is_superuser(self):
        return self.is_admin



class Student(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile"
    )
    faculty = models.CharField(max_length=100)
    group = models.CharField(max_length=50)

    def __str__(self):
        return f"Student: {self.user.phone_number}"


class Teacher(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teacher_profile"
    )
    subject = models.CharField(max_length=100)
    experience = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Teacher: {self.user.phone_number}"
