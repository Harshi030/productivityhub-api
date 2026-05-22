from rest_framework import serializers

class CreateWorkItemSerializer(serializers.Serializer):
  title = serializers.CharField(max_length = 200)
  title_description = serializers.CharField(required = False, allow_null = True)
  status_id = serializers.IntegerField()
  priority_id = serializers.IntegerField()
  due_date = serializers.DateField(required = False, allow_null = True)

  def validate(self, attrs):
    title = attrs.get("title")
    status_id = attrs.get("status_id")
    priority_id = attrs.get("priority_id")

    if not title.strip() or not status_id or not priority_id:
      raise serializers.ValidationError("Title,status_id and priority_id are cannot be empty.")
    
    return attrs
  
class WorkItemListSerializer(serializers.Serializer):
  work_item_id = serializers.IntegerField()
  title = serializers.CharField()
  title_description = serializers.CharField()
  due_date = serializers.DateField()
  status = serializers.SerializerMethodField()
  priority = serializers.SerializerMethodField()
  created_by = serializers.SerializerMethodField()
  assignees = serializers.SerializerMethodField()
  created_at = serializers.DateTimeField()
  
  def get_status(self, obj):
    return {
        "status_id": obj.status.status_id,
        "status_name": obj.status.status_name
    }
    
  def get_priority(self, obj):
    return {
        "priority_id": obj.priority.priority_id,
        "priority_name": obj.priority.priority_name
    }
  
  def get_created_by(self, obj):
    return {
        "user_id": obj.created_by.user_id,
        "full_name": obj.created_by.full_name
    }
  
  def get_assignees(self, obj):
    return [
      {
        "user_id": a.user.user_id,
        "full_name": a.user.full_name
      }
      for a in obj.assignees.all()
    ]


class WorkItemDetailSerializer(serializers.Serializer):
  work_item_id = serializers.IntegerField()
  title = serializers.CharField()
  title_description = serializers.CharField()
  due_date = serializers.DateField()
  status = serializers.CharField(source="status.status_name")
  priority = serializers.CharField(source="priority.priority_name")
  created_by = serializers.SerializerMethodField()
  created_at = serializers.DateTimeField()
  assignees = serializers.SerializerMethodField()
  
  def get_created_by(self, obj):
    return {
        "user_id": obj.created_by.user_id,
        "full_name": obj.created_by.full_name
    }
  
  def get_assignees(self, obj):
    return [
      {
        "user_id": a.user.user_id,
        "full_name": a.user.full_name
      }
      for a in obj.assignees.all()
    ]


class AssignRemoveWorkItemSerializer(serializers.Serializer):
  user_id = serializers.IntegerField()
  
class AssignWorkItemListSerializer(serializers.Serializer):
  work_item_assignee_id = serializers.IntegerField()
  user_id = serializers.IntegerField(source="user.user_id")
  full_name = serializers.CharField(source="user.full_name")


class CreateWorkItemCommentSerializer(serializers.Serializer):
  comment_text = serializers.CharField()
  
class WorkItemCommentListSerializer(serializers.Serializer):
  comment_id = serializers.IntegerField()
  comment_text = serializers.CharField()
  created_at = serializers.DateTimeField()
  created_by = serializers.IntegerField(source = "user.user_id")
  full_name = serializers.CharField(source = "user.full_name")
  
class UpdateWorkItemSerializer(serializers.Serializer):
  title = serializers.CharField(
    max_length=200,
    required=False,
    allow_blank = False,
    trim_whitespace=True
    )
  title_description = serializers.CharField(required=False, allow_blank=True,trim_whitespace=True)
  due_date = serializers.DateField(required=False, allow_null=True)
  status_id = serializers.IntegerField(required=False)
  priority_id = serializers.IntegerField(required=False)


class WorkItemStatusListSerializer(serializers.Serializer):
  status_id = serializers.IntegerField()
  status_name = serializers.CharField()
  
class WorkItemPriorityListSerializer(serializers.Serializer):
  priority_id = serializers.IntegerField()
  priority_name = serializers.CharField()