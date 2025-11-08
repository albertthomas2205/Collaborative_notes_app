
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
import redis.asyncio as aioredis

redis_client = aioredis.from_url("redis://localhost:6379", decode_responses=True)

class NoteConsumer(AsyncWebsocketConsumer):
    room_group_name = None

    @database_sync_to_async
    def get_user_and_note(self, username, note_id):
        from django.contrib.auth import get_user_model
        from notes.models import Note

        User = get_user_model()
        user = User.objects.get(username=username)
        note = Note.objects.get(id=note_id)

        if user != note.owner and not note.collaborators.filter(id=user.id).exists():
            raise PermissionError("User not allowed")
        return user, note

    async def connect(self):
        self.note_id = self.scope['url_route']['kwargs']['note_id']
        query_string = self.scope['query_string'].decode()
        params = dict(param.split('=') for param in query_string.split('&') if '=' in param)
        self.username = params.get('username')

        try:
            self.user, self.note = await self.get_user_and_note(self.username, self.note_id)
        except PermissionError:
            await self.close(code=4003)
            return
        except Exception:
            await self.close(code=4001)
            return

        self.room_group_name = f'note_{self.note_id}'
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if self.room_group_name:
            await redis_client.srem(f'note_{self.note_id}_typing', self.username)
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type')

        if msg_type == 'typing':
            await self.handle_typing(data)
        elif msg_type == 'content_update':
            await self.handle_content_update(data)

    async def handle_typing(self, data):
        status = data.get('status')
        if status == 'start':
            await redis_client.sadd(f'note_{self.note_id}_typing', self.username)
        else:
            await redis_client.srem(f'note_{self.note_id}_typing', self.username)

        typing_users = await redis_client.smembers(f'note_{self.note_id}_typing')
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'typing_update',
                'users': list(typing_users)
            }
        )

    async def typing_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'users': event['users']
        }))

    async def handle_content_update(self, data):
        message = data.get('content')
        version = data.get('version', 0)

        # Broadcast immediately to all connected clients
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'broadcast_message',
                'message': message,
                'version': version,
                'from_user': self.username
            }
        )

    async def broadcast_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message'],
            'version': event['version'],
            'from_user': event['from_user']
        }))
