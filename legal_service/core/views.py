from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from .models import ChatRoom, Message, LegalService, Consultation, EmailVerificationCode
from django.contrib.auth.models import User
import json


def home(request):
    """Главная страница"""
    services = LegalService.objects.all()[:6]
    return render(request, 'core/home.html', {'services': services})


@login_required
def dashboard(request):
    """Личный кабинет пользователя"""
    user = request.user
    consultations = Consultation.objects.filter(user=user)
    chat_rooms = ChatRoom.objects.filter(participants=user)
    
    if user.is_staff:
        # Если юрист - показываем его услуги и консультации
        services = LegalService.objects.filter(lawyer=user)
        client_consultations = Consultation.objects.filter(service__lawyer=user)
    else:
        services = None
        client_consultations = None
    
    return render(request, 'core/dashboard.html', {
        'consultations': consultations,
        'chat_rooms': chat_rooms,
        'services': services,
        'client_consultations': client_consultations,
    })


@login_required
def chat_room(request, room_id):
    """Страница чата"""
    room = get_object_or_404(ChatRoom, id=room_id)
    
    # Проверяем доступ
    if not room.participants.filter(id=request.user.id).exists():
        return redirect('dashboard')
    
    messages = Message.objects.filter(room=room).select_related('sender')
    
    return render(request, 'core/chat.html', {
        'room': room,
        'messages': messages,
        'room_id': room_id,
    })


@login_required
def create_consultation(request, service_id):
    """Создание заявки на консультацию"""
    service = get_object_or_404(LegalService, id=service_id)
    
    if request.method == 'POST':
        description = request.POST.get('description', '')
        
        consultation = Consultation.objects.create(
            user=request.user,
            service=service,
            description=description,
            status='pending'
        )
        
        # Создаем комнату для чата
        chat_room = ChatRoom.objects.create(name=f"Консультация #{consultation.id}")
        chat_room.participants.add(request.user, service.lawyer)
        
        consultation.chat_room = chat_room
        consultation.save()
        
        return redirect('dashboard')
    
    return render(request, 'core/create_consultation.html', {'service': service})


@login_required
def get_messages(request, room_id):
    """API для получения сообщений"""
    room = get_object_or_404(ChatRoom, id=room_id)
    
    if not room.participants.filter(id=request.user.id).exists():
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    messages = Message.objects.filter(room=room).select_related('sender').order_by('created_at')
    
    data = [{
        'id': m.id,
        'content': m.content,
        'sender': m.sender.username,
        'timestamp': m.created_at.strftime('%H:%M'),
        'is_mine': m.sender.id == request.user.id,
    } for m in messages]
    
    return JsonResponse({'messages': data})


def register_view(request):
    """Регистрация пользователя с подтверждением email"""
    if request.method == 'POST':
        step = request.POST.get('step', 'request_code')
        
        if step == 'request_code':
            # Шаг 1: Запрос кода подтверждения
            username = request.POST.get('username')
            email = request.POST.get('email')
            password = request.POST.get('password')
            
            # Сохраняем данные в сессии
            request.session['registration_data'] = {
                'username': username,
                'email': email,
                'password': password,
            }
            
            # Проверяем существует ли пользователь
            if User.objects.filter(username=username).exists():
                return render(request, 'core/register.html', {
                    'error': 'Пользователь уже существует'
                })
            
            if User.objects.filter(email=email).exists():
                return render(request, 'core/register.html', {
                    'error': 'Email уже зарегистрирован'
                })
            
            # Генерируем и отправляем код
            verification = EmailVerificationCode.create_for_email(email)
            
            send_mail(
                subject='Код подтверждения регистрации',
                message=f'Ваш код подтверждения: {verification.code}\n\nКод действителен в течение 15 минут.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            
            return render(request, 'core/verify_email.html', {
                'email': email,
                'success_message': f'Код подтверждения отправлен на {email}'
            })
        
        elif step == 'verify_code':
            # Шаг 2: Проверка кода
            email = request.POST.get('email')
            code = request.POST.get('code')
            
            if EmailVerificationCode.verify_code(email, code):
                # Код верный, создаем пользователя
                reg_data = request.session.get('registration_data', {})
                
                user = User.objects.create_user(
                    username=reg_data.get('username'),
                    email=reg_data.get('email'),
                    password=reg_data.get('password')
                )
                
                # Очищаем сессию
                request.session.pop('registration_data', None)
                
                login(request, user)
                return redirect('dashboard')
            else:
                return render(request, 'core/verify_email.html', {
                    'email': email,
                    'error': 'Неверный или истекший код подтверждения'
                })
    
    return render(request, 'core/register.html')


def login_view(request):
    """Вход пользователя"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'core/login.html', {'error': 'Неверные данные'})
    
    return render(request, 'core/login.html')


def logout_view(request):
    """Выход пользователя"""
    logout(request)
    return redirect('home')
