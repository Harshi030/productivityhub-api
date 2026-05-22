from rest_framework.exceptions import ValidationError

class TenantAlreadyExists(ValidationError):
  default_detail = "Tenant with the given name already exists."

class InvalidTenant(ValidationError):
  default_detail = "Invalid tenant."