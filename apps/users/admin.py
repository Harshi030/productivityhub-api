from django.contrib import admin
from django.contrib.auth.hashers import make_password
from .models import User, Role, UserRole

# Register your models here.
class UserAdmin(admin.ModelAdmin):
  list_display = ("user_id", "tenant", "email", "full_name", "is_active", "created_at")
  search_fields = ("email", "full_name")
  list_filter = ("is_active", "created_at")
  autocomplete_fields = ("tenant",)

  def save_model(self, request, obj, form, change):
    if not change:  # Only hash the password when creating a new user
      obj.password_hash = make_password(obj.password_hash)
    return super().save_model(request, obj, form, change)

class RoleAdmin(admin.ModelAdmin):
  list_display = ("role_id","role_name")
  search_fields = ("role_name",)

class UserRoleAdmin(admin.ModelAdmin):
  list_display = ("user_role_id", "tenant", "user_id", "role_id")
  autocomplete_fields = ("tenant","user")

admin.site.register(User, UserAdmin)
admin.site.register(Role, RoleAdmin)
admin.site.register(UserRole, UserRoleAdmin)