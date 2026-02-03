from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Dataset, Equipment


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = ['id', 'name', 'type', 'flowrate', 'pressure', 'temperature']


class DatasetSerializer(serializers.ModelSerializer):
    equipment = EquipmentSerializer(many=True, read_only=True)
    uploaded_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Dataset
        fields = [
            'id', 'name', 'uploaded_at', 'uploaded_by', 'file_path',
            'total_count', 'avg_flowrate', 'avg_pressure', 'avg_temperature',
            'equipment_types', 'equipment'
        ]
        read_only_fields = ['uploaded_at']


class DatasetSummarySerializer(serializers.ModelSerializer):
    """Lightweight serializer without equipment details"""
    uploaded_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Dataset
        fields = [
            'id', 'name', 'uploaded_at', 'uploaded_by',
            'total_count', 'avg_flowrate', 'avg_pressure', 'avg_temperature',
            'equipment_types'
        ]
