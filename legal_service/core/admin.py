from django.contrib import admin
from .models import ChatRoom, Message, LegalService, Consultation, EmailVerificationCode


@admin.register(EmailVerificationCode)
class EmailVerificationCodeAdmin(admin.ModelAdmin):
    list_display = ['email', 'code', 'created_at', 'is_used']
    list_filter = ['is_used', 'created_at']
    search_fields = ['email']
    readonly_fields = ['email', 'code', 'created_at', 'is_used']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'created_at', 'updated_at']
    filter_horizontal = ['participants']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'room', 'sender', 'created_at', 'is_read']
    list_filter = ['room', 'is_read', 'created_at']


@admin.register(LegalService)
class LegalServiceAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'lawyer', 'created_at']
    list_filter = ['lawyer', 'created_at']
    search_fields = ['title', 'description']


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'service', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'service__title']
