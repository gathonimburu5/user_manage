from rest_framework.parsers import MultiPartParser
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from .models import User, Role, Permission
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
    RoleSerializer,
    RoleCreateSerializer,
    RoleUpdateSerializer,
    PermissionSerializer,
    AssignRoleSerializer,
)
from services.user_services import UserServices, UserAdminServices
from services.authorization_service import AuthorizationService
from services.auth_service import AuthService
from services.profile_service import ProfileService
from services.password_service import PasswordService
from services.rbac_service import RBACService
from .permissions import HasPermission
from apps.common.responses import ApiResponse
from drf_spectacular.utils import extend_schema
from apps.common.pagination import StandardPagination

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
    permission_classes = [HasPermission]
    permission_codes = {
        "GET":"users.view",
        "POST":"users.create"
    }
    pagination_class = StandardPagination

    @extend_schema(responses={200: UserListSerializer(many=True)}, operation_id="users_list")
    def get(self, request):
        search = request.query_params.get("search")
        is_active = request.query_params.get("is_active")
        is_locked = request.query_params.get("is_locked")
        ordering  = request.query_params.get("ordering", "-created_at")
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
    permission_classes = [HasPermission]
    permission_codes = {
        "GET": "users.view",
        "PUT": "users.update",
        "PATCH": "users.update",
        "DELETE": "users.delete",
    }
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

        if not AuthorizationService.can_manage_user(request.user, user):
            return ApiResponse.error(message="You are not authorized to manage this user.", status_code=status.HTTP_403_FORBIDDEN)

        serializer = AdminUpdateUserSerializer(user, data=request.data,)
        serializer.is_valid(raise_exception=True)
        user = UserAdminServices.update_user(user, request, serializer.validated_data)
        return ApiResponse.success(message="user updated successfully.", data=UserDetailsSerializer(user).data,)

    @extend_schema(request=None, responses={200: None}, operation_id="user_delete")
    def delete(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)

        if not AuthorizationService.can_manage_user(request.user, user):
            return ApiResponse.error(message="You are not authorized to delete this user.", status_code=status.HTTP_403_FORBIDDEN)

        UserAdminServices.soft_delete_user(request, user)
        return ApiResponse.success(message="user deleted successfully.", status_code=status.HTTP_200_OK)

class DeactivateUserAPIView(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "PATCH": "users.deactivate"
    }

    @extend_schema(request=None, responses={200: None}, operation_id="user_deactivate")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False,).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)

        if not AuthorizationService.can_manage_user(request.user, user):
            return ApiResponse.error(message="You are not authorized to deactivate this user", status_code=status.HTTP_403_FORBIDDEN)

        UserAdminServices.deactivate_user(request, user)
        return ApiResponse.success(message="user deactivated successfully.")

class ActivateUserAPIViews(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "PATCH": "users.activate"
    }

    @extend_schema(request=None, responses={200: None}, operation_id="user_activate")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False,).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)

        if not AuthorizationService.can_manage_user(request.user, user):
            return ApiResponse.error(message="You are not authorized to activate this user", status_code=status.HTTP_403_FORBIDDEN)

        UserAdminServices.activate_user(request, user)
        return ApiResponse.success(message="user activated successfully.")

class LockUserAPIView(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "PATCH": "users.lock"
    }

    @extend_schema(request=None, responses={200: None}, operation_id="user_locked")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)

        if not AuthorizationService.can_manage_user(request.user, user):
            return ApiResponse.error(message="You are not authorized to lock this user", status_code=status.HTTP_403_FORBIDDEN)

        UserAdminServices.lock_user(request, user)
        return ApiResponse.success(message="user locked successfully.")

class UnlockUserAPIView(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "PATCH": "users.unlock"
    }

    @extend_schema(request=None, responses={200: None}, operation_id="user_unlocked")
    def patch(self, request, pk):
        user = User.objects.filter(pk=pk, is_deleted=False).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)

        if not AuthorizationService.can_manage_user(request.user, user):
            return ApiResponse.error(message="You are not authorized to unlock this user", status_code=status.HTTP_403_FORBIDDEN)

        UserAdminServices.unlock_user(request, user)
        return ApiResponse.success(message="user unlocked successfully.")

class RoleListCreateAPIView(APIView):
    permission_classes = [HasPermission]
    permission_code = {
        "GET": "roles.view",
        "POST": "roles.create",
    }

    @extend_schema(responses={200: RoleSerializer(many=True)}, operation_id="roles")
    def get(self, request):
        roles = Role.objects.filter(is_active=True).prefetch_related("permissions")
        serializer = RoleSerializer(roles, many=True)
        return ApiResponse.success(message="Roles retrieved successfully.", data=serializer.data)

    @extend_schema(request=RoleCreateSerializer, responses={200: RoleSerializer}, operation_id="role_create")
    def post(self, request):
        serializer = RoleCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role = RBACService.create_role(**serializer.validated_data)
        return ApiResponse.success(message="role created successfully.", data=RoleSerializer(role).data, status_code=status.HTTP_201_CREATED)

