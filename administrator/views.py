from django.contrib import messages
from django.shortcuts import render

from account.models import Profile
from report.forms import IncidentReportResponseForm
from report.models import IncidentReport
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
