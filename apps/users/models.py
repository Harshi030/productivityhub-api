from django.db import models
from apps.tenants.models import Tenant

# Create your models here.
class User(models.Model):
  user_id = models.AutoField(primary_key = True)
  tenant = models.ForeignKey(
    Tenant,
    db_column="tenant_id",
    on_delete=models.DO_NOTHING,
    related_name="users"
  )
  email = models.EmailField(max_length=255)
  password_hash = models.CharField(max_length= 255)
  full_name = models.CharField(max_length= 150)
  is_active = models.BooleanField(null= True)
  created_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    db_table = "app_core.users"
    managed = False
    unique_together = (
        ("tenant_id", "email"),
        ("user_id", "tenant_id"),
      )
    
  def __str__(self):
    return f"{self.full_name} <{self.email}>"
  

class Role(models.Model):
  role_id = models.SmallAutoField(primary_key = True)
  role_name = models.CharField(max_length= 50, unique=True)

  class Meta:
    db_table = "app_core.roles"
    managed = False

  def __str__(self):
    return self.role_name
  
class UserRole(models.Model):
  user_role_id = models.AutoField(primary_key=True)
  tenant = models.ForeignKey(
        Tenant,
        db_column="tenant_id",
        on_delete=models.DO_NOTHING,
        related_name="user_roles"
    )
  user = models.ForeignKey(
        User,
        db_column = "user_id",
        on_delete=models.DO_NOTHING,
        related_name="user_roles"
  )

  role = models.ForeignKey(
        Role,
        db_column= "role_id",
        on_delete=models.DO_NOTHING,
        related_name="user_roles"
  )

  class Meta:
    db_table = "app_core.user_roles"
    managed = False
    unique_together = ("tenant_id", "user_id", "role_id")