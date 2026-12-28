from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import render

from account.models import Profile
from report.forms import IncidentReportResponseForm
from report.models import IncidentReport, LGA, Ward
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.urls import reverse



# Create your views here.
def administrator_dashboard(request):

    field_agents = Profile.objects.filter(
        role=Profile.Role.AGENT
    ).select_related("user")

    reports = IncidentReport.objects.all()

    context = {
        'field_agents': field_agents,
        'reports': reports,
        'active_menu': 'dashboard'
    }

    return render(request, 'administrator/dashboard/administrator_dashboard.html', context)


def field_agents_list(request):

    field_agents = Profile.objects.filter(
        role=Profile.Role.AGENT
    ).select_related("user")

    context = {
        'field_agents': field_agents,
        'active_menu': 'users'
    }

    return render(
        request,
        'administrator/users/field_agents_list.html',
        context
    )



@login_required
@user_passes_test(lambda user: user.is_staff or user.is_superuser)
@require_POST
def delete_field_agent(request, pk):

    field_agent = get_object_or_404(
        Profile,
        pk=pk,
        role=Profile.Role.AGENT
    )

    user = field_agent.user

    user.delete()

    messages.success(
        request,
        "Field agent deleted successfully."
    )

    return redirect("administrator:field_agents_list")



def report_admin(request):

    reports = IncidentReport.objects.all()

    context = {
        'reports': reports,
        'active_menu': 'reports'
    }

    return render(
        request,
        'administrator/reports/reports_admin.html',
        context
    )



@login_required
@user_passes_test(lambda user: user.is_staff or user.is_superuser)
def incident_report_detail(request, pk):

    report = get_object_or_404(
        IncidentReport.objects.select_related(
            "agent",
            "incident_type",
            "lga",
            "ward",
        ),
        pk=pk
    )

    if request.method == "POST":

        form = IncidentReportResponseForm(
            request.POST,
            instance=report
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Incident report response updated successfully."
            )

            return redirect(
                "administrator:report_admin",
            )

    else:

        form = IncidentReportResponseForm(instance=report)

    context = {
        "report": report,
        "form": form,
        'active_menu': 'reports'
    }

    return render(
        request,
        "administrator/reports/incident_report_detail.html",
        context
    )


@login_required
@user_passes_test(lambda user: user.is_staff or user.is_superuser)
@require_POST
def incident_report_delete(request, pk):

    report = get_object_or_404(
        IncidentReport,
        pk=pk
    )

    report.delete()

    messages.success(
        request,
        "Incident report deleted successfully."
    )

    return redirect("administrator:report_admin")







# ==========================================
# 1. LGA LIST
# ==========================================

@login_required
def lga_list(request):

    lgas = LGA.objects.filter(
        is_active=True
    ).annotate(
        wards_count=Count(
            'wards',
            filter=Q(wards__is_active=True),
            distinct=True
        ),
        reports_count=Count(
            'incident_reports',
            distinct=True
        )
    )

    total_wards = Ward.objects.filter(
        is_active=True,
        lga__is_active=True
    ).count()

    total_reports = IncidentReport.objects.count()

    return render(
        request,
        'administrator/lga/lga_list.html',
        {
            'lgas': lgas,
            'total_wards': total_wards,
            'total_reports': total_reports,
            'active_menu': "lga"
        }
    )


# ==========================================
# 2. WARDS IN AN LGA
# ==========================================

@login_required
def ward_list(request, lga_id):

    lga = get_object_or_404(
        LGA,
        id=lga_id,
        is_active=True
    )

    wards = Ward.objects.filter(
        lga=lga,
        is_active=True
    ).annotate(
        reports_count=Count(
            'incident_reports',
            distinct=True
        )
    ).order_by('name')

    return render(
        request,
        'administrator/lga/ward_list.html',
        {
            'lga': lga,
            'wards': wards,
            'active_menu': "lga"
        }
    )


# ==========================================
# 3. INCIDENT REPORTS IN A WARD
# ==========================================

@login_required
def ward_reports(request, ward_id):

    ward = get_object_or_404(
        Ward.objects.select_related('lga'),
        id=ward_id,
        is_active=True
    )

    reports = IncidentReport.objects.filter(
        ward=ward
    ).select_related(
        'agent',
        'incident_type',
        'lga',
        'ward'
    ).order_by('-submitted_at')

    # Optional status filter.
    selected_status = request.GET.get('status', '')

    valid_statuses = dict(
        IncidentReport.STATUS_CHOICES
    )

    if selected_status in valid_statuses:
        reports = reports.filter(
            status=selected_status
        )
    else:
        selected_status = ''

    return render(
        request,
        'administrator/lga/ward_reports.html',
        {
            'ward': ward,
            'lga': ward.lga,
            'reports': reports,
            'statuses': IncidentReport.STATUS_CHOICES,
            'selected_status': selected_status,
            'active_menu': "lga"
        }
    )


# ==========================================
# 4. INCIDENT REPORT DETAILS
# ==========================================

@login_required
def report_detail(request, report_id):

    report = get_object_or_404(
        IncidentReport.objects.select_related(
            'agent',
            'incident_type',
            'lga',
            'ward'
        ).prefetch_related('media'),
        id=report_id
    )

    return render(
        request,
        'administrator/lga/report_detail.html',
        {
            'report': report,
            'active_menu': "reports"
        }
    )


