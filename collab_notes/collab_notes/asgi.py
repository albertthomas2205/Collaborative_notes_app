"""
ASGI config for collab_notes project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""
# import os
# from channels.routing import ProtocolTypeRouter, URLRouter
# from channels.auth import AuthMiddlewareStack
# from django.core.asgi import get_asgi_application
# import notes.routing

# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'collab_notes.settings')

# application = ProtocolTypeRouter({
#     "http": get_asgi_application(),
#     "websocket": AuthMiddlewareStack(
#         URLRouter(
#             notes.routing.websocket_urlpatterns
#         )
#     ),
# })

import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'collab_notes.settings')
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from notes.routing import websocket_urlpatterns
from channels.auth import AuthMiddlewareStack



django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})


