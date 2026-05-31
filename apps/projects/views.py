from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import AddOrUpdateProjectSerializer,ProjectListSerializer,ProjectDetailSerializer,AddProjectMemberSerializer,ProjectMemberListSerializer
from .services import ProjectService
from .selectors import ProjectSelectors
from common.permissions import IsTenantAdmin,HasTenantContext
from django.core.cache import cache
# Create your views here.

class ProjectListCreateView(APIView):
  permission_classes = [HasTenantContext]

  def get(self,request):
  
    # if request.role == "Admin":
    #   cache_key = f"projects:tenant:{request.tenant_id}:admin"
    # else:
    #   cache_key = f"projects:tenant:{request.tenant_id}:user:{request.user_id}"
      
    # cached_projects = cache.get(cache_key)
    
    # if cached_projects is not None:
    #   print("Cache hit")
      
    #   return Response({
    #     "message":"Projects retrieved successfully",
    #     "data":cached_projects,
    #     "success":True
    #   },status = status.HTTP_200_OK)
    
    # print("Cache miss")
    
    if request.role == "Admin":
      projects = ProjectSelectors.get_projects_by_tenant(tenant_id = request.tenant_id)
    else:
      projects = ProjectSelectors.get_projects_by_user(tenant_id = request.tenant_id, user_id = request.user_id)
      
    serializer = ProjectListSerializer(projects, many = True)
    response_data = serializer.data
    
    # cache.set(cache_key, response_data, timeout = 300) # Cache for 5 minutes
    
    return Response({
      "message": projects.exists() and "Projects retrieved successfully" or "No projects found",
      "data": serializer.data,
      "success": projects.exists() and True or False
    }, status = status.HTTP_200_OK)
  
  def post(self,request):
    if request.role != "Admin":
      return Response({"success":False,"message": "Only tenant admins can create projects"}, status = status.HTTP_200_OK) 
    
    serializer = AddOrUpdateProjectSerializer(data = request.data)
    serializer.is_valid(raise_exception = True)

    project = ProjectService.create_project(
      tenant_id = request.tenant_id,
      project_name = serializer.validated_data['project_name'],
      project_description = serializer.validated_data['project_description'],
      created_by = request.user_id,
      start_date = serializer.validated_data['start_date'],
      end_date = serializer.validated_data['end_date']
    )
    
    if not project:
      return Response({"success":False,"message": "Failed to create project"}, status = status.HTTP_200_OK)
    
    # cache_key_admin = f"projects:tenant:{request.tenant_id}:admin"
    
    # cache.delete(cache_key_admin)

    return Response({
      "message":"Project created successfully",
      "success":True,
      "data": ProjectDetailSerializer(project).data
    },status = status.HTTP_200_OK)
  
  

class ProjectDetailView(APIView):
  permission_classes = [HasTenantContext]

  def get(self,request,project_id):
    project = ProjectSelectors.get_project_by_id(project_id= project_id)

    if not project:
      return Response({
        "message":"Project not found",
        "success":False
      }, status = status.HTTP_200_OK)

    if not ProjectSelectors.is_user_project_member(tenant_id = request.tenant_id,project_id=project_id, user_id=request.user_id) and request.role != "Admin":
      return Response({
        "message":"You do not have permission to view this project",
        "success": False
      },status= status.HTTP_200_OK)
    
    serializer = ProjectDetailSerializer(project)
    return Response({
      "message": "Project retrieved successfully",
      "success":True,
      "data":serializer.data
    },status = status.HTTP_200_OK)
  
  def patch(self,request,project_id:int):
    if request.role != "Admin":
      return Response({"success":False,"message": "Only tenant admins can edit projects"}, status = status.HTTP_200_OK)
    
    serializer = AddOrUpdateProjectSerializer(data = request.data, partial=True)
    serializer.is_valid(raise_exception = True) 
    
    project =  ProjectService.update_project(
      tenant_id= request.tenant_id,
      project_id=project_id,
      user_id = int(request.user_id),
      data=serializer.validated_data
    )
    
    if not project:
      return Response({"success":False,"message": "Failed to update project"}, status = status.HTTP_200_OK)
  
    return Response({
      "message":"Project updated successfully",
      "success":True,
      "data": ProjectDetailSerializer(project).data
    },status = status.HTTP_200_OK)
    
class ProjectMemberListCreateView(APIView):
  permission_classes = [HasTenantContext]
  def get(self,request,project_id:int):
    project_members = ProjectSelectors.get_project_members(
      tenant_id= request.tenant_id,
      project_id= project_id
    )
    
    serializer = ProjectMemberListSerializer(project_members, many = True)
    
    return Response({
      "message": project_members.count() > 0 and "Project members retrieved successfully" or "No project members found",
      "data": serializer.data,
      "success": project_members.count() > 0 and True or False
    }, status = status.HTTP_200_OK)
  
  
  def post(self,request,project_id:int):
    if request.role != "Admin":
      return Response({
        "message":"Only tenant admins can add project members",
        "success":False
      },status = status.HTTP_200_OK)
    
    serializer = AddProjectMemberSerializer(data = request.data)
    serializer.is_valid(raise_exception= True)
    
    user_ids = serializer.validated_data["user_ids"]

    members = ProjectService.add_project_member(
      tenant_id= request.tenant_id,
      project_id= project_id,
      user_ids = user_ids
    )
    
    if members is None:
      return Response({
        "message":"Failed to add project members",
        "success":False
      },status = status.HTTP_200_OK)
    
    return Response({
      "message":"Members added successfully",
      "success":True
    },status= status.HTTP_200_OK)

class ProjectMemberDeleteView(APIView):
  permission_classes = [HasTenantContext]

  def delete(self,request,project_id:int, user_id: int):
    if request.role != "Admin":
      return Response({
        "message":"Only tenant admins can remove project members",
        "success": False
      },status= status.HTTP_200_OK)
    
    if not project_id:
      return Response({
        "message":"project_id is required",
        "success":False
      },status = status.HTTP_200_OK)
    
    if not ProjectService.remove_project_member(
      tenant_id= request.tenant_id,
      user_id= user_id,
      project_id= project_id
    ):
      return Response({
        "message":"Failed to remove project member",
        "success":False
      },status= status.HTTP_200_OK)
    
    return Response({
      "message":"Project member removed successfully.",
      "success": True
    },status = status.HTTP_200_OK)
    