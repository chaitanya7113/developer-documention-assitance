from django.urls import path
from .views import  chat, health_check


urlpatterns = [
    path("chat/", chat, name="chat"),
    path("health-check/", health_check, name="health_check"),
]