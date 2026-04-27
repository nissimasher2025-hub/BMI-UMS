from rest_framework import serializers
from .models import DashboardWidget, AnalyticsReport


class DashboardWidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardWidget
        fields = '__all__'


class AnalyticsReportSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(
        source='created_by.get_full_name', read_only=True
    )
    
    class Meta:
        model = AnalyticsReport
        fields = [
            'id', 'name', 'report_type', 'date_from', 'date_to',
            'program', 'department', 'report_data', 'chart_data',
            'pdf_file', 'excel_file', 'created_by', 'created_by_name',
            'created_at'
        ]
