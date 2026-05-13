from django.db import models
from django.contrib.auth.models import AbstractUser


from django.db import models
from django.contrib.auth.models import AbstractUser

class Branch(models.Model):
    name = models.CharField(max_length=255, verbose_name="Filial nomi")
    address = models.CharField(max_length=500, blank=True, null=True)
    # Yangi maydonlar:
    latitude = models.DecimalField(max_digits=22, decimal_places=16, blank=True, null=True)
    longitude = models.DecimalField(max_digits=22, decimal_places=16, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class User(AbstractUser):
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    ROLE_CHOICES = (
        ('superadmin', 'Super Admin'),
        ('manager', 'Manager'),
        ('teacher', 'Teacher'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='manager')

    # BU QISMNI ALBATTA QO'SHING (Xatolikni yo'qotish uchun):
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_user_groups', # Nomini o'zgartirdik
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_user_permissions', # Nomini o'zgartirdik
        blank=True
    )
class Yonalish(models.Model):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE ,null=True, blank=True)
    nomi = models.CharField(max_length=50)

    def __str__(self):
        return self.nomi


class Group(models.Model):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE,null=True, blank=True)
    name = models.CharField(max_length=100)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='teacher_groups')
    yonalish = models.ForeignKey(Yonalish, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name


class Student(models.Model):
    # MUHIM: Har bir o'quvchi filialga ham biriktirilishi shart
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE,null=True, blank=True)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='students', null=True, blank=True)
    name = models.CharField(max_length=100)
    surname = models.CharField(max_length=100)
    age = models.IntegerField()
    date = models.DateField()
    course = models.IntegerField()
    field = models.CharField(max_length=100)
    parent_phone = models.CharField(max_length=20, default='')
    student_phone = models.CharField(max_length=20, default='')
    tuition_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.name} {self.surname}"


class Payment(models.Model):
    # MUHIM: Filial bo'yicha hisobot olish uchun
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE,null=True, blank=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(auto_now_add=True)
    comment = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.student.name} - {self.amount} so'm"


class Attendance(models.Model):
    # MUHIM: Davomatni ham ajratib olish uchun
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE,null=True, blank=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    date = models.DateField()
    is_present = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'date')