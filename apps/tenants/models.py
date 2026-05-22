from django.db import models

# Create your models here.
class Tenant(models.Model):
  tenant_id = models.AutoField(primary_key= True)
  tenant_name = models.CharField(max_length= 150,unique= True)
  plan_type = models.CharField(max_length = 50)
  is_active = models.BooleanField(null=True)
  created_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    db_table = 'app_core.tenants'
    managed = False

  def __str__(self):
    return self.tenant_name
