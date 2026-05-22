from rest_framework import serializers

class LoginSerializer(serializers.Serializer):
  tenant_id = serializers.CharField()
  email = serializers.EmailField()
  password = serializers.CharField(write_only=True)

  def validate(self, attrs):
    tenant_id = attrs.get("tenant_id")
    email = attrs.get("email")
    password = attrs.get("password")

    if not tenant_id or not email or not password:
      raise serializers.ValidationError("tenant_id, email and password are required")

    return attrs

class CurrentUserSerializer(serializers.Serializer):
  user_id = serializers.IntegerField()
  email = serializers.CharField()
  full_name = serializers.CharField()
  is_active = serializers.BooleanField()
  role = serializers.CharField()
  