from rest_framework_simplejwt.tokens import RefreshToken

def generate_jwt_token(*,user_id:int,tenant_id:int,role:str):
  refresh = RefreshToken()

  refresh['user_id'] = int(user_id)
  refresh['tenant_id'] = int(tenant_id)
  refresh['role'] = role

  return {
    'access': str(refresh.access_token),
    'refresh': str(refresh)
  }