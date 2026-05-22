from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import LoginSerializer,CurrentUserSerializer
from .services import AuthService
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
from common.permissions import HasTenantContext
from apps.users.services import UserService
# Create your views here.

refresh_lifetime = settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"]

class LoginView(APIView):
  permission_classes = []

  def post(self,request):
    serializer = LoginSerializer(data = request.data)
    serializer.is_valid(raise_exception = True)

    try:
      data = AuthService.login_user(**serializer.validated_data)
      
      if not data["status"]:
        return Response(
          {"message": data.get("message"), "success": False},
          status=status.HTTP_200_OK
        )
        
      tokens = data["tokens"]
      access_token = tokens["access"]
      refresh_token = tokens["refresh"]
      
      response  = Response({
        "message": data.get("message"),
        "access_token": access_token,
        "success": True
      },status = status.HTTP_200_OK)
      
      response .set_cookie(
        key = "refresh_token",
        value = refresh_token,
        httponly= True,
        secure=not settings.DEBUG,
        samesite= "Lax",
        max_age=int(refresh_lifetime.total_seconds()),
        path="/api/auth/refresh"
      )

      return response 
    except Exception as e:
      return Response({"message": str(e)}, status = status.HTTP_401_UNAUTHORIZED)
    

class RefreshTokenView(APIView):
  permission_classes = []
  
  def post(self, request):
    refresh_token = request.COOKIES.get("refresh_token")
    
    if not refresh_token:
      return Response({"message": "Refresh token not provided", "success": False}, status = status.HTTP_401_UNAUTHORIZED)
    
    try:
      refresh = RefreshToken(refresh_token)
      access_token = str(refresh.access_token)
      
      return Response(
        {
          "message": "Refresh token is valid",
          "access_token": access_token,
          "success": True
        }, status = status.HTTP_200_OK
      ) 
    except Exception as e:
      return Response({"message": "Refresh token not provided","success": False}, status = status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
  permission_classes = []
  
  def post(self, request):
    response = Response({
      "message": "Logged out successfully",
      "success": True
    },status= status.HTTP_200_OK)
    
    response.delete_cookie(
            key="refresh_token",
            path="/api/auth/refresh"
        )
    
    return response

class CurrentUserView(APIView):
  permission_classes = [HasTenantContext]
  
  def get(self, request):
    user = UserService.get_user_by_id(
      tenant_id=request.tenant_id,
      user_id=request.user_id
    )
    
    if not user:
      return Response({
        "message":"User not found",
        "success":False
      },status=status.HTTP_200_OK)
      
    role = UserService.get_assigned_primary_role(
      tenant_id=request.tenant_id,
      user_id=request.user_id
    )
    
    data = {
            "user_id": user.user_id,
            "email": user.email,
            "full_name": user.full_name,
            "is_active": user.is_active,
            "role": role
        }
    
    serializer = CurrentUserSerializer(data)
    
    return Response({
      "message":"User data retrieved successfully",
      "data":serializer.data,
      "success":True
    },status=status.HTTP_200_OK)
    
    