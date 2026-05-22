from rest_framework import serializers

class AddOrUpdateProjectSerializer(serializers.Serializer):
  project_name = serializers.CharField(max_length = 200, error_messages = {"required": "project_name is required.", "blank": "project_name cannot be blank.", "max_length": "project_name cannot exceed 200 characters."})
  project_description = serializers.CharField(allow_blank = True)
  start_date = serializers.DateField(required = False, allow_null = True)
  end_date = serializers.DateField(required = False, allow_null = True)

  def validate(self, attrs):
    start_date = attrs.get("start_date")
    end_date = attrs.get("end_date")
    project_name = attrs.get("project_name")


    if not project_name:
      raise serializers.ValidationError("project_name is required.")

    if start_date and end_date and start_date > end_date:
      raise serializers.ValidationError("start_date cannot be after end_date.")
    
    if end_date and end_date < start_date:
      raise serializers.ValidationError("end_date cannot be before start_date.")
    

    return attrs
  
class ProjectListSerializer(serializers.Serializer):
  project_id = serializers.IntegerField()
  project_name = serializers.CharField(max_length = 200)
  project_description = serializers.CharField()
  created_by = serializers.SerializerMethodField()
  start_date = serializers.DateField(allow_null = True)
  end_date = serializers.DateField(allow_null = True)
  created_at = serializers.DateTimeField()
  
  def get_created_by(self, obj):
    return {
        "user_id": obj.created_by.user_id,
        "full_name": obj.created_by.full_name
    }


class ProjectDetailSerializer(serializers.Serializer):
  project_id = serializers.IntegerField()
  project_name = serializers.CharField(max_length = 200)
  project_description = serializers.CharField()
  created_by = serializers.SerializerMethodField()
  start_date = serializers.DateField(allow_null = True)
  end_date = serializers.DateField(allow_null = True)
  created_at = serializers.DateTimeField()
  
  def get_created_by(self, obj):
    return {
        "user_id": obj.created_by.user_id,
        "full_name": obj.created_by.full_name
    }

class AddProjectMemberSerializer(serializers.Serializer):
  user_ids = serializers.ListField(
    child = serializers.IntegerField(),
    allow_empty = False,
    error_messages = {
      "required": "user_ids is required.",
      "allow_empty": "user_ids list cannot be empty."
    }
  )
  
  def validate_user_ids(self, value):
      if len(value) != len(set(value)):
          raise serializers.ValidationError(
              "user_ids list must contain unique values."
          )
      return value
  
class ProjectMemberListSerializer(serializers.Serializer):
  project_member_id = serializers.IntegerField()
  user_id = serializers.IntegerField(source = "user.user_id")
  full_name = serializers.CharField(source = "user.full_name")
  joined_at = serializers.DateTimeField()
  role = serializers.SerializerMethodField()
  
  def get_role(self, obj):
    roles = obj.user.user_roles.all()

    if roles:
      return roles[0].role.role_name  # take first role

    return "Member"  # fallback
    