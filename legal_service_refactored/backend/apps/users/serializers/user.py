"""
User serializers for API.

Implements secure serialization with proper validation.
"""

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.validators import EmailValidator
from backend.apps.users.models import User, UserRole


class UserSerializer(serializers.ModelSerializer):
    """Base user serializer."""
    
    is_online = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            id, email, first_name, last_name, role,
            phone, avatar, bio, is_verified, is_online,
            created_at, updated_at
        ]
        read_only_fields = [id, is_verified, is_online, created_at, updated_at]


class LawyerSerializer(UserSerializer):
    """Lawyer-specific serializer."""
    
    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + [
            company_name, license_number, specialization, hourly_rate
        ]


class UserRegistrationSerializer(serializers.ModelSerializer):
    """User registration serializer with password validation."""
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        min_length=8,
        style={input_type: password}
    )
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = [
            email, password, password_confirm,
            first_name, last_name, phone
        ]
    
    def validate_email(self, value):
        """Normalize and validate email."""
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(A user with this email already exists.)
        return value
    
    def validate(self, attrs):
        """Validate passwords match."""
        if attrs[password] != attrs[password_confirm]:
            raise serializers.ValidationError({password: Passwords do not match.})
        return attrs
    
    def create(self, validated_data):
        """Create user with hashed password."""
        validated_data.pop(password_confirm)
        user = User.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    """Login serializer."""
    
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={input_type: password}
    )


class PasswordChangeSerializer(serializers.Serializer):
    """Password change serializer."""
    
    current_password = serializers.CharField(
        write_only=True,
        required=True,
        style={input_type: password}
    )
    new_password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        min_length=8,
        style={input_type: password}
    )
    new_password_confirm = serializers.CharField(write_only=True, required=True)
    
    def validate(self, attrs):
        if attrs[new_password] != attrs[new_password_confirm]:
            raise serializers.ValidationError({new_password: Passwords do not match.})
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    """Password reset request serializer."""
    
    email = serializers.EmailField(required=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Password reset confirmation serializer."""
    
    token = serializers.CharField(required=True)
    uid = serializers.CharField(required=True)
    new_password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        min_length=8,
        style={input_type: password}
    )

