from django.http.multipartparser import MultiPartParser
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    LoginSerializer,
    LogoutSerializer,
    CurrentUserSerializer,
    ProfileSerializer,
    UpdateProfileSerializer,
    UploadProfilePictureSerializer,
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer,
)
from services.user_services import UserServices
from services.auth_service import AuthService
from services.profile_service import ProfileService
from services.password_service import PasswordService
from apps.common.responses import ApiResponse

class RegisterAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = UserServices.register_user(request, serializer.validated_data)
        return ApiResponse.success(message="User registered successfully", data=UserSerializer(user).data, status_code=status.HTTP_201_CREATED)

class LoginAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = AuthService.login(request, serializer.validated_data["user"])
        return ApiResponse.success(message="Login successful", data=tokens, status_code=status.HTTP_200_OK)

class MeAPIView(APIView):
    def get(self, request):
        serializer = CurrentUserSerializer(request.user)
        return ApiResponse.success(message="user profile retrieved successfully.", data=serializer.data)

class LogoutAPIView(APIView):
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.logout(request, serializer.validated_data["refresh"])
        return ApiResponse.success(message="Logged out successfully.")

class ProfileAPIView(APIView):
    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return ApiResponse.success(data=serializer.data)

class UpdateProfileAPIView(APIView):
    def put(self, request):
        serializer = UpdateProfileSerializer(request.user, data=request.data,)
        serializer.is_valid(raise_exception=True)
        user = ProfileService.update_profile(request.user, serializer.validated_data)
        return ApiResponse.success(message="Profile updated successfully.", data=ProfileSerializer(user).data)

class UploadProfilePictureAPIView(APIView):
    parser_classes = [MultiPartParser]
    def post(self, request):
        serializer = UploadProfilePictureSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = ProfileService.upload_photo(request.user, serializer.validated_data["profile_picture"])
        return ApiResponse.success(message="Profile picture updated.", data=ProfileSerializer(user).data)

class DeleteProfilePictureAPIView(APIView):
    def delete(self, request):
        ProfileService.delete_photo(request.user)
        return ApiResponse.success(message="Profile picture removed.")

class ChangePasswordAPIView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PasswordService.change_password(request, request.user, serializer.validated_data["old_password"], serializer.validated_data["new_password"])
        return ApiResponse.success(message="password changed successfully.")

class ForgotPasswordAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PasswordService.forgot_password(serializer.validated_data["email"])
        return ApiResponse.success(message="if the email exists, a reset link have been sent.")

class ResetPasswordAPIView(APIView):
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PasswordService.reset_password(serializer.validated_data["token"], serializer.validated_data["password"])
        return ApiResponse.success(message="Password reset successfully.")

