from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import UserService

from common.permissions import IsTenantAdmin,HasTenantContext
from .serializers import UserAssignSerializer
# Create your views here.


class GetUsersForProjectAssign(APIView):
  
  permission_classes = [HasTenantContext,IsTenantAdmin]
  
  def get(self,request,project_id:int):
    users = UserService.get_users_for_project_assign(tenant_id= request.tenant_id,project_id=project_id)
    
    serializer = UserAssignSerializer(users, many=True)
    return Response({
      "message":"Reterived users successfully",
      "success":True,
      "data":serializer.data
    },status= status.HTTP_200_OK)
    