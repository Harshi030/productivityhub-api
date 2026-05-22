from .models import User,UserRole,Role
from common.exceptions import InvalidTenant
from django.contrib.auth.hashers import make_password,check_password

class UserService:

  @staticmethod
  def create_user(*,tenant_id:int,email:str,password_hash:str,full_name:str):
    if tenant_id is None or email is None or password_hash is None or full_name is None:
      raise InvalidTenant("tenant_id, email, password_hash and full_name are required fields.")
    
    if User.objects.filter(tenant__tenant_id=tenant_id, email=email).exists():
      raise InvalidTenant("A user with this email already exists for the tenant.")
    
    return User.objects.create(
      tenant_id = tenant_id,
      email = email,
      password_hash = make_password(password_hash),
      full_name = full_name,
      is_active = True
    )
  
  @staticmethod
  def assign_role_to_user(*,tenant_id:int,user_id:int,role_id:int):
    if tenant_id is None or user_id is None or role_id is None:
      raise InvalidTenant("tenant_id, user_id and role_id are required fields.")
    
    if not User.objects.filter(tenant_id=tenant_id, user_id=user_id).exists():
      raise InvalidTenant("User does not exist for the tenant.")
    
    if not Role.objects.filter(role_id=role_id).exists():
      raise InvalidTenant("Role does not exist.")
    
    if UserRole.objects.filter(tenant_id=tenant_id, user_id=user_id, role_id=role_id).exists():
      raise InvalidTenant("User already has this role assigned.")
    
    return UserRole.objects.create(
      tenant_id = tenant_id,
      user_id = user_id,
      role_id = role_id
    )
  
  @staticmethod
  def get_user_by_email(*,tenant_id:int,email:str):
    if tenant_id is None or email is None:
      raise InvalidTenant("tenant_id and email are required fields.")
    
    try:
      return User.objects.get(tenant_id=tenant_id, email=email, is_active=True)
    except User.DoesNotExist:
      return None
    
  @staticmethod
  def get_user_by_id(*,tenant_id:int,user_id:int):
    
    try:
      return User.objects.get(tenant_id = tenant_id, user_id = user_id, is_active=True)
    except User.DoesNotExist:
      return None
    
  @staticmethod
  def get_assigned_primary_role(*,tenant_id:int,user_id:int):
    
    role_name = (
        UserRole.objects
        .filter(tenant_id=tenant_id, user_id=user_id)
        .select_related("role")
        .values_list("role__role_name", flat=True)
        .first()
    )
    
    return role_name

  @staticmethod
  def verify_user_password(*,user:User,raw_password:str):
    return check_password(raw_password, user.password_hash)
  
  @staticmethod
  def get_users_for_project_assign(tenant_id : int,project_id:int):
    return User.objects.filter(
      tenant_id = tenant_id,
      is_active = True
    ).exclude(
      project_memberships__project_id = project_id
    ).order_by("full_name")
