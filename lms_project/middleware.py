from django.shortcuts import redirect
from django.urls import reverse
from django.conf import settings


class LoginRequiredMiddleware:
    """
    Custom middleware to restrict access to specific apps
    unless the user is logged in.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info.lstrip('/')

        # Allow public pages (login, register, admin, static, media)
        if (
            not request.user.is_authenticated
            and not path.startswith("accounts/login")
            and not path.startswith("accounts/register")
            and not path.startswith("admin")
            and not path.startswith("static")
            and not path.startswith("media")
            and (
                path.startswith("books")  # protect Books app
                or path.startswith("members")  # protect Members app
                or path.startswith("transactions")  # protect Transactions app
            )
        ):
            # Convert 'accounts:login' (name) → '/accounts/login/' (URL)
            login_url = reverse(settings.LOGIN_URL)
            return redirect(f"{login_url}?next=/{path}")

        return self.get_response(request)
