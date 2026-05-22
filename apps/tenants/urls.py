from django.urls import path
from .views import TenantReadView

urlpatterns = [
    path("<str:tenant_name>/", TenantReadView.as_view())
]
