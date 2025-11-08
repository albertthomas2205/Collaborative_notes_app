from django.urls import path
from . import consumers

# websocket_urlpatterns = [
#     path('ws/notes/<int:note_id>/', consumers.NoteConsumer.as_asgi()),
# ]


# from django.urls import re_path
# from . import consumers

# websocket_urlpatterns = [
#     re_path(r'ws/note/(?P<note_id>\w+)/$', consumers.NoteConsumer.as_asgi()),
# ]
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r"^ws/notes/(?P<note_id>\d+)/$", consumers.NoteConsumer.as_asgi()),
]
