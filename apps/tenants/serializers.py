from rest_framework import serializers

class TenantDetailSerializer(serializers.Serializer):
  tenant_id = serializers.IntegerField(read_only = True)
  tenant_name = serializers.CharField()