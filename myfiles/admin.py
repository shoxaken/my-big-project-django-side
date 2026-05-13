from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Yonalish, Student, Group, Attendance, Payment, Branch
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

# myfiles/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User  # Model endi o'z joyidan (models.py dan) kelyapti


@admin.register(User)
class MyUserAdmin(BaseUserAdmin):
    # Jadvalda ko'rinadigan ustunlar
    list_display = ('id', 'username', 'role', 'branch', 'is_staff')

    # Tahrirlash sahifasida branch va role ni ko'rsatish
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Qo\'shimcha ma\'lumotlar', {'fields': ('role', 'branch')}),
    )

    # Yangi user qo'shish sahifasida ko'rsatish
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Qo\'shimcha ma\'lumotlar', {'fields': ('role', 'branch')}),
    )
# 2. Branch (Filiallar)
@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('name', 'latitude', 'longitude', 'created_at')

# 3. Yo'nalishlar (Kurslar)
@admin.register(Yonalish)
class AdminYonalish(admin.ModelAdmin):
    list_display = ('id', 'nomi')
    search_fields = ('nomi',)

# 4. O'quv guruhlari (Student Groups)
@admin.register(Group)
class AdminGuruh(admin.ModelAdmin):
    list_display = ('id', 'name', 'teacher', 'yonalish')
    list_filter = ('yonalish', 'teacher')
    search_fields = ('name',)

# 5. Talabalar
@admin.register(Student)
class AdminStudent(admin.ModelAdmin):
    list_display = ('id', 'name', 'surname', 'student_phone', 'field', 'course', 'tuition_fee')
    search_fields = ('name', 'surname', 'student_phone')
    list_filter = ('group', 'field')

# 6. Davomat
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'group', 'date', 'is_present')
    list_filter = ('date', 'group', 'is_present')
    search_fields = ('student__name', 'student__surname', 'group__name')
    date_hierarchy = 'date'

# 7. To'lovlar
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'amount', 'date', 'comment')
    list_filter = ('date',)
    search_fields = ('student__name', 'student__surname')