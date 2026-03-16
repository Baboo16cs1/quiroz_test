import json
from django.shortcuts import render, redirect,get_object_or_404
from django.http import HttpResponse
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from userauth.models import Profile,User
from django.urls import reverse
from front_dashboard.chat.models import Private_chat
import os
from datetime import datetime
from django.conf import settings
from .pusher_client import get_pusher_client, trigger_push_event
from decouple import config
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import make_aware

from django.core.paginator import Paginator
from django.utils.timezone import now, timedelta
from datetime import date

# Create your views here.
@login_required(login_url='userauth:login')
def private_chat(request):
    users = User.objects.filter(
    is_active=True
    ).exclude(
        Q(id=request.user.id) | 
        Q(is_superuser=True)
    )
    # dd(users)

    # Get total unread count for the current user
    unread_count = Private_chat.objects.filter(
        receiver=request.user, 
        is_read=False
    ).count()

    message_count = Private_chat.objects.filter(sender=request.user).count()
    
    # Pass these values to the context of your template
    data = {
        'current_user': request.user.first_name+' '+request.user.last_name,
        'current_user_image': request.user.profile.profile_picture or '',
        'users': users,
        'message_count': message_count,
        'unread_count': unread_count,
    }
    # dd(data['current_user_image'])
    return render(request, 'front_dashboard/chat/private_chat.html', data)

@login_required
def get_initial_chat_data(request):
    """Get initial chat data including unread counts"""
    users = User.objects.filter(
        is_active=True
    ).exclude(
        Q(id=request.user.id) | 
        Q(is_superuser=True)
    )
    
    # Format user data with initial unread counts
    user_data = []
    for user in users:
        unread_count = Private_chat.objects.filter(
            sender=user,
            receiver=request.user,
            is_read=False
        ).count()
        
        user_data.append({
            'id': user.id,
            'name': user.get_full_name(),
            'avatar': user.profile.profile_picture.url if user.profile.profile_picture else '',
            'is_online': user.profile.is_online,
            'unread_count': unread_count
        })
    
    total_unread = sum(user['unread_count'] for user in user_data)
    
    return JsonResponse({
        'users': user_data,
        'total_unread': total_unread
    })

@login_required
@require_POST
def trigger_pusher_event(request):
    """Trigger a Pusher event from the server"""
    channel_name = request.POST.get('channel_name')
    event_name = request.POST.get('event_name')
    data = json.loads(request.POST.get('data', '{}'))
    
    try:
        trigger_push_event(channel_name, event_name, data)
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})

def update_unread_counts(user, sender=None):
    """Helper function to update unread counts via Pusher"""
    # Update total unread count
    total_unread = Private_chat.objects.filter(
        receiver=user, 
        is_read=False
    ).count()
    
    # Trigger event for total unread count update
    user_channel = f"private-user-{user.id}"
    trigger_push_event(user_channel, 'unread_count_updated', {
        'total_unread': total_unread,
        'user_id': str(user.id) if sender else None
    })
    
    # If a specific sender is provided, update count for that conversation
    if sender:
        sender_unread = Private_chat.objects.filter(
            sender=sender,
            receiver=user,
            is_read=False
        ).count()
        
        trigger_push_event(user_channel, 'conversation_unread_updated', {
            'sender_id': str(sender.id),
            'unread_count': sender_unread
        })
        
        # Also update the sender's unread count for this conversation
        # This ensures both users see consistent counts
        sender_channel = f"private-user-{sender.id}"
        receiver_unread = Private_chat.objects.filter(
            sender=user,
            receiver=sender,
            is_read=False
        ).count()
        
        trigger_push_event(sender_channel, 'conversation_unread_updated', {
            'sender_id': str(user.id),
            'unread_count': receiver_unread
        })

@login_required
def get_total_unread_count(request):
    """Get total unread message count for the current user"""
    total_unread = Private_chat.objects.filter(
        receiver=request.user, 
        is_read=False
    ).count()
    
    return JsonResponse({
        'status': 'success',
        'total_unread': total_unread
    })

