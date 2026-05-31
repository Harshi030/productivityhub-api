from django.db import models
from apps.tenants.models import Tenant
from apps.projects.models import Project
from apps.users.models import User

# Create your models here.
class WorkItemStatus(models.Model):
  status_id = models.AutoField(primary_key=True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="work_item_statuses"
  )
  status_name = models.CharField(max_length = 50)
  sort_order = models.IntegerField()

  class Meta:
    db_table ="app_core.work_item_statuses"
    managed  = False


class WorkItemPriority(models.Model):
  priority_id = models.AutoField(primary_key=True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="work_item_priorities"
  )
  priority_name = models.CharField(max_length = 50)
  task_level = models.IntegerField()

  class Meta:
    db_table = "app_core.work_item_priorities"
    managed = False

class WorkItem(models.Model):
  work_item_id = models.AutoField(primary_key = True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="work_items"
  )
  project = models.ForeignKey(
    Project,
    db_column="project_id",
    on_delete=models.DO_NOTHING,
    related_name="work_items"
  )
  title = models.CharField(max_length=200)
  title_description = models.TextField(null=True)
  status = models.ForeignKey(
    WorkItemStatus,
    db_column="status_id",
    on_delete=models.DO_NOTHING,
    related_name="work_items"
  )
  priority = models.ForeignKey(
    WorkItemPriority,
    db_column="priority_id",
    on_delete=models.DO_NOTHING,
    related_name="work_items"
  )
  due_date = models.DateField(null=True)
  created_by = models.ForeignKey(
    User,
    db_column="created_by",
    on_delete=models.DO_NOTHING,
    related_name="created_work_items"
  )
  created_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    db_table= "app_core.work_items"
    managed = False


class WorkItemAssignee(models.Model):
  work_item_assignee_id = models.AutoField(primary_key=True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="work_item_assignees"
  )
  work_item = models.ForeignKey(
    WorkItem,
    db_column="work_item_id",
    on_delete=models.DO_NOTHING,
    related_name="assignees"
  )
  user = models.ForeignKey(
    User,
    db_column="user_id",
    on_delete=models.DO_NOTHING,
    related_name="assigned_work_items"
  )

  class Meta:
    db_table = "app_core.work_item_assignees"
    unique_together = (
      ("tenant_id","work_item_id","user_id"),
    )
    managed = False

class WorkItemComment(models.Model):
  comment_id = models.AutoField(primary_key=True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="work_item_comments"
  )
  work_item = models.ForeignKey(
    WorkItem,
    db_column="work_item_id",
    on_delete=models.DO_NOTHING,
    related_name="comments"
  )
  user = models.ForeignKey(
    User,
    db_column="user_id",
    on_delete=models.DO_NOTHING,
    related_name="work_item_comments"
  )
  comment_text = models.TextField()
  created_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    db_table = "app_core.work_item_comments"
    managed = False


class WorkItemAttachment(models.Model):
  attachment_id = models.AutoField(primary_key=True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="work_item_attachments"
  )
  work_item = models.ForeignKey(
    WorkItem,
    db_column="work_item_id",
    on_delete=models.DO_NOTHING,
    related_name="attachments"
  )
  file_name = models.CharField(max_length=255)
  file_url = models.CharField(max_length=500)
  uploaded_by = models.ForeignKey(
    User,
    db_column="user_id",
    on_delete=models.DO_NOTHING,
    related_name="uploaded_work_item_attachments"
  )
  uploaded_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    db_table = "app_core.work_item_attachments"
    managed = False
  