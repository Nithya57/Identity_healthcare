from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import *
from .models import CustomUser, Appointment
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.forms import SetPasswordForm
from django.core.mail import send_mail
from django.urls import reverse
from .models import CustomUser, Appointment
from .models import CustomUser



def home_view(request):
    return render(request, 'accounts/home.html')

def about_view(request):
    return render(request, 'accounts/about.html')

def contact_view(request):
    sent = False
    if request.method == 'POST':
        sent = True
        messages.success(request, 'Your message has been sent!')
    return render(request, 'accounts/contact.html', {'sent': sent})




def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == 'doctor':
                messages.warning(
                    request,
                    f'Dr. {user.first_name}, your registration is submitted! '
                    f'Please wait for Admin approval before logging in.'
                )
                return redirect('login')
            else:
                login(request, user)
                messages.success(request, f'Welcome to MediCare, {user.first_name}!')
                return redirect('login')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = SignUpForm()

    return render(request, 'accounts/signup.html', {'form': form})



def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)

            if user is not None:

                # Block unapproved doctor (but not superuser)
                if user.role == 'doctor' and not user.is_approved and not user.is_superuser:
                    messages.error(request, '⏳ Waiting for admin approval.')
                    return redirect('login')

                login(request, user)
                messages.success(request, f'Welcome, {user.first_name or user.username}!')

                # ✅ Superuser → Admin Dashboard
                if user.is_superuser:
                    return redirect('dashboard')

                # ✅ Role based redirect
                elif user.role == 'doctor':
                    return redirect('doctor_portal')

                elif user.role == 'patient':
                    return redirect('patient_portal')

                else:
                    return redirect('home')

            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})



@login_required
def dashboard_view(request):

    # Only superuser or admin role can access
    if not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Access Denied.')
        return redirect('home')

    patients = CustomUser.objects.filter(role='patient')

    try:
        total_appointments = Appointment.objects.count()
    except Exception:
        total_appointments = 0

    context = {
        'total_users':        CustomUser.objects.count(),
        'total_doctors':      CustomUser.objects.filter(role='doctor').count(),
        'total_patients':     patients.count(),
        'total_appointments': total_appointments,
        'patients':           patients,
    }
    return render(request, 'accounts/admin_dashboard.html', context)



def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out safely.')
    return redirect('home')



@login_required
def dashboard_view(request):
    if not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Access Denied.')
        return redirect('home')

    patients = CustomUser.objects.filter(role='patient')

    try:
        total_appointments = Appointment.objects.count()
    except Exception:
        total_appointments = 0

    context = {
        'total_users':        CustomUser.objects.count(),
        'total_doctors':      CustomUser.objects.filter(role='doctor').count(),
        'total_patients':     patients.count(),
        'total_appointments': total_appointments,
        'patients':           patients,
    }
    return render(request, 'accounts/admin_dashboard.html', context)



@login_required
def profile_edit_view(request):
    user = request.user
    if request.method == 'POST':
        user.first_name    = request.POST.get('first_name', user.first_name)
        user.last_name     = request.POST.get('last_name', user.last_name)
        user.email         = request.POST.get('email', user.email)
        user.phone         = request.POST.get('phone', user.phone)
        dob = request.POST.get('date_of_birth', '')
        if dob:
            user.date_of_birth = dob
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile_edit')
    return render(request, 'accounts/profile_edit.html')



@login_required
def patient_portal_view(request):
    return render(request, 'accounts/patient_portal.html')



@login_required
def doctor_portal_view(request):
    context = {
        'total_patients': CustomUser.objects.filter(role='patient').count(),
    }
    return render(request, 'accounts/doctor_portal.html', context)



@login_required
def admin_approval_view(request):
    if not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Access Denied. Admin only page.')
        return redirect('dashboard')

    pending_doctors  = CustomUser.objects.filter(role='doctor', is_approved=False)
    approved_doctors = CustomUser.objects.filter(role='doctor', is_approved=True)

    context = {
        'pending_doctors':  pending_doctors,
        'approved_doctors': approved_doctors,
        'pending_count':    pending_doctors.count(),
        'approved_count':   approved_doctors.count(),
    }
    return render(request, 'accounts/admin_aproval.html', context)


@login_required
def approve_doctor_view(request, doctor_id):
    if not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Access Denied.')
        return redirect('dashboard')

    doctor = get_object_or_404(CustomUser, id=doctor_id, role='doctor')
    doctor.is_approved = True
    doctor.save()
    messages.success(request, f'Dr. {doctor.get_full_name()} has been approved!')
    return redirect('admin_approval')


@login_required
def reject_doctor_view(request, doctor_id):
    if not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Access Denied.')
        return redirect('dashboard')

    doctor = get_object_or_404(CustomUser, id=doctor_id, role='doctor')
    name = doctor.get_full_name()
    doctor.delete()
    messages.warning(request, f'Dr. {name} has been rejected and removed.')
    return redirect('admin_approval')



@login_required
def admin_patient_detail(request, pk):
    if not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Access Denied.')
        return redirect('home')

    patient = get_object_or_404(CustomUser, pk=pk, role='patient')
    return render(request, 'accounts/admin_patient_detail.html', {'patient': patient})


@login_required
def admin_delete_patient(request, pk):
    if not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Access Denied.')
        return redirect('home')

    patient = get_object_or_404(CustomUser, pk=pk, role='patient')
    patient.delete()
    messages.success(request, 'Patient deleted successfully.')
    return redirect('dashboard')



def password_reset_request_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        user  = CustomUser.objects.filter(email=email).first()

        if not user:
            messages.error(request, 'No account found with this email.')
            return redirect('forgot_password')

        uid   = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_link = f"http://127.0.0.1:8000{reverse('reset_password', kwargs={'uidb64': uid, 'token': token})}"

        send_mail(
            'Reset Your Password',
            f'Click the link below to reset your password:\n\n{reset_link}',
            'your_email@gmail.com',
            [email],
            fail_silently=False,
        )

        messages.success(request, 'Reset link sent to your email!')
        return redirect('login')

    return render(request, 'accounts/reset.html')


def password_reset_confirm_view(request, uidb64, token):
    try:
        uid  = force_str(urlsafe_base64_decode(uidb64))
        user = CustomUser.objects.get(pk=uid)
    except Exception:
        user = None

    if user and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Password reset successful!')
                return redirect('login')
        else:
            form = SetPasswordForm(user)
        return render(request, 'accounts/reset_confirm.html', {'form': form})
    else:
        messages.error(request, 'Invalid or expired link.')
        return redirect('login')



def custom_404_view(request, exception=None):
    return render(request, 'accounts/404.html', status=404)