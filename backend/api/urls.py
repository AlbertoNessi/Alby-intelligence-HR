from django.urls import path

from . import views

urlpatterns = [
    path('bootstrap/', views.bootstrap, name='api-bootstrap'),
    path('employees/', views.add_employee, name='api-add-employee'),
    path('leave-requests/', views.create_leave_request, name='api-create-leave-request'),
    path('leave-requests/<int:leave_id>/status/', views.update_leave_status, name='api-update-leave-status'),
    path('expense-claims/', views.add_expense_claim, name='api-add-expense-claim'),
    path('expense-claims/<int:claim_id>/status/', views.update_expense_status, name='api-update-expense-status'),
    path('payroll/finalize/', views.finalize_payroll, name='api-finalize-payroll'),
    path('payroll/share-f24/', views.share_f24, name='api-share-f24'),
    path('compliance-deadlines/', views.add_compliance_deadline, name='api-add-compliance-deadline'),
    path('compliance-deadlines/<int:deadline_id>/complete/', views.complete_compliance_deadline, name='api-complete-compliance-deadline'),
    path('safety-tasks/<int:task_id>/advance/', views.advance_safety_task, name='api-advance-safety-task'),
    path('candidates/<int:candidate_id>/advance/', views.advance_candidate, name='api-advance-candidate'),
    path('onboarding-tasks/<int:task_id>/toggle/', views.toggle_onboarding_task, name='api-toggle-onboarding-task'),
    path('integrations/<int:integration_id>/sync/', views.sync_integration, name='api-sync-integration'),
    path('security-controls/<int:control_id>/review/', views.review_security_control, name='api-review-security-control'),
    path('reports/export/', views.export_report, name='api-export-report'),
]
