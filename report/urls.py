from django.urls import path

from . import views
from .views import IncidentTypeListView, IncidentTypeDetailView, IncidentReportCreateView

app_name = 'report'

urlpatterns = [
    path('report_dashboard/', views.report_dashboard, name='report_dashboard'),
    path("incidents/<int:incident_type_id>/report/", views.incident_report_create, name="incident_report_create"),
    # path("reports/<str:reference>/", views.incident_report_detail, name="incident_report_detail"),
    path(
        'my-reports/',
        views.my_incident_reports,
        name='my_incident_reports'
    ),

    path(
        'incident-types/',
        IncidentTypeListView.as_view(),
        name='incident-type-list'
    ),

    path(
        'incident-types/<int:pk>/',
        IncidentTypeDetailView.as_view(),
        name='incident-type-detail'
    ),

    path(
        'reports/create/',
        IncidentReportCreateView.as_view(),
        name='incident-report-create'
    ),



]
