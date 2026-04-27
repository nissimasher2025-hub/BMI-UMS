from django.contrib import admin
from .models import DashboardWidget, AnalyticsReport


@admin.register(DashboardWidget)
class DashboardWidgetAdmin(admin.ModelAdmin):
    list_display = ['name', 'widget_type', 'data_source', 'row', 'column', 'is_active']
    list_filter = ['widget_type', 'data_source', 'is_active']


@admin.register(AnalyticsReport)
class AnalyticsReportAdmin(admin.ModelAdmin):
    list_display = ['name', 'report_type', 'created_by', 'created_at']
    list_filter = ['report_type', 'created_at']
    date_hierarchy = 'created_at'
