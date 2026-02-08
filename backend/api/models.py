from django.db import models
from django.utils import timezone


class Employee(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    department = models.CharField(max_length=80)
    contract = models.CharField(max_length=80)
    start_date = models.DateField()
    monthly_net = models.PositiveIntegerField(default=0)
    ral = models.PositiveIntegerField(default=0)
    vacation_balance = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=40, default='Attivo')


class Candidate(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    stage = models.CharField(max_length=80)
    start_date = models.DateField()
    signed = models.BooleanField(default=False)


class OnboardingTask(models.Model):
    title = models.CharField(max_length=160)
    owner = models.CharField(max_length=80)
    due_date = models.DateField()
    done = models.BooleanField(default=False)


class LeaveRequest(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leave_requests')
    type = models.CharField(max_length=50)
    start_on = models.DateField()
    end_on = models.DateField()
    days = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=40, default='In attesa')


class AttendanceEntry(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendance_entries')
    date = models.DateField()
    check_in = models.CharField(max_length=5)
    check_out = models.CharField(max_length=5)
    method = models.CharField(max_length=40)
    location = models.CharField(max_length=120)


class ShiftPlan(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='shift_plan_entries')
    day = models.CharField(max_length=30)
    start = models.CharField(max_length=5)
    end = models.CharField(max_length=5)
    overtime_hours = models.PositiveIntegerField(default=0)
    cost = models.PositiveIntegerField(default=0)


class ExpenseClaim(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='expense_claims')
    category = models.CharField(max_length=80)
    submitted_on = models.DateField()
    amount = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=40, default='In attesa')


class PayrollState(models.Model):
    month = models.CharField(max_length=40)
    status = models.CharField(max_length=40, default='Bozza')
    sepa_batch_sent = models.BooleanField(default=False)
    f24_generated = models.BooleanField(default=False)
    f24_shared_with_advisor = models.BooleanField(default=False)


class PayrollRow(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='payroll_rows')
    net = models.PositiveIntegerField(default=0)
    reimbursements = models.PositiveIntegerField(default=0)
    bonus = models.PositiveIntegerField(default=0)
    sent = models.BooleanField(default=False)


class ComplianceDeadline(models.Model):
    title = models.CharField(max_length=180)
    category = models.CharField(max_length=80)
    due_date = models.DateField()
    owner = models.CharField(max_length=80)
    status = models.CharField(max_length=40, default='In corso')


class SafetyTask(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='safety_tasks')
    type = models.CharField(max_length=180)
    due_date = models.DateField()
    status = models.CharField(max_length=40, default='Da pianificare')


class Device(models.Model):
    asset_tag = models.CharField(max_length=80, unique=True)
    kind = models.CharField(max_length=40)
    employee = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='devices',
    )
    status = models.CharField(max_length=40)
    lease_end = models.DateField()


class ExternalProfessional(models.Model):
    name = models.CharField(max_length=140)
    role = models.CharField(max_length=120)
    shared_flows = models.JSONField(default=list)
    status = models.CharField(max_length=40)


class Integration(models.Model):
    name = models.CharField(max_length=140)
    category = models.CharField(max_length=60)
    status = models.CharField(max_length=40)
    last_sync = models.DateTimeField(default=timezone.now)


class SecurityControl(models.Model):
    control = models.CharField(max_length=180)
    status = models.CharField(max_length=40)
    owner = models.CharField(max_length=80)


class TimelineEvent(models.Model):
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
