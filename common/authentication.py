from rest_framework_simplejwt.authentication import JWTStatelessUserAuthentication


class TenantJWTAuthentication(JWTStatelessUserAuthentication):
  """
  Stateless JWT auth + tenant context extraction
  """
  def authenticate(self, request):
    auth_result = super().authenticate(request)
    if auth_result is None:
        return None
    user, validated_token = auth_result
    # Attach tenant context here (AFTER token validation)
    request.tenant_id = int(validated_token.get("tenant_id"))
    request.user_id = int(validated_token.get("user_id"))
    request.role = validated_token.get("role")
    return user, validated_token
