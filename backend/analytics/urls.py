from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'widgets', views.DashboardWidgetViewSet, basename='widgets')
router.register(r'reports', views.AnalyticsReportViewSet, basename='reports')

urlpatterns = [
    path('', include(router.urls)),
    path('overview/', views.dashboard_overview, name='dashboard-overview'),
    path('enrollment-trends/', views.enrollment_trends, name='enrollment-trends'),
    path('revenue/', views.revenue_analytics, name='revenue-analytics'),
    path('program-distribution/', views.program_distribution, name='program-distribution'),
    path('attendance-heatmap/', views.attendance_heatmap, name='attendance-heatmap'),
    path('academic-performance/', views.academic_performance, name='academic-performance'),
]
