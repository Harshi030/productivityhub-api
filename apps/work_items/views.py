from rest_framework.response import Response
from rest_framework import status
from apps.projects.selectors import ProjectSelectors
from .selectors import WorkItemSelectors
from .services import WorkItemService
from .permissions import CanViewWorkItem,CanEditWorkItem,CanAssignWorkItem,CanCommentOnWorkItem,CanDeleteCommentOnWorkItem
from common.permissions import HasTenantContext
from rest_framework.views import APIView
from .serializers import CreateWorkItemSerializer,WorkItemDetailSerializer,WorkItemListSerializer,AssignRemoveWorkItemSerializer,CreateWorkItemCommentSerializer,UpdateWorkItemSerializer,AssignWorkItemListSerializer,WorkItemCommentListSerializer,WorkItemStatusListSerializer,WorkItemPriorityListSerializer
from common.pagination import StandardResultsSetPagination

# Create your views here.
class ProjectWorkItemListCreateView(APIView):
  permission_classes = [HasTenantContext]

  def get(self,request,project_id:int):
    work_items = WorkItemSelectors.get_work_item_for_project(
      tenant_id=request.tenant_id,
      project_id=project_id
    )
    paginator = StandardResultsSetPagination()
    paginated_qs = paginator.paginate_queryset(work_items, request)
    
    serializers = WorkItemListSerializer(paginated_qs, many = True)
    return Response({
      "count": paginator.page.paginator.count,
      "data": serializers.data,
      "message": "Work items fetched successfully",
      "success": True
    },status=status.HTTP_200_OK)
  
  def post(self,request,project_id:int):
    if not ProjectSelectors.is_user_project_member(
      tenant_id=request.tenant_id,
      project_id=project_id,
      user_id=request.user_id
    ):
      return Response({
        "message":"Only project members can create work items",
        "success":False
      },status=status.HTTP_200_OK)
      
    serializer = CreateWorkItemSerializer(data = request.data)
    serializer.is_valid(raise_exception=True)

    work_item = WorkItemService.create_work_item(
      tenant_id=request.tenant_id,
      project_id=project_id,
      created_by=request.user_id,
      **serializer.validated_data,
    )

    if not work_item:
      return Response({
        "message":"Failed to created work item",
        "success":False
      },status=status.HTTP_200_OK)
    
    return Response({
      "message":"Work item created successfully",
      "data":WorkItemDetailSerializer(work_item).data,
      "success":True
    },status= status.HTTP_200_OK)
  

class WorkItemDetailView(APIView):
  permission_classes = [HasTenantContext,CanViewWorkItem]

  def get(self,request,project_id:int,work_item_id:int):
    work_item = WorkItemSelectors.get_work_item_by_id(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id
    )

    if not work_item:
      return Response({
        "message":"Work item not found",
        "success":False
      },status=status.HTTP_200_OK)
    
    serializer = WorkItemDetailSerializer(work_item)

    return Response({
      "message":"Work item details fetched successfully",
      "data":serializer.data,
      "success":True
    },status= status.HTTP_200_OK)

class WorkItemAssignRemoveView(APIView):
  permission_classes=[HasTenantContext,CanAssignWorkItem]
  
  def post(self,request,project_id:int,work_item_id:int):
    serializer = AssignRemoveWorkItemSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    assign = WorkItemService.assign_user_to_work_item(
        tenant_id=request.tenant_id,
        work_item_id=work_item_id,
        user_id=serializer.validated_data["user_id"],
    )

    if not assign:
      return Response({
        "message":"Failed to assign user",
        "success":False
      },status=status.HTTP_200_OK)
    
    return Response({
      "message":"User assigned to work item successfully",
      "success":True
    },status= status.HTTP_200_OK)
    
  def delete(self,request,project_id:int,work_item_id:int):
    serializer = AssignRemoveWorkItemSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    remove_assign = WorkItemService.remove_user_from_work_item(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id,
      user_id=serializer.validated_data["user_id"]
    )
    
    if not remove_assign:
      return Response({
        "message":"Failed to remove assigned user",
        "success":False
      },status=status.HTTP_200_OK)
      
    return Response({
      "message":"Removed assigned user successfully.",
      "success":True
    },status=status.HTTP_200_OK)
    
  
