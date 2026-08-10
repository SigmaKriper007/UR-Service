"""
User models for LegalService.

Implements custom user model with roles, profiles, and audit logging.
Security-first design with proper field validation.
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from typing import Optional, QuerySet


class UserRole(models.TextChoices):
    """User role enumeration."""
    CLIENT = 'client', 'Client'
    LAWYER = 'lawyer', 'Lawyer'
    ADMIN = 'admin', 'Admin'
    MODERATOR = 'moderator', 'Moderator'


class UserManager(BaseUserManager):
    """Custom user manager with secure defaults."""

    def create_user(
        self,
        email: str,
        password: Optional[str] = None,
        **extra_fields
    ) -> 'User':
        """Create and save a regular user."""
        if not email:
            raise ValueError('Email is required')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        password: str,
        **extra_fields
    ) -> 'User':
        """Create and save a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', UserRole.ADMIN)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True')

        return self.create_user(email=email, password=password, **extra_fields)

    def get_active_users(self) -> QuerySet['User']:
        """Get all active users."""
        return self.filter(is_active=True)

    def get_online_users(self) -> QuerySet['User']:
        """Get currently online users."""
        return self.filter(is_active=True, last_seen__gte=timezone.now() - timezone.timedelta(minutes=5))


class User(AbstractUser):
    """
    Custom User model with email as primary identifier.
    
    Features:
    - Email-based authentication
    - Role-based access control
    - Profile information
    - Activity tracking
    - Audit logging
    """
    
    # Remove username field, use email instead
    username = None
    
    # Core fields
    email = models.EmailField(
        'Email Address',
        unique=True,
        db_index=True,
        error_messages={
            'unique': 'A user with this email already exists.',
        }
    )
    
    # Role and status
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.CLIENT,
        db_index=True,
    )
    
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
    )
    
    # Profile information
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
    )
    
    bio = models.TextField(
        blank=True,
        max_length=1000,
    )
    
    # For lawyers
    company_name = models.CharField(
        max_length=255,
        blank=True,
    )
    
    license_number = models.CharField(
        max_length=100,
        blank=True,
    )
    
    specialization = models.JSONField(
        default=list,
        blank=True,
        help_text='List of legal specializations',
    )
    
    hourly_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    
    # Activity tracking
    last_seen = models.DateTimeField(
        null=True,
        blank=True,
    )
    
    is_verified = models.BooleanField(
        default=False,
        help_text='Email verified',
    )
    
    # Security
    two_factor_enabled = models.BooleanField(
        default=False,
    )
    
    failed_login_attempts = models.PositiveIntegerField(
        default=0,
    )
    
    locked_until = models.DateTimeField(
        null=True,
        blank=True,
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active', 'last_seen']),
        ]

    def __str__(self) -> str:
        return f"{self.email} ({self.role})"

    def clean(self) -> None:
        """Validate user data."""
        super().clean()
        if self.email:
            self.email = self.email.lower()

    def save(self, *args, **kwargs) -> None:
        """Pre-save processing."""
        if self.email:
            self.email = self.email.lower()
        super().save(*args, **kwargs)

    @property
    def is_lawyer(self) -> bool:
        """Check if user is a lawyer."""
        return self.role == UserRole.LAWYER

    @property
    def is_client(self) -> bool:
        """Check if user is a client."""
        return self.role == UserRole.CLIENT

    @property
    def is_online(self) -> bool:
        """Check if user was recently active."""
        if not self.last_seen:
            return False
        return timezone.now() - self.last_seen < timezone.timedelta(minutes=5)

    def update_last_seen(self) -> None:
        """Update last seen timestamp."""
        self.last_seen = timezone.now()
        self.save(update_fields=['last_seen'])

    def increment_failed_login(self) -> None:
        """Increment failed login attempts."""
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            from datetime import timedelta
            self.locked_until = timezone.now() + timedelta(minutes=15)
        self.save(update_fields=['failed_login_attempts', 'locked_until'])

    def reset_failed_login(self) -> None:
        """Reset failed login attempts after successful login."""
        if self.failed_login_attempts > 0 or self.locked_until:
            self.failed_login_attempts = 0
            self.locked_until = None
            self.save(update_fields=['failed_login_attempts', 'locked_until'])

    def is_account_locked(self) -> bool:
        """Check if account is temporarily locked."""
        if not self.locked_until:
            return False
        if timezone.now() >= self.locked_until:
            self.reset_failed_login()
            return False
        return True
