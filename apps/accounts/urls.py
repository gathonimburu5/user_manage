from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterAPIView,
    LoginAPIView,
    MeAPIView,
    LogoutAPIView,
    ProfileAPIView,
    UpdateProfileAPIView,
    UploadProfilePictureAPIView,
    DeleteProfilePictureAPIView,
    ChangePasswordAPIView,
    ForgotPasswordAPIView,
    ResetPasswordAPIView
)

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("login/", LoginAPIView.as_view(), name="login"),
    path("me/", MeAPIView.as_view(), name="me"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", LogoutAPIView.as_view(), name="logout"),
    path("profile/", ProfileAPIView.as_view()),
    path("profile/update/", UpdateProfileAPIView.as_view()),
    path("profile/upload-photo/", UploadProfilePictureAPIView.as_view()),
    path("profile/photo/", DeleteProfilePictureAPIView.as_view()),
    path("change-password/", ChangePasswordAPIView.as_view()),
    path("forgot-password/", ForgotPasswordAPIView.as_view()),
    path("reset-password/", ResetPasswordAPIView.as_view()),
]
