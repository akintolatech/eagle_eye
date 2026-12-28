from django.urls import path

from . import views

app_name = 'administrator'

urlpatterns = [
    path('administrator_dashboard/', views.administrator_dashboard, name='administrator_dashboard'),
    path('field_agents_list', views.field_agents_list, name='field_agents_list'),
    path(
        "field_agent/<int:pk>/delete/",
        views.delete_field_agent,
        name="delete_field_agent"
    ),
    path('report_admin/', views.report_admin, name='report_admin'),

    path(
        "reports/<int:pk>/",
        views.incident_report_detail,
        name="incident_report_detail"
    ),

    path(
        "reports/<int:pk>/delete/",
        views.incident_report_delete,
        name="incident_report_delete"
    ),

    # LGA LIST
    path(
        'lgas/',
        views.lga_list,
        name='lga-list'
    ),

    # WARDS IN AN LGA
    path(
        'lgas/<int:lga_id>/wards/',
        views.ward_list,
        name='ward-list'
    ),

    # INCIDENT REPORTS IN A WARD
    path(
        'wards/<int:ward_id>/reports/',
        views.ward_reports,
        name='ward-reports'
    ),

    # INCIDENT REPORT DETAILS
    path(
        'reports/<int:report_id>/',
        views.report_detail,
        name='report-detail'
    ),


]