@login_required
def get_chat_history(request):
    other_user_id = request.GET.get('user_id')
    page = request.GET.get('page', 1)
    
    if not other_user_id:
        return JsonResponse({'status': 'error', 'message': 'User ID required'}, status=400)
    
    try:
        other_user = User.objects.get(id=other_user_id)
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)
    
    # Get messages in descending order (newest first)
    messages = Private_chat.objects.filter(
        (Q(sender=request.user, receiver=other_user) | 
         Q(sender=other_user, receiver=request.user))
    ).order_by('-timestamp')  # Newest first
    
    # Paginate results (e.g., 20 messages per page)
    paginator = Paginator(messages, 20)
    try:
        messages_page = paginator.page(page)
    except EmptyPage:
        return JsonResponse({'status': 'success', 'messages': [], 'has_next': False})
    
    # Count how many messages from OTHER USER are being marked as read
    # Only mark as read if we're loading the first page (most recent messages)
    if int(page) == 1:
        unread_messages_from_other = Private_chat.objects.filter(
            sender=other_user,
            receiver=request.user,
            is_read=False
        )
        updated_count_from_other = unread_messages_from_other.count()
        
        # Mark messages from OTHER USER as read (messages sent to current user)
        unread_messages_from_other.update(is_read=True)
        
        # Notify the OTHER USER that current user read their messages
        if updated_count_from_other > 0:
            # Generate channel name for the chat between these two users
            ids = sorted([str(request.user.id), str(other_user_id)])
            channel_name = f"private-chat-{ids[0]}-{ids[1]}"
            
            # Send read receipt to the chat channel
            trigger_push_event(channel_name, 'messages_read', {
                'reader_id': str(request.user.id),
                'sender_id': str(other_user_id),
                'timestamp': timezone.now().isoformat(),
                'updated_count': updated_count_from_other
            })
        
        # Update unread counts
        #update_unread_counts(request.user, other_user)
        # Update unread counts for BOTH users
        update_unread_counts(request.user, other_user)
        update_unread_counts(other_user, request.user)
    
    # Format messages for response with date grouping info
    formatted_messages = []
    current_date_group = None
    
    # Always process messages in chronological order (oldest to newest)
    # This is important for proper date grouping
    messages_list = list(messages_page.object_list)
    
    # For all pages, we need to process in chronological order
    messages_list = list(reversed(messages_list))
    
    for msg in messages_list:
        # Determine date group for this message
        msg_date = msg.timestamp.date()
        today = now().date()
        yesterday = today - timedelta(days=1)
        
        if msg_date == today:
            date_group = "Today"
        elif msg_date == yesterday:
            date_group = "Yesterday"
        else:
            date_group = msg_date.strftime("%B %d, %Y")  # e.g., "January 15, 2023"
        
        # Add date separator if this is a new date group
        if date_group != current_date_group:
            # Add date separator BEFORE the first message of this date group
            formatted_messages.append({
                'type': 'date_separator',
                'date': date_group,
                'timestamp': msg.timestamp.isoformat()
            })
            current_date_group = date_group
        
        formatted_messages.append({
            'type': 'message',
            'id': msg.id,
            'sender_id': str(msg.sender.id),
            'sender_name': msg.sender.get_full_name(),
            'message': msg.message,
            'timestamp': msg.timestamp.isoformat(),
            'is_read': msg.is_read
        })
    
    return JsonResponse({
        'status': 'success', 
        'messages': formatted_messages,
        'has_next': messages_page.has_next(),
        'next_page': messages_page.next_page_number() if messages_page.has_next() else None,
        'current_page': page
    })

@login_required
@require_POST
def mark_messages_read(request):
    sender_id = request.POST.get('sender_id')
    
    if not sender_id:
        return JsonResponse({'status': 'error', 'message': 'Sender ID required'}, status=400)
    
    try:
        sender = User.objects.get(id=sender_id)
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Sender not found'}, status=404)
    
    # Mark all unread messages from this sender as read
    unread_messages = Private_chat.objects.filter(
        sender=sender,
        receiver=request.user,
        is_read=False
    )
    
    updated_count = unread_messages.count()
    unread_messages.update(is_read=True)
    
    # Update unread counts
    update_unread_counts(request.user, sender)
    
    return JsonResponse({
        'status': 'success',
        'updated_count': updated_count
    })

@login_required
def send_message(request):
    if request.method == 'POST':
        receiver_id = request.POST.get('receiver_id')
        message_text = request.POST.get('message')
        
        if not receiver_id or not message_text:
            return JsonResponse({
                'status': 'error', 
                'message': 'Missing parameters'
            }, status=400)
        
        try:
            receiver = User.objects.get(id=receiver_id)
        except User.DoesNotExist:
            return JsonResponse({
                'status': 'error', 
                'message': 'User not found'
            }, status=404)
        
        try:
            # Save message to database
            message = Private_chat.objects.create(
                sender=request.user,
                receiver=receiver,
                message=message_text
            )
            
            # Generate channel name
            ids = sorted([str(request.user.id), str(receiver.id)])
            channel_name = f"private-chat-{ids[0]}-{ids[1]}"
            
            # Prepare data for Pusher
            data = {
                'id': message.id,
                'sender_id': str(request.user.id),
                'receiver_id': str(receiver.id),
                'message': message_text,
                'timestamp': timezone.now().isoformat(),
                'sender_name': request.user.get_full_name(),
                'is_read': False
            }
            
            # Trigger Pusher event
            trigger_push_event(channel_name, 'new_message', data)
            
            # Update unread counts for receiver
            update_unread_counts(receiver, request.user)
            
            # Send notification to receiver's personal channel
            user_channel = f"private-user-{receiver.id}"
            unread_count = Private_chat.objects.filter(
                sender=request.user,
                receiver=receiver,
                is_read=False
            ).count()
            
            # Send notification to receiver
            trigger_push_event(user_channel, 'new_message_notification', {
                'sender_id': str(request.user.id),
                'sender_name': request.user.get_full_name(),
                'message_preview': message_text[:50],  # First 50 chars
                'unread_count': unread_count,
                'timestamp': timezone.now().isoformat()
            })

            message_count = Private_chat.objects.filter(sender=request.user).count()
            
            return JsonResponse({'status': 'success', 'message_count': message_count})
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Failed to send message: {str(e)}'
            }, status=500)
    
    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=405)

@login_required
def pusher_auth(request):
    if request.method == 'POST':
        channel_name = request.POST.get('channel_name')
        socket_id = request.POST.get('socket_id')
        
        # Validate the user can access this channel
        user_ids = channel_name.replace('private-chat-', '').split('-')
        if str(request.user.id) not in user_ids:
            return HttpResponse(status=403)
        
        # Get Pusher client
        pusher = get_pusher_client()
        
        # Generate auth response
        auth = pusher.authenticate(
            channel=channel_name,
            socket_id=socket_id
        )
        
        return HttpResponse(json.dumps(auth), content_type="application/json")
    
    return HttpResponse(status=400)