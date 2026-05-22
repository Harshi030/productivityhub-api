from django.urls import path,include
from .views import (
  ProjectListCreateView,
  ProjectDetailView,
  ProjectMemberListCreateView,
  ProjectMemberDeleteView,
)
urlpatterns = [
    path("", ProjectListCreateView.as_view(), name = "project-list-create"),
    path("<int:project_id>/", ProjectDetailView.as_view(), name = "project-detail"),
    path("<int:project_id>/members/", ProjectMemberListCreateView.as_view(), name = "project-member-list-create"),
    path(
      "<int:project_id>/members/<int:user_id>/",
      ProjectMemberDeleteView.as_view(),
      name = "project-member-delete"
    ),
    # 👇 Work items nested under project
    path(
        "<int:project_id>/work-items/",
        include("apps.work_items.urls"),
    ),
]
