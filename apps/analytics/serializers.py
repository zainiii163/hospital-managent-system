from rest_framework import serializers
from .models import Report, DashboardWidget, Metric


class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id', 'name', 'report_type', 'category', 'description',
            'generated_at', 'generated_by', 'generated_by_name',
            'data', 'file_path'
        ]
        read_only_fields = ['id', 'generated_at']
    
    def get_generated_by_name(self, obj):
        return obj.generated_by.get_full_name() if obj.generated_by else None


class DashboardWidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardWidget
        fields = [
            'id', 'name', 'widget_type', 'title', 'description',
            'config', 'position', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = Metric
        fields = [
            'id', 'name', 'code', 'description', 'value',
            'unit', 'recorded_at', 'category'
        ]
        read_only_fields = ['id', 'recorded_at']
