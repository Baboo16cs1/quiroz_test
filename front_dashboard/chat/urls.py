from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('chat/private_chat/', views.private_chat, name='private_chat'),
    path('chat/get_chat_history/', views.get_chat_history, name='get_chat_history'),
    path('chat/send-message/', views.send_message, name='send_message'),
    path('chat/trigger-pusher-event/', views.trigger_pusher_event, name='trigger_pusher_event'),
    path('chat/get-initial-data/', views.get_initial_chat_data, name='get_initial_chat_data'),
    path('chat/get_total_unread_count/', views.get_total_unread_count, name='get_total_unread_count'),
    path('chat/mark-messages-read/', views.mark_messages_read, name='mark_messages_read'),

    path('pusher/auth/', views.pusher_auth, name='pusher_auth'),
]
