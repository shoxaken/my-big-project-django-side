from rest_framework import serializers
from .models import Yonalish, Student, Payment, Group, Attendance
from datetime import date
from django.contrib.auth.models import User
# serializers.py ichida
from .models import Branch # Branch modelini import qilishni unutmang

class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = '__all__' # Hamma ustunlarni (id, name va h.k.) oladi
#teacherni korish uchun
# serializers.py faylida
# serializers.py
# serializers.py
from django.contrib.auth.models import User
from rest_framework import serializers

class UserSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)
    date_joined = serializers.DateTimeField(read_only=True)
    role = serializers.CharField(read_only=True)
    def to_representation(self, instance):
        # Bu metod munosabatlardagi (meta) xatolikni chetlab o'tishga yordam beradi
        return {
            'id': instance.id,
            'username': instance.username,
            'first_name': instance.first_name,
            'last_name': instance.last_name,
            'date_joined': instance.date_joined,
            'role': instance.role,
        }
# 1. Yo'nalishlar uchun
class YonalishSerializer(serializers.ModelSerializer):
    class Meta:
        model = Yonalish
        fields = '__all__'


# 2. Guruhlar uchun
class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        # SHU YERNI TEKSHIRING: hamma maydonlar ro'yxatda bo'lishi kerak
        fields = ['id', 'branch', 'name', 'teacher', 'yonalish']

# 3. To'lovlar (Payment) uchun
class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'


# 4. Davomat (Attendance) uchun
class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ['student', 'group', 'date', 'is_present']


# 5. ASOSIY STUDENT SERIALIZER (Billing, Attendance va Manager uchun)
class StudentSerializer(serializers.ModelSerializer):
    # Qo'shimcha maydonlar
    group_name = serializers.CharField(source='group.name', read_only=True)
    is_paid_this_month = serializers.SerializerMethodField()
    absent_count = serializers.SerializerMethodField()
    status_today = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            'id', 'group', 'group_name', 'name', 'surname', 'age', 'date',
            'course', 'field', 'parent_phone', 'student_phone', 'tuition_fee',
            'is_paid_this_month', 'absent_count', 'status_today'
        ]

    # TO'LOV HOLATINI TEKSHIRISH (Billing uchun eng muhimi!)
    def get_is_paid_this_month(self, obj):
        from datetime import date
        today = date.today()
        # To'lov modelidan tekshirish mantiqi...
        return Payment.objects.filter(
            student=obj,
            date__month=today.month,
            date__year=today.year
        ).exists()

    # DAVOMATLAR SONINI HISOBALSH
    def get_absent_count(self, obj):
        return Attendance.objects.filter(student=obj, is_present=False).count()

    # BUGUNGI DAVOMAT HOLATI
    def get_status_today(self, obj):
        request = self.context.get('request')
        target_date = None
        if request:
            target_date = request.query_params.get('date')

        if target_date:
            att = Attendance.objects.filter(student=obj, date=target_date).first()
            if att:
                return "present" if att.is_present else "absent"
        return "none"

    # YOSHNI VALIDATSIYA QILISH
    def validate_age(self, value):
        if value < 5 or value > 70:
            raise serializers.ValidationError("Yosh chegarasi noto'g'ri!")
        return value


# 6. O'QUVCHI QO'SHISH UCHUN (Ixtiyoriy, agar alohida kerak bo'lsa)
class StudentCreateSerializer(serializers.ModelSerializer):
    # Bu qatorni qo'shing
    is_paid_this_month = serializers.SerializerMethodField()

    class Meta:
        model = Student
        # Fields ro'yxatiga 'is_paid_this_month' ni ham qo'shib qo'ying
        fields = ['id', 'branch', 'group', 'name', 'surname', 'age', 'date', 'course', 'field',
                  'parent_phone', 'student_phone', 'tuition_fee', 'is_paid_this_month']

    # Va bu mantiqni ham qo'shing
    def get_is_paid_this_month(self, obj):
        from datetime import date
        from .models import Payment
        today = date.today()
        return Payment.objects.filter(
            student=obj,
            date__month=today.month,
            date__year=today.year
        ).exists()


# o'qituvchi qoshish
from django.contrib.auth.models import User
from rest_framework import serializers

class TeacherCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password', 'first_name', 'last_name']
        extra_kwargs = {'password': {'write_only': True}} # Parol faqat yozish uchun, qaytib chiqmaydi

    def create(self, validated_data):
        # Parolni shifrlab saqlash uchun create_user ishlatamiz
        user = User.objects.create_user(**validated_data)
        return user
