from .models import Tenant
from common.exceptions import TenantAlreadyExists, InvalidTenant

class TenantService:

  @staticmethod
  def create_tenant(*,tenant_name:str, plan_type:str):
    tenant_name = tenant_name.strip()

    if not tenant_name:
      raise InvalidTenant("Tenant name cannot be empty.")
    
    if not plan_type.strip():
      raise InvalidTenant("Plan type cannot be empty.")
    
    if Tenant.objects.filter(tenant_name = tenant_name).exists():
      raise TenantAlreadyExists()
    
    try:
      return Tenant.objects.create(
        tenant_name = tenant_name,
        plan_type = plan_type.strip()
      )
    except Exception as e:
      raise InvalidTenant("Failed to create tenant.") from e
    
  @staticmethod
  def deactivate_tenant(*,tenant_id:int):
    tenant = Tenant.objects.filter(tenant_id = tenant_id).first()

    if not tenant:
      raise InvalidTenant("Tenant not found.")
    
    tenant.is_active = False
    tenant.save()
    return tenant
  
  @staticmethod
  def get_active_tenant(tenant_id:int):
    tenant = Tenant.objects.filter(
      tenant_id = tenant_id,
      is_active = True
    ).first()

    if not tenant:
      raise InvalidTenant("Active tenant not found.")
    
    return tenant
  
  @staticmethod 
  def get_active_tenant_by_name(tenant_name:str):
    tenant = Tenant.objects.filter(
      tenant_name = tenant_name,
      is_active = True
    ).first()
    
    return tenant