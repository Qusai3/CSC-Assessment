from django.urls import path
from . import views

app_name = "phones"

urlpatterns = [
    path("", views.preferences_page, name="preferences"),
    path("results/", views.results_page, name="results"),
    path("chat/", views.chat_page, name="chat"),
    # API endpoints
    path("api/recommend/", views.api_recommend, name="api_recommend"),
    path("api/chat/", views.api_chat, name="api_chat"),
    # path("api/chat/stream/", views.api_chat_stream, name="api_chat_stream"),

]