class WorkItemAssigneeListView(APIView):
  permission_classes = [HasTenantContext, CanViewWorkItem]
  
  def get(self, request, project_id: int, work_item_id: int):
    assignees = WorkItemSelectors.get_assignees_for_work_item(
        tenant_id=request.tenant_id,
        work_item_id=work_item_id,
    )
    serializer = AssignWorkItemListSerializer(assignees, many=True)
    return Response({
        "message": "Assignees fetched successfully",
        "data": serializer.data,
        "success": True
    }, status=status.HTTP_200_OK)
    
class WorkItemCommentCreateView(APIView):
  permission_classes = [ HasTenantContext,CanCommentOnWorkItem]

  def post(self,request,project_id:int,work_item_id:int):
    serializer = CreateWorkItemCommentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    comment = WorkItemService.add_comment_to_work_item(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id,
      user_id=request.user_id,
      comment_text=serializer.validated_data["comment_text"]
    )

    if not comment:
      return Response({
        "message":"Failed to add comment",
        "success":False
      },status=status.HTTP_200_OK)
    
    return Response({
      "message":"Comment added successfully",
      "success":True
    },status= status.HTTP_200_OK)
    
class WorkItemCommentListView(APIView):
  permission_classes= [HasTenantContext,CanViewWorkItem]
  
  def get(self,request,project_id:int,work_item_id:int):
    comments = WorkItemSelectors.get_comments_for_work_item(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id
    )
    
    serializer = WorkItemCommentListSerializer(comments,many=True)
    
    return Response({
      "message":"Comments fetched successfully.",
      "data":serializer.data,
      "success":True
    },status=status.HTTP_200_OK)

class WorkItemCommentDeleteView(APIView):
  permission_classes = [HasTenantContext,CanDeleteCommentOnWorkItem]
  
  def delete(self,request,project_id:int,work_item_id:int,comment_id:int):
    delete_comment = WorkItemService.delete_work_item_comment(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id,
      comment_id=comment_id
    )
    
    if not delete_comment:
      return Response({
        "message":"Failed to delete comment",
        "success":False
      },status=status.HTTP_200_OK)
      
    return Response({
      "message":"Comment deleted successfully",
      "success":True
    },status=status.HTTP_200_OK)
    
    
class WorkItemUpdateView(APIView):
  permission_classes = [HasTenantContext,CanEditWorkItem]
  
  def patch(self,request,project_id:int,work_item_id:int):
    serializer = UpdateWorkItemSerializer(data = request.data)
    serializer.is_valid(raise_exception=True)
    
    work_item = WorkItemService.update_work_item(
      tenant_id=request.tenant_id,
      work_item_id=work_item_id,
      user_id=request.user_id,
      data=serializer.validated_data,
    )
    
    if not work_item:
      return Response({
        "message":"Failed to update work item",
        "success":False
      },status=status.HTTP_200_OK)
      
    return Response(
        {
                "message": "Work item updated successfully",
                "data": WorkItemDetailSerializer(work_item).data,
                "success": True,
            },
            status=status.HTTP_200_OK,
        )
    
class WorkItemStatusListView(APIView):
  permission_classes = [HasTenantContext]
  
  def get(self,request,project_id:int):
    statuses = WorkItemSelectors.get_status_for_tenant(tenant_id=request.tenant_id)
    serializer = WorkItemStatusListSerializer(statuses,many=True)
    return Response({
      "message":"Work item statuses fetched successfully",
      "data":serializer.data,
      "success":True
    },status=status.HTTP_200_OK)
    
class WorkItemPriorityListView(APIView):
  permission_classes = [ HasTenantContext ]
  
  def get(self,request,project_id:int):
    priotities = WorkItemSelectors.get_priorities_for_tenant(tenant_id = request.tenant_id)
    serializer = WorkItemPriorityListSerializer(priotities,many=True)
    
    return Response({
      "message":"Work item priorities fetched successfully",
      "data":serializer.data,
      "success":True
    },status=status.HTTP_200_OK)