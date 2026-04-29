# accounts/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display  = ['username', 'email', 'first_name', 'last_name', 'role', 'is_approved', 'is_active', 'date_joined']
    list_filter   = ['role', 'is_approved', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering      = ['-date_joined']

    # Quick approve action from admin list view
    actions = ['approve_doctors', 'revoke_approval']

    def approve_doctors(self, request, queryset):
        updated = queryset.filter(role='doctor').update(is_approved=True)
        self.message_user(request, f'{updated} doctor(s) approved successfully.')
    approve_doctors.short_description = '✅ Approve selected doctors'

    def revoke_approval(self, request, queryset):
        updated = queryset.filter(role='doctor').update(is_approved=False)
        self.message_user(request, f'{updated} doctor(s) approval revoked.')
    revoke_approval.short_description = '❌ Revoke approval for selected doctors'

    fieldsets = UserAdmin.fieldsets + (
        ('Healthcare Info', {
            'fields': ('role', 'is_approved', 'phone', 'date_of_birth', 'specialization', 'license_number', 'experience_years')
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Healthcare Info', {
            'fields': ('role', 'is_approved', 'phone', 'date_of_birth', 'specialization', 'license_number', 'experience_years')
        }),
    )