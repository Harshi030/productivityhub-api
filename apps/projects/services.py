from .models import Project,ProjectMember
from .selectors import ProjectSelectors
from common.exceptions import InvalidTenant
from apps.users.services import UserService
from rest_framework.exceptions import PermissionDenied
from django.db import transaction
from apps.users.models import User

class ProjectService:
  @staticmethod
  @transaction.atomic
  def create_project(tenant_id:int,project_name:str,project_description:str,created_by:int,start_date,end_date):
    if not tenant_id or not created_by:
      raise InvalidTenant("Tenant ID and Created By are required to create a project.")
    
    project = Project.objects.create(
            tenant_id=tenant_id,
            project_name=project_name,
            project_description=project_description,
            created_by_id=created_by,
            start_date=start_date,
            end_date=end_date,
        )
    ProjectMember.objects.create(
      tenant_id = tenant_id,
      project_id = project.project_id,
      user_id = created_by
    )

    return project
  
  @staticmethod
  def update_project(*,tenant_id:int,project_id:int,user_id:int,data:dict):
    project = ProjectSelectors.get_project_by_id(project_id=project_id)
    if not project:
      raise InvalidTenant("Project does not exist.")
    
    if "project_name" in data:
      project.project_name = data["project_name"]
      
    if "project_description" in data:
      project.project_description = data["project_description"]
      
    if "start_date" in data:
      project.start_date = data["start_date"]
    
    if "end_date" in data:
      project.end_date = data["end_date"]
      
    project.updated_by_id = user_id
    
    project.save()
    return project
  
    
  @staticmethod
  def add_project_member(tenant_id:int, project_id:int, user_ids:list[int]):
    if not ProjectSelectors.get_project_by_id(project_id):
      raise InvalidTenant("Project does not exist.")
    
    valid_users = User.objects.filter(
        tenant_id=tenant_id,
        user_id__in=user_ids
    ).values_list("user_id", flat=True)
    
    valid_user_ids = set(valid_users)
    
    if len(valid_user_ids) != len(user_ids):
      raise InvalidTenant("Some users do not belong to the tenant.")
    
    existing_members = ProjectMember.objects.filter(
        tenant_id=tenant_id,
        project_id=project_id,
        user_id__in=user_ids
    ).values_list("user_id", flat=True)
    
    existing_user_ids = set(existing_members)
    
    new_user_ids = [uid for uid in user_ids if uid not in existing_user_ids]
    
    if not new_user_ids:
        return []
    members = [
        ProjectMember(
            tenant_id=tenant_id,
            project_id=project_id,
            user_id=user_id
        )
        for user_id in new_user_ids
    ]

    ProjectMember.objects.bulk_create(members)

    return members
  
  
  @staticmethod
  def remove_project_member(tenant_id:int, project_id:int, user_id:int):
    project = ProjectSelectors.get_project_by_id(project_id=project_id)
    if not project:
      raise InvalidTenant("Project does not exist.")
    
    if not ProjectSelectors.is_user_project_member(tenant_id=tenant_id, project_id=project_id, user_id=user_id):
      raise InvalidTenant("User is not a member of the project.")
    
    if project.created_by == user_id:
      raise PermissionDenied("Project creator cannot be removed from the project.")
    
    member = ProjectMember.objects.filter(
      tenant_id = tenant_id,
      project_id = project_id,
      user_id = user_id
    ).first()

    if not member:
      raise InvalidTenant("Project member does not exist.")
    
    member.delete()
    return True
  
  
  