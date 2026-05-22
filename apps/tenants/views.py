from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .services import TenantService
from rest_framework import status
from .serializers import TenantDetailSerializer
# Create your views here.

class TenantReadView(APIView):
  permission_classes = []
  
  def get(self, request, tenant_name: str):
    if not tenant_name.strip():
      return Response(
        {
          "message":"Tenant name cannot be empty.",
          "success": False
        },status=status.HTTP_200_OK
      )
    tenant = TenantService.get_active_tenant_by_name(tenant_name=tenant_name)
    
    if not tenant:
      return Response (
        {
          "message" : "Tenant not found.",
          "success": False,
        },status=status.HTTP_200_OK
      )
    
    serializer = TenantDetailSerializer(tenant)
      
    return Response(
      {
        "message":"Tenant retrieved successfully.",
        "success": True,
        "data" : serializer.data
      },status=status.HTTP_200_OK
    )