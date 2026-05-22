from apps.users.services import UserService
from apps.tenants.services import TenantService
from common.jwt import generate_jwt_token

class AuthService:

  @staticmethod
  def login_user(tenant_id:int,email:str,password:str):
    tenant = TenantService.get_active_tenant(tenant_id=tenant_id)

    if not tenant:
      return {"message": "Invalid or inactive tenant","status": False}
    
    user = UserService.get_user_by_email(tenant_id = tenant_id, email = email)
    if not user:
      return {"message":"User not found", "status": False}
    
    if not user.is_active:
      return {"message":"User account is inactive","status": False}
    
    if not UserService.verify_user_password(user = user, raw_password = password):
      return {"message":"Invalid credentials", "status": False}
    
    role = UserService.get_assigned_primary_role(
      tenant_id = tenant_id,
      user_id = user.user_id
    )

    if not role:
      return {"message" : "No role assigned to the user", "status": False}
    
    tokens = generate_jwt_token(
      user_id = user.user_id,
      tenant_id = tenant_id,
      role = role
    )
    return {"message": "Login successful", "tokens": tokens, "status": True}
  