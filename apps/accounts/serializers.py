from rest_framework import serializers
from .validators import validate_password_stregth
from .models import User, Role, Permission
from django.contrib.auth import authenticate
from apps.common.utils import validate_profile_picture

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password_stregth])

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name", "phone_number", "gender", "date_of_birth", "address")

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email address already exists.")
        return value

    def validate_phone_number(self, value):
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Phone number already exists.")
        return value

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "phone_number", "gender", "date_of_birth", "address", "profile_picture", "created_at", )

class CurrentUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "phone_number", "gender", "date_of_birth", "address", "profile_picture", "is_email_verified", "created_at", )

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        user = authenticate(username=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email or password.")

        if not user.is_active:
            raise serializers.ValidationError("Account is inactive.")

        attrs["user"] = user

        return attrs

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "phone_number", "gender", "date_of_birth", "address", )
        read_only_fields = ("id", "email", "is_email_verified")

class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "phone_number", "gender", "date_of_birth", "address", "profile_picture", )
        extra_kwargs = {
            "first_name": {"required": False},
            "last_name": {"required": False},
            "phone_number": {"required": False},
            "gender": {"required": False},
            "date_of_birth": {"required": False},
            "address": {"required": False},
            "profile_picture": {"required": False},
        }

    def validate_phone_number(self, value):
        if value:
            qs = User.objects.filter(phone_number=value)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)

            if qs.exists():
                raise serializers.ValidationError("This phone number is already in use.")

        return value

class UploadProfilePictureSerializer(serializers.Serializer):
    profile_picture = serializers.ImageField()

    def validate_profile_picture(self, image):
        return validate_profile_picture(image)

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password_stregth])

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.UUIDField()
    password = serializers.CharField(validators=[validate_password_stregth])

class UserListSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "is_active",
            "is_locked",
            "is_deleted",
            "is_email_verified",
            "roles",
            "created_at",
        )

    def get_roles(self, obj):
        return [
            role.name for role in obj.roles.all() if role.is_active
        ]

class UserDetailsSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "gender",
            "date_of_birth",
            "address",
            "profile_picture",
            "is_active",
            "is_locked",
            "is_deleted",
            "is_email_verified",
            "failed_login_attempts",
            "last_login",
            "last_login_ip",
            "roles",
            "created_at",
            "updated_at",
        )

    def get_roles(self, obj):
        return [
            {
                "id": role.id,
                "name": role.name
            }
            for role in obj.roles.all() if role.is_active
        ]

class AdminCreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "email",
            "password",
            "first_name",
            "last_name",
            "phone_number",
            "gender",
            "date_of_birth",
            "address",
        )

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email address already exists.")
        return value

class AdminUpdateUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "phone_number",
            "gender",
            "date_of_birth",
            "address",
        )

class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = (
            "id",
            "module",
            "code",
            "name",
            "description",
            "is_active",
        )

        read_only_fields = (
            "id",
        )

class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)

    class Meta:
        model = Role

        fields = (
            "id",
            "name",
            "description",
            "permissions",
            "is_system",
            "is_active",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "is_system",
            "created_at",
            "updated_at",
        )

class RoleCreateSerializer(serializers.ModelSerializer):
    permission_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Permission.objects.filter(is_active=True), source="permissions", required=False)
    class Meta:
        model = Role
        fields = (
            "name",
            "description",
            "permission_ids",
        )

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Role name is required.")
        return value

class RoleUpdateSerializer(serializers.ModelSerializer):
    permission_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Permission.objects.filter(is_active=True), source="permissions", required=False)
    class Meta:
        model = Role
        fields = (
            "name",
            "description",
            "permission_ids",
            "is_active",
        )

class AssignRoleSerializer(serializers.Serializer):
    role_id = serializers.PrimaryKeyRelatedField(queryset=Role.objects.filter(is_active=True), source="role")
