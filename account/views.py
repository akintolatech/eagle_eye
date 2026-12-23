from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from report.models import Ward
from django.db import transaction
from django.contrib import messages
from .models import Profile

from .forms import (
    UserRegistrationForm,
    UserEditForm,
    ProfileEditForm
)


class CustomLoginView(LoginView):
    template_name = 'registration/login.html'  # your custom login page

    def get_success_url(self):
        user = self.request.user

        # Staff users go to admin/administration page
        if user.is_superuser:
            return reverse_lazy('administrator:administrator_dashboard')
        else:
            # Normal users go to normal dashboard
            return reverse_lazy('report:report_dashboard')


def register(request):

    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)

        if user_form.is_valid():

            new_user = user_form.save(commit=False)

            new_user.set_password(
                user_form.cleaned_data['password']
            )

            new_user.save()

            Profile.objects.create(
                user=new_user,
                lga=user_form.cleaned_data['lga'],
                ward=user_form.cleaned_data['ward']
            )

            return render(
                request,
                'account/register_done.html',
                {'new_user': new_user}
            )

    else:
        user_form = UserRegistrationForm()

    return render(
        request,
        'account/register.html',
        {'user_form': user_form}
    )



@require_GET
def load_wards(request):

    lga_id = request.GET.get('lga_id')

    if not lga_id:
        return JsonResponse({'wards': []})

    wards = Ward.objects.filter(
        lga_id=lga_id,
        is_active=True
    ).order_by('name')

    return JsonResponse({
        'wards': [
            {
                'id': ward.id,
                'name': ward.name
            }
            for ward in wards
        ]
    })


@login_required
def edit(request):
    if request.method == 'POST':
        user_form = UserEditForm(
            instance=request.user,
            data=request.POST
        )
        profile_form = ProfileEditForm(
            instance=request.user.profile,
            data=request.POST,
            files=request.FILES,
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = ProfileEditForm(instance=request.user.profile)
    return render(
        request,
        'account/edit.html',
        {
            'user_form': user_form,
            'profile_form': profile_form
        },
    )


@login_required
def my_profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': Profile.Role.AGENT,
        }
    )

    if request.method == 'POST':

        user_form = UserEditForm(
            request.POST,
            instance=request.user
        )

        profile_form = ProfileEditForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            with transaction.atomic():

                user_form.save()
                profile_form.save()

            messages.success(
                request,
                'Your profile has been updated successfully.'
            )

            return redirect('my_profile')

        else:

            messages.error(
                request,
                'Please correct the errors in the form.'
            )

    else:

        user_form = UserEditForm(
            instance=request.user
        )

        profile_form = ProfileEditForm(
            instance=profile
        )

    context = {
        'active_menu': 'profile',
        'profile': profile,
        'user_form': user_form,
        'profile_form': profile_form,
    }

    return render(
        request,
        'account/profile.html',
        context
    )