class RoleDetailAPIView(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "GET": "roles.view",
        "PUT": "roles.update",
        "PATCH": "roles.update",
        "DELETE": "roles.delete"
    }

    def get_roles(self, pk):
        return Role.objects.filter(pk=pk).prefetch_related("permissions").first()

    @extend_schema(responses={200: RoleSerializer}, operation_id="role-detail")
    def get(self, request, pk):
        role = self.get_roles(pk)
        if not role:
            return ApiResponse.error(message="role not found.", status_code=status.HTTP_404_NOT_FOUND)
        return ApiResponse.success(data=RoleSerializer(role).data,)

    @extend_schema(request=RoleUpdateSerializer, responses={200: RoleSerializer}, operation_id="role_update")
    def put(self, request, pk):
        role = self.get_roles(pk)
        if not role:
            return ApiResponse.error(message="role not found.", status_code=status.HTTP_404_NOT_FOUND)
        if role.is_system:
            return ApiResponse.error(message="system role cannot be modified.", status_code=status.HTTP_403_FORBIDDEN)
        if not AuthorizationService.can_modify_role(request.user, role):
            return ApiResponse.error(message="You cannot modify a role equal to or higher than your own privilege level.", status_code=status.HTTP_403_FORBIDDEN)
        serializer = RoleUpdateSerializer(role, data=request.data)
        serializer.is_valid(raise_exception=True)
        role = RBACService.update_role(role, **serializer.validated_data)
        return ApiResponse.success(message="role updated successfully.", data=RoleSerializer(role).data, status_code=status.HTTP_200_OK)

    @extend_schema(request=RoleUpdateSerializer, responses={200: RoleSerializer}, operation_id="role_patch")
    def patch(self, request, pk):
        role = self.get_roles(pk)
        if not role:
            return ApiResponse.error(message="role not found.", status_code=status.HTTP_404_NOT_FOUND)
        if role.is_system:
            return ApiResponse.error(message="system role cannot be modified", status_code=status.HTTP_403_FORBIDDEN)
        if not AuthorizationService.can_modify_role(request.user, role):
            return ApiResponse.error(message="You cannot modify a role equal to or higher than your own privilege level.", status_code=status.HTTP_403_FORBIDDEN)
        serializer = RoleUpdateSerializer(role, data=request.data)
        serializer.is_valid(raise_exception=True)
        role = RBACService.update_role(role, **serializer.validated_data)
        return ApiResponse.success(message="role updated successfully.", data=RoleSerializer(role).data, status_code=status.HTTP_200_OK)

    @extend_schema(request=None, responses={200: None}, operation_id="role_delete")
    def delete(self, request, pk):
        role = self.get_roles(pk)
        if not role:
            return ApiResponse.error(message="role not found.", status_code=status.HTTP_404_NOT_FOUND)
        if not AuthorizationService.can_modify_role(request.user, role):
            return ApiResponse.error(message="You cannot modify a role equal to or higher than your own privilege level.", status_code=status.HTTP_403_FORBIDDEN)
        try:
            RBACService.delete_role(role)
        except ValueError as exc:
            return ApiResponse.error(message=str(exc), status_code=status.HTTP_403_FORBIDDEN)
        return ApiResponse.success(message="delete successfully.", status_code=status.HTTP_200_OK)

class PermissionListAPIView(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "GET":"permission.view"
    }

    @extend_schema(responses={200: PermissionSerializer}, operation_id="permission_view")
    def get(self, request):
        permissions = Permission.objects.filter(is_active=True)
        serializer = PermissionSerializer(permissions, many=True)
        return ApiResponse.success(message="permissions retrieved successfully.", data=serializer.data)

class AssignUserRoleAPIView(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "POST":"roles.assign"
    }

    @extend_schema(request=AssignRoleSerializer, responses={200: None}, operation_id="role_assign")
    def post(self, request, user_id):
        user = User.objects.filter(id=user_id, is_deleted=False).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)

        if user.id == request.user.id:
            return ApiResponse.error(message="You cannot modify your own roles", status_code=status.HTTP_403_FORBIDDEN)

        serializer = AssignRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role = serializer.validated_data["role"]
        if not AuthorizationService.can_manage_user(request.user, user):
            return ApiResponse.error(message="You are not authorized to manage this user.", status_code=status.HTTP_403_FORBIDDEN)

        if not AuthorizationService.can_assign_role(request.user, role):
            return ApiResponse.error(message="You cannot assign a role equal to or higher than your own privilege level.", status_code=status.HTTP_403_FORBIDDEN)

        RBACService.assign_role(user, role)
        return ApiResponse.success(message="role assigned successfully.", status_code=status.HTTP_201_CREATED)

class RemoveUserRoleAPIView(APIView):
    permission_classes = [HasPermission]
    permission_codes = {
        "DELETE":"roles.assign"
    }

    @extend_schema(request=None, responses={200: None}, operation_id="role_remove")
    def delete(self, request, user_id, role_id):
        user = User.objects.filter(id=user_id, is_deleted=True).first()
        if not user:
            return ApiResponse.error(message="user not found.", status_code=status.HTTP_404_NOT_FOUND)
        role = Role.objects.filter(id=role_id, is_active=True).first()
        if not role:
            return ApiResponse.error(message="role not found.", status_code=status.HTTP_404_NOT_FOUND)
        RBACService.remove_role(user, role)
        return ApiResponse.success(message="role removed successfully.", status_code=status.HTTP_200_OK)



