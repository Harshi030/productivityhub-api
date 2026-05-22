from django.urls import path
from .views import GetUsersForProjectAssign

urlpatterns = [
    path("<int:project_id>/",view=GetUsersForProjectAssign.as_view()),
]
