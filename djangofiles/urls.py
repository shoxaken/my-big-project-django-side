"""
URL configuration for djangofiles project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myfiles.views import (
    YonalishListAPIView, home, student_view, GroupListAPIView,
    StudentByGroupAPIView, AttendanceAPIView, ManagerStudentAPIView,
    AllGroupsListAPIView, ManagerLoginView, PaymentCreateAPIView,
    CreateTeacherAPIView, GroupCreateView, TeachersListAPIView, AllBranchesListAPIView,TeacherGroupsAPIView
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('student/', student_view, name='student'),
    path('api/v1/attendance/', AttendanceAPIView.as_view(), name='attendance'),
    path('api/v1/teacher-groups/', TeacherGroupsAPIView.as_view(), name='teacher-groups'),
    # JWT Login yo'llari
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/groups/create/', GroupCreateView.as_view(), name='group-create'),
    path('api/v1/groups/', GroupListAPIView.as_view()),
    path('api/v1/group-students/', StudentByGroupAPIView.as_view()),
    path('api/v1/yonalishlar/', YonalishListAPIView.as_view()),

    # Bu yerda StudentListAPIView o'rniga ManagerStudentAPIView ishlatamiz
    path('api/v1/studentlar/', ManagerStudentAPIView.as_view()),

    # --- MENEJER UCHUN YO'LLAR ---
    path('api/v1/manager/login/', ManagerLoginView.as_view(), name='manager-login'),
    path('api/v1/manager/all-groups/', AllGroupsListAPIView.as_view(), name='all-groups'),
    path('api/v1/manager/add-student/', ManagerStudentAPIView.as_view()),
    path('api/v1/manager/teachers/', TeachersListAPIView.as_view(), name='all-teachers'),
    path('api/v1/manager/all-students/', ManagerStudentAPIView.as_view(), name='all-students'),
    path('api/v1/manager/pay/', PaymentCreateAPIView.as_view(), name='payment-create'),
    path('api/v1/manager/create-teacher/', CreateTeacherAPIView.as_view(), name='create-teacher'),
    path('api/v1/manager/all-branches/', AllBranchesListAPIView.as_view(), name='all-branches'),
]
