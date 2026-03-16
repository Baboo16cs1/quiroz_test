import pusher
from decouple import config

# Initialize Pusher client
ssl_value = config('PUSHER_SSL', default='True').strip().lower() == 'true'
pusher_client = pusher.Pusher(
    app_id=config('PUSHER_APP_ID'),
    key=config('PUSHER_KEY'),
    secret=config('PUSHER_SECRET'),
    cluster=config('PUSHER_CLUSTER'),
    ssl=ssl_value
)

def get_pusher_client():
    """Return the initialized Pusher client"""
    return pusher_client

def trigger_push_event(channel, event, data):
    """
    Trigger a push notification to a channel using Pusher.
    """
    pusher_client.trigger(channel, event, data)