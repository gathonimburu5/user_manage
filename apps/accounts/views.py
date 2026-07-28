from rest_framework.parsers import MultiPartParser
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from .models import User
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
    UserListSerializer,
    UserDetailsSerializer,
    AdminCreateUserSerializer,
    AdminUpdateUserSerializer,
)
from services.user_services import UserServices, UserAdminServices
from services.auth_service import AuthService
from services.profile_service import ProfileService
from services.password_service import PasswordService
from apps.common.responses import ApiResponse
from drf_spectacular.utils import extend_schema

class RegisterAPIView(APIView):
    permission_classes = [AllowAny]
    @extend_schema( request=RegisterSerializer, responses={201: UserSerializer} )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = UserServices.register_user(request, serializer.validated_data)
        return ApiResponse.success(message="User registered successfully", data=UserSerializer(user).data, status_code=status.HTTP_201_CREATED)

class LoginAPIView(APIView):
    permission_classes = [AllowAny]
    @extend_schema(request=LoginSerializer, responses={201: None})
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = AuthService.login(request, serializer.validated_data["user"])
        return ApiResponse.success(message="Login successful", data=tokens, status_code=status.HTTP_200_OK)

class MeAPIView(APIView):
    @extend_schema(responses={200: CurrentUserSerializer})
    def get(self, request):
        serializer = CurrentUserSerializer(request.user)
        return ApiResponse.success(message="user profile retrieved successfully.", data=serializer.data)

class LogoutAPIView(APIView):
    @extend_schema(request=LogoutSerializer, responses={200: None})
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.logout(request, serializer.validated_data["refresh"])
        return ApiResponse.success(message="Logged out successfully.")

class ProfileAPIView(APIView):
    @extend_schema(responses={200: ProfileSerializer})
    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return ApiResponse.success(data=serializer.data)

class UpdateProfileAPIView(APIView):
    @extend_schema(request=UpdateProfileSerializer, responses={200: ProfileSerializer})
    def put(self, request):
        serializer = UpdateProfileSerializer(request.user, data=request.data,)
        serializer.is_valid(raise_exception=True)
        user = ProfileService.update_profile(request.user, serializer.validated_data)
        return ApiResponse.success(message="Profile updated successfully.", data=ProfileSerializer(user).data)

class UploadProfilePictureAPIView(APIView):
    parser_classes = [MultiPartParser]
    @extend_schema(request=UploadProfilePictureSerializer, responses={200: ProfileSerializer})
    def post(self, request):
        serializer = UploadProfilePictureSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = ProfileService.upload_photo(request.user, serializer.validated_data["profile_picture"])
        return ApiResponse.success(message="Profile picture updated.", data=ProfileSerializer(user).data)

class DeleteProfilePictureAPIView(APIView):
    @extend_schema(request=None, responses={200: None})
    def delete(self, request):
        ProfileService.delete_photo(request.user)
        return ApiResponse.success(message="Profile picture removed.")

class ChangePasswordAPIView(APIView):
    @extend_schema(request=ChangePasswordSerializer, responses={200: None})
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PasswordService.change_password(request, request.user, serializer.validated_data["old_password"], serializer.validated_data["new_password"])
        return ApiResponse.success(message="password changed successfully.")

class ForgotPasswordAPIView(APIView):
    permission_classes = [AllowAny]
    @extend_schema(request=ForgotPasswordSerializer, responses={200: None})
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PasswordService.forgot_password(serializer.validated_data["email"])
        return ApiResponse.success(message="if the email exists, a reset link have been sent.")

class ResetPasswordAPIView(APIView):
    @extend_schema(request=ResetPasswordSerializer, responses={200: None})
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PasswordService.reset_password(serializer.validated_data["token"], serializer.validated_data["password"])
        return ApiResponse.success(message="Password reset successfully.")

class UserListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: UserListSerializer(many=True)}, operation_id="users_list")
    def get(self, request):
        users = User.objects.filter(is_deleted=False).prefetch_related("roles")
        serializer = UserListSerializer(users, many=True)
        return ApiResponse.success(message="users retrieved successfully.", data=serializer.data)

    @extend_schema(request=AdminCreateUserSerializer, responses={201: UserDetailsSerializer}, operation_id="users_create")
    def post(self, request):
        serializer = AdminCreateUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = UserAdminServices.create_user(request, serializer.validated_data)
        return ApiResponse.success(message="user created successfully", data=UserDetailsSerializer(user).data, status_code=status.HTTP_201_CREATED)

class UserDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        return User.objects.filter(pk=pk, is_deleted=False,).prefetch_related("roles").first()

    @extend_schema(responses={200: UserDetailsSerializer}, operation_id="user_detail")
    def get(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return ApiResponse.error(message="user not found", status_code=status.HTTP_404_NOT_FOUND)
        serializer = UserDetailsSerializer(user)
        return ApiResponse.success(message="user retrieved successfully.", data=serializer.data)

    @extend_schema(request=AdminUpdateUserSerializer, responses={200: UserDetailsSerializer}, operation_id="user_update")
    def put(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return ApiResponse.error(message="user not found", status_code=status.HTTP_404_NOT_FOUND)
        serializer = AdminUpdateUserSerializer(user, data=request.data,)
        serializer.is_valid(raise_exception=True)
        user = UserAdminServices.update_user(user, request, serializer.validated_data)
        return ApiResponse.success(message="user updated successfully.", data=UserDetailsSerializer(user).data,)

    @extend_schema(request=None, responses={200: None}, operation_id="user_delete")
    def delete(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)
        UserAdminServices.soft_delete_user(request, user)
        return ApiResponse.success(message="user deleted successfully.")

class DeactivateUserAPIView(APIView):
    permission_classes = [IsAuthenticated]
    @extend_schema(request=None, responses={200: None}, operation_id="user_deactivate")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False,).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)
        UserAdminServices.deactivate_user(request, user)
        return ApiResponse.success(message="user deactivated successfully.")

class ActivateUserAPIViews(APIView):
    permission_classes = [IsAuthenticated]
    @extend_schema(request=None, responses={200: None}, operation_id="user_activate")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False,).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)
        UserAdminServices.activate_user(request, user)
        return ApiResponse.success(message="user activated successfully.")

class LockUserAPIView(APIView):
    permission_classes = [IsAuthenticated]
    @extend_schema(request=None, responses={200: None}, operation_id="user_locked")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)
        UserAdminServices.lock_user(request, user)
        return ApiResponse.success(message="user locked successfully.")

class UnlockUserAPIView(APIView):
    permission_classes = [IsAuthenticated]
    @extend_schema(request=None, responses={200: None}, operation_id="user_unlocked")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)
        UserAdminServices.unlock_user(request, user)
        return ApiResponse.success(message="user unlocked successfully.")



