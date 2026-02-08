from django.contrib import admin

from .models import (
    AttendanceEntry,
    Candidate,
    ComplianceDeadline,
    Device,
    Employee,
    ExpenseClaim,
    ExternalProfessional,
    Integration,
    LeaveRequest,
    OnboardingTask,
    PayrollRow,
    PayrollState,
    SafetyTask,
    SecurityControl,
    ShiftPlan,
    TimelineEvent,
)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'department', 'contract', 'status', 'ral')
    search_fields = ('name', 'role', 'department')
    list_filter = ('department', 'contract', 'status')


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'stage', 'signed', 'start_date')
    search_fields = ('name', 'role', 'stage')
    list_filter = ('stage', 'signed')


@admin.register(OnboardingTask)
class OnboardingTaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'due_date', 'done')
    search_fields = ('title', 'owner')
    list_filter = ('done',)


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'type', 'start_on', 'end_on', 'days', 'status')
    search_fields = ('employee__name', 'type', 'status')
    list_filter = ('type', 'status')


@admin.register(AttendanceEntry)
class AttendanceEntryAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'check_in', 'check_out', 'method', 'location')
    search_fields = ('employee__name', 'method', 'location')
    list_filter = ('method', 'date')


@admin.register(ShiftPlan)
class ShiftPlanAdmin(admin.ModelAdmin):
    list_display = ('employee', 'day', 'start', 'end', 'overtime_hours', 'cost')
    search_fields = ('employee__name', 'day')


@admin.register(ExpenseClaim)
class ExpenseClaimAdmin(admin.ModelAdmin):
    list_display = ('employee', 'category', 'submitted_on', 'amount', 'status')
    search_fields = ('employee__name', 'category', 'status')
    list_filter = ('category', 'status')


@admin.register(PayrollState)
class PayrollStateAdmin(admin.ModelAdmin):
    list_display = ('month', 'status', 'sepa_batch_sent', 'f24_generated', 'f24_shared_with_advisor')


@admin.register(PayrollRow)
class PayrollRowAdmin(admin.ModelAdmin):
    list_display = ('employee', 'net', 'reimbursements', 'bonus', 'sent')
    search_fields = ('employee__name',)
    list_filter = ('sent',)


@admin.register(ComplianceDeadline)
class ComplianceDeadlineAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'due_date', 'owner', 'status')
    search_fields = ('title', 'category', 'owner', 'status')
    list_filter = ('category', 'status', 'owner')


@admin.register(SafetyTask)
class SafetyTaskAdmin(admin.ModelAdmin):
    list_display = ('employee', 'type', 'due_date', 'status')
    search_fields = ('employee__name', 'type', 'status')
    list_filter = ('status',)


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('asset_tag', 'kind', 'employee', 'status', 'lease_end')
    search_fields = ('asset_tag', 'kind', 'employee__name', 'status')
    list_filter = ('kind', 'status')


@admin.register(ExternalProfessional)
class ExternalProfessionalAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'status')
    search_fields = ('name', 'role', 'status')
    list_filter = ('status',)


@admin.register(Integration)
class IntegrationAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'status', 'last_sync')
    search_fields = ('name', 'category', 'status')
    list_filter = ('category', 'status')


@admin.register(SecurityControl)
class SecurityControlAdmin(admin.ModelAdmin):
    list_display = ('control', 'status', 'owner')
    search_fields = ('control', 'status', 'owner')
    list_filter = ('status',)


@admin.register(TimelineEvent)
class TimelineEventAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'text')
    search_fields = ('text',)
    ordering = ('-created_at', '-id')
