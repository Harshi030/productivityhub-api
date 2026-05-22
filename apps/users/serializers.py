from rest_framework import serializers

class UserAssignSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    full_name = serializers.CharField()