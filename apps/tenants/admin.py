from django.contrib import admin
from .models import Tenant

class TenantAdmin(admin.ModelAdmin):
  list_display = ('tenant_id', 'tenant_name', 'plan_type', 'is_active', 'created_at')
  search_fields = ('tenant_name',)
  list_filter = ('plan_type', 'is_active')

# Register your models here.
admin.site.register(Tenant, TenantAdmin)