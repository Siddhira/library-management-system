from pyexpat.errors import messages
from django.views import generic
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import DeleteView
from .models import Member
from .forms import MemberForm


# All Members
class MemberListView(LoginRequiredMixin, generic.ListView):
    model = Member
    template_name = "members/member_list.html"
    context_object_name = "members"
    ordering = ['-joined_at']


# Add Member
class MemberCreateView(LoginRequiredMixin, SuccessMessageMixin, generic.CreateView):
    model = Member
    form_class = MemberForm
    template_name = "members/member_form.html"
    success_url = reverse_lazy("members:member_list")
    success_message = "Member was created successfully!"


# Students only
class StudentListView(LoginRequiredMixin, generic.ListView):
    model = Member
    template_name = "members/student_list.html"
    context_object_name = "members"

    def get_queryset(self):
        return Member.objects.filter(membership_type='STUDENT').order_by('-joined_at')


# Staff only
class StaffListView(LoginRequiredMixin, generic.ListView):
    model = Member
    template_name = "members/staff_list.html"
    context_object_name = "members"

    def get_queryset(self):
        return Member.objects.filter(membership_type='STAFF').order_by('-joined_at')


# Update Member
class MemberUpdateView(LoginRequiredMixin, SuccessMessageMixin, generic.UpdateView):
    model = Member
    form_class = MemberForm
    template_name = "members/member_form.html"
    success_url = reverse_lazy("members:member_list")
    success_message = "Member was updated successfully!"


class MemberDeleteView(DeleteView):
    model = Member
    template_name = "members/member_confirm_delete.html"
    success_url = reverse_lazy("members:member_list")

    def delete(self, request, *args, **kwargs):
        response = super().delete(request, *args, **kwargs)
        messages.success(request, "✅ Member deleted successfully.")
        return response