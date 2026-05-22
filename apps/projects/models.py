from django.db import models
from apps.tenants.models import Tenant
from apps.users.models import User

# Create your models here.
class Project(models.Model):
  project_id = models.AutoField(primary_key = True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="tenant_projects"
  )
  project_name = models.CharField(max_length = 200)
  project_description = models.TextField()
  created_by = models.ForeignKey(
    User,
    db_column="created_by",
    on_delete=models.DO_NOTHING,
    related_name="created_projects"
  )
  updated_by = models.ForeignKey(
    User,
    db_column="updated_by",
    on_delete=models.DO_NOTHING,
    related_name="updated_projects"
  )
  start_date = models.DateField(null=True)
  end_date = models.DateField(null=True)
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)
  

  class Meta:
    db_table = "app_core.projects"
    managed = False


class ProjectMember(models.Model):
  project_member_id = models.AutoField(primary_key=True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="tenant_projects_members"
  )
  project = models.ForeignKey(
    Project,
    db_column="project_id",
    on_delete=models.DO_NOTHING,
    related_name="members"
  )
  user = models.ForeignKey(
    User,
    db_column="user_id",
    on_delete=models.DO_NOTHING,
    related_name="project_memberships"
  )
  joined_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    db_table = "app_core.project_members"
    managed = False
    unique_together = (
      ("tenant", "project", "user"),
    )