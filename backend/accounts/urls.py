from django.urls import path
from .views import SignUpView, VerifyEmailView, SignInView, RefreshTokenView, UserProfileView

urlpatterns = [
	path("signup/", SignUpView.as_view(), name = "signup"),
	path("signin/", SignInView.as_view(), name = "signin"),
	path("verify-email/<uuid:token>/", VerifyEmailView.as_view(), name = "verify email"),
	path("token/refresh/", RefreshTokenView.as_view(), name = "token refresh"),
	path("me/", UserProfileView.as_view(), name = "user profile"),
]
