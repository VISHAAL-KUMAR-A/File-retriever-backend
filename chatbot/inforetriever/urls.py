from django.urls import path
from . import views


urlpatterns = [
    path("api/v1/chat/new", views.new_chat.as_view(), name="new_chat"),
    path("api/v1/chat/send-messages",
         views.messages.as_view(), name="messages"),
    path("api/v1/chat/<uuid:chat_id>/history",
         views.chat_history.as_view(), name="chat_history"),
    path("api/v1/chat/list", views.chat_list.as_view(), name="chat_list"),
    path("api/v1/chat/<uuid:chat_id>/delete",
         views.delete_chat.as_view(), name="delete_chat"),
    path("api/v1/upload-file", views.upload_file.as_view(), name="upload_file"),
    path("api/v1/files/list", views.list_s3_files.as_view(), name="list_files"),
]
