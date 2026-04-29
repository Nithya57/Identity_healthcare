from django.urls import path
from . import views

urlpatterns = [
    # Public pages
    path('',                  views.home_view,    name='home'),
    path('about/',            views.about_view,   name='about'),
    path('contact/',          views.contact_view, name='contact'),

    # Auth
    path('signup/',           views.signup_view,  name='signup'),
    path('login/',            views.login_view,   name='login'),
    path('logout/',           views.logout_view,  name='logout'),

    # Portals
    path('dashboard/',        views.dashboard_view,      name='dashboard'),
    path('profile/',          views.profile_edit_view,   name='profile_edit'),
    path('patient-portal/',   views.patient_portal_view, name='patient_portal'),
    path('doctor-portal/',    views.doctor_portal_view,  name='doctor_portal'),

    # Admin — Doctor approval
    path('admin-panel/',                        views.admin_approval_view,  name='admin_approval'),
    path('approve-doctor/<int:doctor_id>/',     views.approve_doctor_view,  name='approve_doctor'),
    path('reject-doctor/<int:doctor_id>/',      views.reject_doctor_view,   name='reject_doctor'),

    # Admin — Patient management
    path('admin/patient/<int:pk>/',             views.admin_patient_detail, name='admin_patient_detail'),
    path('admin/patient/<int:pk>/delete/',      views.admin_delete_patient, name='admin_delete_patient'),

    # Password reset
    path('forgot-password/',                            views.password_reset_request_view,  name='forgot_password'),
    path('reset-password/<uidb64>/<token>/',            views.password_reset_confirm_view,  name='reset_password'),
]