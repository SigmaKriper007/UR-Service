from django.db import models
from django.contrib.auth.models import User
import random
from datetime import timedelta
from django.utils import timezone


class EmailVerificationCode(models.Model):
    """Модель для хранения кодов подтверждения email"""
    email = models.EmailField(db_index=True)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Code for {self.email}"
    
    @classmethod
    def generate_code(cls):
        """Генерация 6-значного кода"""
        return ''.join([str(random.randint(0, 9)) for _ in range(6)])
    
    @classmethod
    def create_for_email(cls, email):
        """Создание нового кода для email"""
        # Помечаем все предыдущие коды как использованные
        cls.objects.filter(email=email.lower(), is_used=False).update(is_used=True)
        
        code = cls.generate_code()
        verification = cls.objects.create(email=email.lower(), code=code)
        return verification
    
    @classmethod
    def verify_code(cls, email, code):
        """Проверка кода подтверждения"""
        email = email.lower()
        # Ищем неиспользованный код, созданный не более 15 минут назад
        cutoff_time = timezone.now() - timedelta(minutes=15)
        
        try:
            verification = cls.objects.get(
                email=email,
                code=code,
                is_used=False,
                created_at__gte=cutoff_time
            )
            verification.is_used = True
            verification.save(update_fields=['is_used'])
            return True
        except cls.DoesNotExist:
            return False
    
    @classmethod
    def cleanup_old_codes(cls):
        """Удаление старых кодов (старше 1 часа)"""
        cutoff_time = timezone.now() - timedelta(hours=1)
        cls.objects.filter(created_at__lt=cutoff_time).delete()


class ChatRoom(models.Model):
    """Комната для чата между пользователями"""
    name = models.CharField(max_length=255, blank=True)
    participants = models.ManyToManyField(User, related_name='chat_rooms')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.name or f"Chat {self.id}"


class Message(models.Model):
    """Сообщение в чате"""
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.username}: {self.content[:30]}"


class LegalService(models.Model):
    """Юридическая услуга"""
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    lawyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='services')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Юридическая услуга'
        verbose_name_plural = 'Юридические услуги'

    def __str__(self):
        return self.title


class Consultation(models.Model):
    """Заявка на консультацию"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('accepted', 'Принята'),
        ('completed', 'Завершена'),
        ('cancelled', 'Отменена'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='consultations')
    service = models.ForeignKey(LegalService, on_delete=models.CASCADE, related_name='consultations')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    chat_room = models.OneToOneField(ChatRoom, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = 'Консультация'
        verbose_name_plural = 'Консультации'
        ordering = ['-created_at']

    def __str__(self):
        return f"Consultation {self.id} - {self.user.username}"
