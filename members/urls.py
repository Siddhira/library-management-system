from django.urls import path
from . import views

app_name = "members"

urlpatterns = [
    # Member List & Management
    path("", views.MemberListView.as_view(), name="member_list"),
    path("create/", views.MemberCreateView.as_view(), name="member_add"),
    path("<int:pk>/update/", views.MemberUpdateView.as_view(), name="member_update"),
    path("<int:pk>/delete/", views.MemberDeleteView.as_view(), name="member_delete"),

    # Separate Views for Students & Staff
    path("students/", views.StudentListView.as_view(), name="student_list"),
    path("staff/", views.StaffListView.as_view(), name="staff_list"),
]
