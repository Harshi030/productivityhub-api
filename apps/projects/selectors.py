from .models import Project,ProjectMember

class ProjectSelectors:
  @staticmethod
  def get_projects_by_tenant(tenant_id):
    return Project.objects.filter(tenant_id = tenant_id).order_by("-created_at")
  
  @staticmethod
  def get_projects_by_user(tenant_id, user_id):
    return Project.objects.filter(
      tenant_id = tenant_id,
      user_id = user_id
    ).order_by("-created_at")
  
  @staticmethod
  def get_project_by_id(project_id):
    return Project.objects.filter(project_id = project_id).first()
  
  @staticmethod
  def is_user_project_member(tenant_id, project_id, user_id):
    return ProjectMember.objects.filter(
      tenant_id = tenant_id,
      project_id = project_id,
      user_id = user_id
    )
    
  @staticmethod
  def get_project_members(tenant_id:int,project_id:int):
    return (
      ProjectMember.objects.filter(
        tenant_id = tenant_id,
        project_id = project_id
      ).select_related("user")
      .prefetch_related(
        "user__user_roles__role"
      )
      .order_by("-joined_at")
    )