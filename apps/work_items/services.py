from .models import WorkItem,WorkItemStatus,WorkItemPriority,WorkItemAssignee,WorkItemComment
from .selectors import WorkItemSelectors
from apps.projects.selectors import ProjectSelectors
from apps.users.services import UserService
from common.exceptions import InvalidTenant
from rest_framework.exceptions import PermissionDenied
from apps.projects.models import Project
from django.db import transaction

class WorkItemService:

  @staticmethod
  @transaction.atomic
  def create_work_item(*,
  tenant_id:int,
  project_id:int,
  title:str,
  title_description:str | None,
  status_id:int,
  priority_id:int,
  due_date,
  created_by:int
  ):
    project = Project.objects.filter(
      tenant_id = tenant_id,
      project_id = project_id
    ).first()

    if not project:
      raise InvalidTenant("Project does not exist for tenant")
    
    if not ProjectSelectors.is_user_project_member(
      tenant_id=tenant_id,
      project_id=project_id,
      user_id=created_by
    ).exists():
      raise PermissionDenied("Only project memebers can create work items")
    
    if not WorkItemStatus.objects.filter(
      tenant_id = tenant_id,
      status_id = status_id
    ).exists():
      raise InvalidTenant("Invalid status for this tenant")
    
    if not WorkItemPriority.objects.filter(
      tenant_id = tenant_id,
      priority_id = priority_id
    ).exists():
      raise InvalidTenant("Invalid priority for this tenant")

    work_item = WorkItem.objects.create(
      tenant_id=tenant_id,
      project_id=project_id,
      title=title,
      title_description=title_description,
      status_id=status_id,
      priority_id=priority_id,
      due_date=due_date,
      created_by_id=created_by
    )

    WorkItemAssignee.objects.create(
      tenant_id=tenant_id,
      work_item_id=work_item.work_item_id,
      user_id = created_by
    )

    return work_item
  
  @staticmethod
  def assign_user_to_work_item(
      *,
      tenant_id:int,
      work_item_id:int,
      user_id:int
  ):
    work_item = WorkItemSelectors.get_work_item_by_id(
      tenant_id=tenant_id,
      work_item_id=work_item_id
    )

    if not work_item:
      raise InvalidTenant("Work item not found")
    
    if not UserService.get_user_by_id(
      tenant_id=tenant_id,
      user_id=user_id
    ):
      raise InvalidTenant("User does not belongs to this tenant")
    
    if not ProjectSelectors.is_user_project_member(
      tenant_id=tenant_id,
      project_id=work_item.project_id,
      user_id=user_id
    ).exists():
      raise PermissionDenied("User not memeber of this project")
    
    if WorkItemSelectors.is_user_assigned_to_work_item(
      tenant_id=tenant_id,
      work_item_id=work_item_id,
      user_id=user_id
    ):
      raise InvalidTenant("User already assigned to this work item")
    
    return WorkItemAssignee.objects.create(
      tenant_id=tenant_id,
      work_item_id=work_item_id,
      user_id=user_id
    )
  
  @staticmethod
  def remove_user_from_work_item(
    *,
    tenant_id:int,
    work_item_id:int,
    user_id:int
  ):
    work_item = WorkItemSelectors.get_work_item_by_id(
      tenant_id=tenant_id,
      work_item_id=work_item_id
    )

    if not work_item:
      raise InvalidTenant("Work item not found")
    
    if work_item.created_by == user_id:
      raise PermissionDenied("Cannot remove creator from work item")
    
    assignment = WorkItemAssignee.objects.filter(
      tenant_id=tenant_id,
      work_item_id=work_item_id,
      user_id = user_id
    ).first()

    if not assignment:
      raise InvalidTenant("User was not assigned to this work item")
    
    assignment.delete()
    return True
    
  @staticmethod
  def update_work_item_status(
    *,
    tenant_id:int,
    work_item_id:int,
    status_id:int,
    user_id:int
  ):
    work_item = WorkItemSelectors.get_work_item_by_id(
      tenant_id=tenant_id,
      work_item_id=work_item_id
    )

    if not work_item:
      raise InvalidTenant("Work item not found")
    
    if not ProjectSelectors.is_user_project_member(
      tenant_id=tenant_id,
      project_id=work_item.project_id,
      user_id=user_id
    ).exists():
      raise PermissionDenied("Not allowed to update this work item")
    
    if not WorkItemStatus.objects.filter(
      tenant_id=tenant_id,
      status_id=status_id
    ).exists():
      raise InvalidTenant("Invalid status for this tenant")
    
    work_item.status_id = status_id
    work_item.save(update_fields=["status"])

    return work_item
  
  @staticmethod
  def add_comment_to_work_item(
    *,
    tenant_id:int,
    work_item_id:int,
    user_id:int,
    comment_text:str
  ):
    if not WorkItemSelectors.can_user_view_work_item(
      tenant_id=tenant_id,
      work_item_id=work_item_id,
      user_id=user_id
    ):
      raise PermissionDenied("Not allowe to comment on this work item")
    
    return WorkItemComment.objects.create(
      tenant_id=tenant_id,
      work_item_id=work_item_id,
      user_id=user_id,
      comment_text=comment_text
    )
  
  @staticmethod
  def delete_work_item_comment(
    *,
    tenant_id:int,
    work_item_id:int,
    comment_id:int
  ):
    comment = WorkItemComment.objects.filter(
            tenant_id=tenant_id,
            work_item_id=work_item_id,
            comment_id=comment_id,
        ).first()
    
    if not comment:
      raise InvalidTenant("Comment not found")
    
    comment.delete()
    return True
  
  @staticmethod
  def update_work_item(
    *,
    tenant_id: int,
    work_item_id: int,
    user_id: int,
    data: dict,
  ):
    work_item = WorkItemSelectors.get_work_item_by_id(
      tenant_id=tenant_id,
      work_item_id=work_item_id
    )

    if not work_item:
      raise InvalidTenant("Work item not found")
    
    if "title" in data:
      work_item.title = data["title"]
      
    if "title_description" in data:
      work_item.title_description = data["title_description"]
      
    if "due_date" in data:
      work_item.due_date = data["due_date"]
    
    if "status_id" in data:
      if not WorkItemStatus.objects.filter(
            tenant_id=tenant_id,
            status_id=data["status_id"],
        ).exists():
          raise InvalidTenant("Invalid status for this tenant")
        
      work_item.status_id = data["status_id"]
    
    if "priority_id" in data:
      if not WorkItemPriority.objects.filter(
        tenant_id=tenant_id,
        priority_id=data["priority_id"]
      ).exists():
        raise InvalidTenant("Invalid priority for this tenant")
      
      work_item.priority_id = data["priority_id"]
    
    work_item.save()
    return work_item