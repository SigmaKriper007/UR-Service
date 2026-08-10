"""
User services for business logic.

Implements authentication, registration, and user management.
Security-first approach with proper error handling.
"""

from typing import Optional, Tuple
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class AuthenticationService:
    """Handles user authentication operations."""
    
    @staticmethod
    def authenticate(email: str, password: str) -> Tuple[Optional[User], str]:
        """
        Authenticate user with email and password.
        
        Returns:
            Tuple of (user, error_message)
        """
        try:
            user = User.objects.get(email=email.lower())
        except User.DoesNotExist:
            return None, 'Invalid credentials'
        
        # Check if account is locked
        if user.is_account_locked():
            return None, 'Account temporarily locked. Try again later.'
        
        # Check password
        if not user.check_password(password):
            user.increment_failed_login()
            return None, 'Invalid credentials'
        
        # Check if user is active
        if not user.is_active:
            return None, 'Account is deactivated'
        
        # Reset failed login attempts
        user.reset_failed_login()
        user.update_last_seen()
        
        return user, ''
    
    @staticmethod
    def generate_tokens(user: User) -> dict:
        """Generate JWT tokens for user."""
        refresh = RefreshToken.for_user(user)
        return {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }
    
    @staticmethod
    def logout(user: User) -> None:
        """Handle user logout (token blacklisting if enabled)."""
        pass
    
    @staticmethod
    def verify_token(token: str) -> Optional[User]:
        """Verify JWT token and return user."""
        try:
            refresh = RefreshToken(token)
            user_id = refresh.payload.get('user_id')
            return User.objects.get(id=user_id)
        except Exception:
            return None


class RegistrationService:
    """Handles user registration operations."""
    
    @staticmethod
    def register_user(
        email: str,
        password: str,
        first_name: str = '',
        last_name: str = '',
        phone: Optional[str] = None,
        role: str = 'client'
    ) -> Tuple[Optional[User], str]:
        """
        Register a new user.
        
        Returns:
            Tuple of (user, error_message)
        """
        if User.objects.filter(email=email.lower()).exists():
            return None, 'Email already registered'
        
        try:
            user = User.objects.create_user(
                email=email.lower(),
                password=password,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                role=role,
            )
            return user, ''
        except ValidationError as e:
            return None, str(e)
        except Exception as e:
            return None, f'Registration failed: {str(e)}'


class UserProfileService:
    """Handles user profile operations."""
    
    @staticmethod
    def update_profile(user: User, **kwargs) -> Tuple[bool, str]:
        """Update user profile fields."""
        allowed_fields = ['first_name', 'last_name', 'phone', 'bio', 'avatar']
        
        for field, value in kwargs.items():
            if field not in allowed_fields:
                continue
            setattr(user, field, value)
        
        try:
            user.full_clean()
            user.save()
            return True, ''
        except ValidationError as e:
            return False, str(e)
    
    @staticmethod
    def update_lawyer_profile(user: User, **kwargs) -> Tuple[bool, str]:
        """Update lawyer-specific profile fields."""
        if not user.is_lawyer:
            return False, 'User is not a lawyer'
        
        allowed_fields = ['company_name', 'license_number', 'specialization', 'hourly_rate']
        
        for field, value in kwargs.items():
            if field not in allowed_fields:
                continue
            setattr(user, field, value)
        
        try:
            user.full_clean()
            user.save()
            return True, ''
        except ValidationError as e:
            return False, str(e)
    
    @staticmethod
    def change_password(user: User, current_password: str, new_password: str) -> Tuple[bool, str]:
        """Change user password."""
        if not user.check_password(current_password):
            return False, 'Current password is incorrect'
        
        try:
            user.set_password(new_password)
            user.save()
            return True, ''
        except ValidationError as e:
            return False, str(e)


class UserQueryService:
    """Handles user query operations."""
    
    @staticmethod
    def get_lawyers(
        specialization: Optional[str] = None,
        min_rate: Optional[float] = None,
        max_rate: Optional[float] = None,
        search: Optional[str] = None,
    ):
        """Get filtered list of lawyers."""
        queryset = User.objects.filter(role='lawyer', is_active=True)
        
        if specialization:
            queryset = queryset.filter(specialization__contains=[specialization])
        
        if min_rate is not None:
            queryset = queryset.filter(hourly_rate__gte=min_rate)
        
        if max_rate is not None:
            queryset = queryset.filter(hourly_rate__lte=max_rate)
        
        if search:
            queryset = queryset.filter(
                models.Q(first_name__icontains=search) |
                models.Q(last_name__icontains=search) |
                models.Q(company_name__icontains=search)
            )
        
        return queryset.select_related().prefetch_related()
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        """Get user by ID."""
        try:
            return User.objects.select_related().get(id=user_id)
        except User.DoesNotExist:
            return None
