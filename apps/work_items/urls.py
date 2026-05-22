from django.urls import path
from .views import (
    ProjectWorkItemListCreateView,
    WorkItemDetailView,
    WorkItemAssignRemoveView,
    WorkItemCommentCreateView,
    WorkItemUpdateView,
    WorkItemAssigneeListView,
    WorkItemCommentListView,
    WorkItemCommentDeleteView,
    WorkItemStatusListView,
    WorkItemPriorityListView
)

urlpatterns = [
    path("", ProjectWorkItemListCreateView.as_view()),
    path("<int:work_item_id>/", WorkItemDetailView.as_view()),
    path("<int:work_item_id>/assign/", WorkItemAssignRemoveView.as_view()),
    path(
        "<int:work_item_id>/assignees/",
        WorkItemAssigneeListView.as_view(),
    ),
    path("<int:work_item_id>/comment/", WorkItemCommentCreateView.as_view()),
    path("<int:work_item_id>/comments/",WorkItemCommentListView.as_view()),
    path("<int:work_item_id>/comments/<int:comment_id>/",WorkItemCommentDeleteView.as_view()),
    path("<int:work_item_id>/update/", WorkItemUpdateView.as_view()),
    path("statuses/",WorkItemStatusListView.as_view()),
    path("priorities/",WorkItemPriorityListView.as_view()),

]
