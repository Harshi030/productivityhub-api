from .models import (
  WorkItemStatus,
  WorkItemPriority,
  WorkItem,
  WorkItemAssignee,
  WorkItemComment,
  WorkItemAttachment
)
from apps.projects.selectors import ProjectSelectors

class WorkItemSelectors:

  @staticmethod
  def get_status_for_tenant(*,tenant_id:int):
    return (
      WorkItemStatus.objects
      .filter(tenant_id = tenant_id)
      .order_by("sort_order")
    )
  
  @staticmethod
  def get_priorities_for_tenant(*,tenant_id:int):
    return (
      WorkItemPriority.objects
      .filter(tenant_id = tenant_id)
      .order_by("task_level")
    )
  
  @staticmethod
  def get_work_item_for_project(*,tenant_id:int,project_id:int):
    return (
      WorkItem.objects
      .filter(
        tenant_id = tenant_id,
        project_id = project_id
      )
      .select_related(
        "status",
        "priority",
        "created_by"
      )
      .prefetch_related(
        "assignees__user"
      )
      .order_by("-created_at")
    )
  
  @staticmethod
  def get_work_item_by_id(*,tenant_id:int,work_item_id:int):
    return (
      WorkItem.objects
      .select_related(
        "project",
        "status",
        "priority",
        "created_by",
      )
      .prefetch_related(
        "assignees__user"
      )
      .filter(
        tenant_id = tenant_id,
        work_item_id = work_item_id
      )
      .first()
    )
  
  @staticmethod
  def get_assignees_for_work_item(*,tenant_id:int,work_item_id:int):
    return (
      WorkItemAssignee.objects
      .filter(
        tenant_id = tenant_id,
        work_item_id = work_item_id
      )
      .select_related("user")
    )
  
  @staticmethod
  def is_user_assigned_to_work_item(*,tenant_id:int,work_item_id,user_id:int):
    return WorkItemAssignee.objects.filter(
        tenant_id = tenant_id,
        work_item_id = work_item_id,
        user_id = user_id
      ).exists()
  
  @staticmethod
  def get_comments_for_work_item(*,tenant_id:int,work_item_id:int):
    return (
      WorkItemComment.objects
      .filter(
        tenant_id = tenant_id,
        work_item = work_item_id
      )
      .select_related("user")
      .order_by("user_id")
    )
    
  @staticmethod
  def get_comment_by_id(*,tenant_id:int,comment_id:int):
    return WorkItemComment.objects.filter(
      tenant_id=tenant_id,
      comment_id=comment_id
    ).first()
  
  @staticmethod
  def can_user_view_work_item(*,tenant_id:int,work_item_id:int,user_id:int):
    work_item = WorkItem.objects.filter(
      tenant_id = tenant_id,
      work_item_id = work_item_id
    ).first()

    if not work_item:
      return False
    
    return ProjectSelectors.is_user_project_member(
      tenant_id = tenant_id,
      project_id = work_item.project_id,
      user_id = user_id
    ).exists()