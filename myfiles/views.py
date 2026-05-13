from django.shortcuts import render
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import Group as AuthGroup

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Yonalish, Student, Group, Attendance, Payment, Branch
from .serializers import (
    YonalishSerializer, StudentSerializer, GroupSerializer,
    AttendanceSerializer, StudentCreateSerializer, PaymentSerializer,
    UserSerializer, BranchSerializer
)


class TeacherGroupsAPIView(generics.ListAPIView):
    """ O'qituvchiga faqat o'ziga biriktirilgan guruhlarni ko'rsatuvchi API """
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        # 1. Agar foydalanuvchi o'qituvchi bo'lsa, faqat o'zinikini ko'radi
        if hasattr(user, 'role') and user.role == 'teacher':
            return Group.objects.filter(teacher=user)

        # 2. Agar foydalanuvchi menejer bo'lsa VA uning filiali bo'lsa
        elif hasattr(user, 'role') and user.role == 'manager':
            if user.branch:
                return Group.objects.filter(branch=user.branch)
            # Agar menejerga filial biriktirilmagan bo'lsa, xatolik bermaslik uchun hammasini qaytarish:
            return Group.objects.all()

            # 3. Superuser yoki Admin bo'lsa, hamma guruhlarni ko'radi
        if user.is_superuser or user.is_staff:
            return Group.objects.all()

        return Group.objects.none()
# Loyihangizdagi faol foydalanuvchi modelini olish
User = get_user_model()


class AllBranchesListAPIView(generics.ListAPIView):
    """
    Barcha filiallar ro'yxatini qaytaruvchi API
    """
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer
    permission_classes = [permissions.IsAuthenticated]  # Faqat login qilganlar ko'ra oladi


# --- UMUMIY QISM ---

def home(request):
    return render(request, 'index.html')


def student_view(request):  # Nomini 'student'dan 'student_view'ga o'zgartirdik (model bilan adashmaslik uchun)
    return render(request, 'students.html')


# --- MENEJER BO'LIMI ---

class ManagerLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)

        if user is not None:
            # Menejer yoki adminligini tekshirish
            if user.groups.filter(name='manager').exists() or user.is_staff:
                refresh = RefreshToken.for_user(user)
                return Response({
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                    'role': 'manager',
                    'name': user.username
                })
            return Response({"error": "Siz menejer emassiz!"}, status=status.HTTP_403_FORBIDDEN)
        return Response({"error": "Login yoki parol xato!"}, status=status.HTTP_401_UNAUTHORIZED)


class TeachersListAPIView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Hozircha filtrsiz hammani ko'raylik
        return User.objects.filter(role='teacher')

class CreateTeacherAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # 1. Huquqni tekshirish: Endi 'groups' emas, 'role' maydonini tekshiramiz
        if request.user.role != 'manager' and not request.user.is_staff:
            return Response({"error": "Sizda bunday huquq yo'q (Menejer emassiz)!"}, status=status.HTTP_403_FORBIDDEN)

        data = request.data
        try:
            # 2. O'qituvchi yaratish (Branch va Role bilan birga)
            user = User.objects.create_user(
                username=data.get('username'),
                password=data.get('password'),
                first_name=data.get('first_name', ''),
                last_name=data.get('last_name', ''),
                branch_id=data.get('branch'),  # React'dan kelayotgan filial ID si
                role='teacher'  # Rolini avtomatik 'teacher' qilamiz
            )

            # 3. Eski mantiq uchun groupga ham qo'shib qo'yamiz (ixtiyoriy)
            teacher_group, _ = AuthGroup.objects.get_or_create(name='teacher')
            user.groups.add(teacher_group)

            return Response({
                "message": f"O'qituvchi {user.username} muvaffaqiyatli yaratildi",
                "id": user.id
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": f"Xatolik yuz berdi: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)


class ManagerStudentAPIView(generics.ListCreateAPIView):
    queryset = Student.objects.all()
    serializer_class = StudentCreateSerializer
    permission_classes = [permissions.IsAuthenticated]


class AllGroupsListAPIView(generics.ListAPIView):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]


class PaymentCreateAPIView(generics.CreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]


class YonalishListAPIView(generics.ListCreateAPIView):
    queryset = Yonalish.objects.all()
    serializer_class = YonalishSerializer
    permission_classes = [AllowAny]
    authentication_classes = []


# --- O'QITUVCHI BO'LIMI ---

class GroupListAPIView(generics.ListCreateAPIView):
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Faqat o'qituvchining o'z guruhlari
        return Group.objects.filter(teacher=self.request.user)

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)


class GroupCreateView(generics.ListCreateAPIView):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    # Bu yerda ortiqcha metod bo'lishi shart emas


class StudentListAPIView(generics.ListCreateAPIView):
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # O'qituvchining o'z talabalari
        return Student.objects.filter(teacher=self.request.user)

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)


class StudentByGroupAPIView(generics.ListAPIView):
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        group_id = self.request.query_params.get('group_id')
        if group_id:
            # Faqat shu guruhdagi va o'qituvchiga tegishli talabalar
            return Student.objects.filter(group_id=group_id, group__teacher=self.request.user)
        return Student.objects.none()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['date'] = self.request.query_params.get('date')
        return context


class AttendanceAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = AttendanceSerializer(data=request.data)
        if serializer.is_valid():
            attendance, created = Attendance.objects.update_or_create(
                student=serializer.validated_data['student'],
                date=serializer.validated_data['date'],
                defaults={
                    'is_present': serializer.validated_data['is_present'],
                    'group': serializer.validated_data['group']
                }
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
