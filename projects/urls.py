from django.contrib import admin
from django.urls import path, include
urlpatterns = [
    path("admin/", admin.site.urls),
    path("phones/", include("phones.urls")),
    path("", include("phones.urls")),
    # path("api/chat/stream/", views.api_chat_stream, name="api_chat_stream"),
    path("api/chat/", views.api_chat, name="api_chat"),

]
