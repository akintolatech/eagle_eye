
import secrets
from django.core.mail import EmailMultiAlternatives
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password, check_password
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from eagle_eye import settings
from report.models import Ward
from django.db import transaction
from django.contrib import messages
from .models import Profile, PendingRegistration
from datetime import date, datetime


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

            # Get the email address
            email = user_form.cleaned_data['email']

            # Generate a 6-digit OTP
            otp = str(secrets.randbelow(900000) + 100000)

            # Get the unsaved user instance
            new_user = user_form.save(commit=False)

            registration_data = {}

            for field in new_user._meta.concrete_fields:

                if field.name in ['id', 'password']:
                    continue

                value = getattr(new_user, field.attname)

                # Convert datetime and date objects to JSON-compatible strings
                if isinstance(value, (datetime, date)):
                    value = value.isoformat()

                registration_data[field.name] = value


            # Store LGA and Ward separately
            lga = user_form.cleaned_data.get('lga')
            ward = user_form.cleaned_data.get('ward')

            registration_data['lga_id'] = lga.pk if lga else None
            registration_data['ward_id'] = ward.pk if ward else None

            # Hash the password
            password_hash = make_password(
                user_form.cleaned_data['password']
            )

            # Store the hashed OTP
            otp_hash = make_password(otp)

            # Create or update pending registration
            PendingRegistration.objects.update_or_create(
                email=email,
                defaults={
                    'registration_data': registration_data,
                    'password_hash': password_hash,
                    'otp_hash': otp_hash,
                    'expires_at': timezone.now() + timedelta(minutes=10),
                }
            )

            # Send OTP to email
            subject = 'EAGLE EYE - Email Verification'

            html_message = f"""
            <html>
            <body style="font-family: Arial, sans-serif; color: #333;">
                <h2>EAGLE EYE</h2>
                <p>Hello,</p>
                <p>Your account verification code is:</p>
                <h1 style="letter-spacing: 5px;">{otp}</h1>
                <p>This code expires in 10 minutes.</p>
                <p>If you did not initiate this registration, please ignore this email.</p>
                <p>Thank you,<br>EAGLE EYE Team</p>
            </body>
            </html>
            """

            email = EmailMultiAlternatives(
                subject=subject,
                body=f"Your EAGLE EYE verification code is {otp}. It expires in 10 minutes.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[email],
            )

            email.attach_alternative(html_message, "text/html")
            email.send()

            # Store email in session
            request.session['pending_registration_email'] = email

            messages.success(
                request,
                'A verification code has been sent to your email.'
            )

            return redirect('verify_otp')

    else:

        user_form = UserRegistrationForm()

    return render(
        request,
        'account/register.html',
        {'user_form': user_form}
    )



def verify_otp(request):

    email = request.session.get('pending_registration_email')

    if not email:
        messages.error(
            request,
            'Please register before verifying your account.'
        )
        return redirect('register')

    try:
        pending = PendingRegistration.objects.get(email=email)

    except PendingRegistration.DoesNotExist:
        messages.error(
            request,
            'Registration session not found. Please register again.'
        )
        return redirect('register')

    if request.method == 'POST':

        otp = request.POST.get('otp', '').strip()

        if pending.is_expired():

            pending.delete()

            request.session.pop(
                'pending_registration_email',
                None
            )

            messages.error(
                request,
                'Your OTP has expired. Please register again.'
            )

            return redirect('register')

        if not check_password(otp, pending.otp_hash):

            messages.error(
                request,
                'Invalid OTP. Please try again.'
            )

            return render(
                request,
                'account/verify_otp.html',
                {'email': email}
            )

        User = get_user_model()

        try:

            with transaction.atomic():

                # Create the actual user
                user = User()

                for field in user._meta.concrete_fields:

                    if field.name in [
                        'id',
                        'password',
                    ]:
                        continue

                    value = pending.registration_data.get(
                        field.name
                    )

                    if value is not None:
                        setattr(user, field.attname, value)

                # Restore the securely hashed password
                user.password = pending.password_hash

                user.save()

                # Create associated profile
                Profile.objects.create(
                    user=user,
                    lga_id=pending.registration_data.get('lga_id'),
                    ward_id=pending.registration_data.get('ward_id'),
                )

                # Delete pending registration
                pending.delete()

            request.session.pop(
                'pending_registration_email',
                None
            )

            messages.success(
                request,
                'Your account has been successfully verified. '
                'You can now log in.'
            )

            return redirect('login')

        except Exception:
            messages.error(
                request,
                'We could not complete your registration. '
                'Please contact the administrator.'
            )

    return render(
        request,
        'account/verify_otp.html',
        {'email': email}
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