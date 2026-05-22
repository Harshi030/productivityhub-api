from rest_framework.permissions import BasePermission

class HasTenantContext(BasePermission):

  message = "Tenant context missing or invalid"

  def has_permission(self, request, view):
    return bool(
      getattr(request, 'tenant_id', None)
      and getattr(request, 'user_id', None)
    )

class IsTenantAdmin(BasePermission):
  message = "Admin role required"

  def has_permission(self, request, view):
    return request.role == 'Admin'
