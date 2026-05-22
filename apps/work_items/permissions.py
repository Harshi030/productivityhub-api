from rest_framework.permissions import BasePermission
from .selectors import WorkItemSelectors

class CanViewWorkItem(BasePermission):
  message = "You do not have access to view this work item"

  def has_permission(self, request, view):
    work_item_id = view.kwargs.get("work_item_id")

    if not work_item_id:
      return False
    
    if request.role == "Admin":
      return True
    
    return WorkItemSelectors.can_user_view_work_item(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id,
      user_id=request.user_id
    )
  
class CanEditWorkItem(BasePermission):
  message = "You cannot edit this work item"

  def has_permission(self, request, view):
    work_item_id = view.kwargs.get("work_item_id")

    if not work_item_id:
      return False
    
    work_item = WorkItemSelectors.get_work_item_by_id(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id
    )

    if not work_item:
      return False
    
    if request.role == "Admin":
      return True
    
    return work_item.created_by == request.user_id
  

class CanAssignWorkItem(BasePermission):
  message = "You cannot assign users to this work item"

  def has_permission(self, request, view):
    work_item_id = view.kwargs.get("work_item_id")

    if not work_item_id:
      return False
    
    work_item = WorkItemSelectors.get_work_item_by_id(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id
    )

    if not work_item:
      return False
    
    if request.role == "Admin":
      return True
    
    return work_item.created_by == request.user_id
  
class CanCommentOnWorkItem(BasePermission):
  message = "You cannot comment on this work item"

  def has_permission(self, request, view):
    work_item_id = view.kwargs.get("work_item_id")

    if not work_item_id:
      return False
    
    if request.role == "Admin":
      return True
    
    return WorkItemSelectors.can_user_view_work_item(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id,
      user_id=request.user_id
    )
    
class CanDeleteCommentOnWorkItem(BasePermission):
  message = "You cannot delete this comment"
  
  def has_permission(self, request, view):
    comment_id = view.kwargs.get("comment_id")
    
    if not comment_id:
      return False
    
    comment = WorkItemSelectors.get_comment_by_id(tenant_id=request.tenant_id,comment_id=comment_id)

    if not comment:
        return False
      
    if request.role == "Admin":
        return True
      
    return comment.user_id == request.user_id