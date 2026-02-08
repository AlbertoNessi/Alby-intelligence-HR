from datetime import date, datetime, timedelta
import json

from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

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


ITALIAN_MONTHS = [
    'gennaio',
    'febbraio',
    'marzo',
    'aprile',
    'maggio',
    'giugno',
    'luglio',
    'agosto',
    'settembre',
    'ottobre',
    'novembre',
    'dicembre',
]


def _iso(days=0):
    return (date.today() + timedelta(days=days)).isoformat()


def _month_label(current_date):
    return f"{ITALIAN_MONTHS[current_date.month - 1]} {current_date.year}"


def _parse_date(value, default=None):
    if default is None:
        default = date.today()

    if not value:
        return default

    try:
        return date.fromisoformat(str(value))
    except ValueError:
        return default


def _json_payload(request):
    if not request.body:
        return {}

    try:
        return json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return {}


def _required_text(payload, key):
    return str(payload.get(key, '')).strip()


def _safe_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _format_datetime(value):
    if value is None:
        return ''

    if timezone.is_naive(value):
        return value.strftime('%Y-%m-%d %H:%M')

    return timezone.localtime(value).strftime('%Y-%m-%d %H:%M')


def _add_timeline(text):
    TimelineEvent.objects.create(text=text)


@transaction.atomic
def _ensure_seed_data():
    if Employee.objects.exists():
        _payroll_state()
        return

    today = date.today()

    giulia = Employee.objects.create(
        name='Giulia Colombo',
        role='Office Manager',
        department='Operations',
        contract='Tempo indeterminato',
        start_date=_parse_date(_iso(-695)),
        monthly_net=1950,
        ral=35000,
        vacation_balance=11,
        status='Attivo',
    )
    marco = Employee.objects.create(
        name='Marco Bellini',
        role='Sales Lead',
        department='Commerciale',
        contract='Tempo indeterminato',
        start_date=_parse_date(_iso(-1218)),
        monthly_net=2400,
        ral=43000,
        vacation_balance=8,
        status='Attivo',
    )
    elisa = Employee.objects.create(
        name='Elisa Neri',
        role='Finance Specialist',
        department='Amministrazione',
        contract='Part-time',
        start_date=_parse_date(_iso(-1116)),
        monthly_net=1350,
        ral=24000,
        vacation_balance=9,
        status='Attivo',
    )
    antonio = Employee.objects.create(
        name='Antonio De Luca',
        role='Operatore logistica',
        department='Magazzino',
        contract='Intermittente',
        start_date=_parse_date(_iso(-220)),
        monthly_net=980,
        ral=17000,
        vacation_balance=4,
        status='Attivo',
    )

    Candidate.objects.bulk_create(
        [
            Candidate(
                name='Sara Vanni',
                role='HR Generalist',
                stage='Contratto inviato',
                start_date=_parse_date(_iso(21)),
                signed=False,
            ),
            Candidate(
                name='Luca Fabbri',
                role='Tecnico produzione',
                stage='Offerta inviata',
                start_date=_parse_date(_iso(16)),
                signed=False,
            ),
            Candidate(
                name='Chiara Longo',
                role='Customer care',
                stage='Onboarding',
                start_date=_parse_date(_iso(9)),
                signed=True,
            ),
        ]
    )

    OnboardingTask.objects.bulk_create(
        [
            OnboardingTask(
                title='Crea cartella personale e documenti',
                owner='HR team',
                due_date=_parse_date(_iso(3)),
                done=False,
            ),
            OnboardingTask(
                title='Configura regole presenze e turni',
                owner='Operations',
                due_date=_parse_date(_iso(4)),
                done=False,
            ),
            OnboardingTask(
                title='Invia policy privacy e sicurezza',
                owner='DPO interno',
                due_date=_parse_date(_iso(5)),
                done=True,
            ),
        ]
    )

    LeaveRequest.objects.bulk_create(
        [
            LeaveRequest(
                employee=marco,
                type='Ferie',
                start_on=_parse_date(_iso(9)),
                end_on=_parse_date(_iso(13)),
                days=5,
                status='In attesa',
            ),
            LeaveRequest(
                employee=giulia,
                type='Permesso',
                start_on=_parse_date(_iso(2)),
                end_on=_parse_date(_iso(2)),
                days=1,
                status='Approvata',
            ),
            LeaveRequest(
                employee=antonio,
                type='Malattia',
                start_on=_parse_date(_iso(-1)),
                end_on=_parse_date(_iso(0)),
                days=2,
                status='Registrata',
            ),
        ]
    )

    AttendanceEntry.objects.bulk_create(
        [
            AttendanceEntry(
                employee=giulia,
                date=today,
                check_in='08:59',
                check_out='17:58',
                method='QR',
                location='Milano HQ',
            ),
            AttendanceEntry(
                employee=marco,
                date=today,
                check_in='09:07',
                check_out='18:21',
                method='Geo',
                location='Cliente - Roma',
            ),
            AttendanceEntry(
                employee=antonio,
                date=today,
                check_in='06:00',
                check_out='12:00',
                method='App',
                location='Magazzino',
            ),
        ]
    )

    ShiftPlan.objects.bulk_create(
        [
            ShiftPlan(
                employee=antonio,
                day='Lunedi',
                start='06:00',
                end='12:00',
                overtime_hours=0,
                cost=78,
            ),
            ShiftPlan(
                employee=antonio,
                day='Martedi',
                start='06:00',
                end='13:00',
                overtime_hours=1,
                cost=94,
            ),
            ShiftPlan(
                employee=elisa,
                day='Mercoledi',
                start='09:00',
                end='14:00',
                overtime_hours=0,
                cost=68,
            ),
        ]
    )

    ExpenseClaim.objects.bulk_create(
        [
            ExpenseClaim(
                employee=marco,
                category='Trasferta',
                submitted_on=_parse_date(_iso(-1)),
                amount=182,
                status='In attesa',
            ),
            ExpenseClaim(
                employee=giulia,
                category='Cancelleria',
                submitted_on=_parse_date(_iso(-5)),
                amount=49,
                status='Approvata',
            ),
            ExpenseClaim(
                employee=antonio,
                category='Carburante',
                submitted_on=_parse_date(_iso(-6)),
                amount=96,
                status='In attesa',
            ),
        ]
    )

    PayrollRow.objects.bulk_create(
        [
            PayrollRow(employee=giulia, net=1950, reimbursements=49, bonus=0, sent=True),
            PayrollRow(employee=marco, net=2400, reimbursements=182, bonus=150, sent=False),
            PayrollRow(employee=elisa, net=1350, reimbursements=0, bonus=0, sent=True),
            PayrollRow(employee=antonio, net=980, reimbursements=96, bonus=45, sent=False),
        ]
    )

    PayrollState.objects.create(
        month=_month_label(today),
        status='Bozza',
        sepa_batch_sent=False,
        f24_generated=False,
        f24_shared_with_advisor=False,
    )

    ComplianceDeadline.objects.bulk_create(
        [
            ComplianceDeadline(
                title='Scadenza periodo prova - Sara Vanni',
                category='Contratti',
                due_date=_parse_date(_iso(8)),
                owner='HR',
                status='In corso',
            ),
            ComplianceDeadline(
                title='Rinnovo DVR aziendale',
                category='Sicurezza',
                due_date=_parse_date(_iso(5)),
                owner='RSPP',
                status='In corso',
            ),
            ComplianceDeadline(
                title='Invio flusso F24 al commercialista',
                category='Paghe',
                due_date=_parse_date(_iso(9)),
                owner='Finance',
                status='In corso',
            ),
            ComplianceDeadline(
                title='Conferma visita medica annuale',
                category='Medicina del lavoro',
                due_date=_parse_date(_iso(2)),
                owner='HR',
                status='Scaduta',
            ),
        ]
    )

    SafetyTask.objects.bulk_create(
        [
            SafetyTask(
                employee=antonio,
                type='Corso sicurezza carrelli elevatori',
                due_date=_parse_date(_iso(15)),
                status='Da pianificare',
            ),
            SafetyTask(
                employee=giulia,
                type='Visita medica periodica',
                due_date=_parse_date(_iso(2)),
                status='Da pianificare',
            ),
            SafetyTask(
                employee=elisa,
                type='Aggiornamento primo soccorso',
                due_date=_parse_date(_iso(26)),
                status='Pianificata',
            ),
        ]
    )

    Device.objects.bulk_create(
        [
            Device(
                asset_tag='ALBY-LAP-028',
                kind='Laptop',
                employee=giulia,
                status='Assegnato',
                lease_end=_parse_date(_iso(357)),
            ),
            Device(
                asset_tag='ALBY-PHN-011',
                kind='Smartphone',
                employee=marco,
                status='Assegnato',
                lease_end=_parse_date(_iso(295)),
            ),
            Device(
                asset_tag='ALBY-LAP-041',
                kind='Laptop',
                employee=None,
                status='Disponibile',
                lease_end=_parse_date(_iso(446)),
            ),
        ]
    )

    ExternalProfessional.objects.bulk_create(
        [
            ExternalProfessional(
                name='Studio Ferri',
                role='Commercialista',
                shared_flows=['F24', 'Cedolini'],
                status='Connesso',
            ),
            ExternalProfessional(
                name='Avv. Rinaldi',
                role='Consulente lavoro',
                shared_flows=['Contratti', 'Turni'],
                status='Connesso',
            ),
            ExternalProfessional(
                name='Talent Point',
                role='Agenzia recruiting',
                shared_flows=['ATS'],
                status='Invito inviato',
            ),
        ]
    )

    now = timezone.now()
    Integration.objects.bulk_create(
        [
            Integration(
                name='TeamSystem',
                category='HRIS',
                status='Attiva',
                last_sync=now.replace(hour=10, minute=35, second=0, microsecond=0),
            ),
            Integration(
                name='Greenhouse',
                category='ATS',
                status='Attiva',
                last_sync=now.replace(hour=9, minute=52, second=0, microsecond=0),
            ),
            Integration(
                name='API payroll custom',
                category='API',
                status='In test',
                last_sync=(now - timedelta(days=1)).replace(hour=18, minute=14, second=0, microsecond=0),
            ),
        ]
    )

    SecurityControl.objects.bulk_create(
        [
            SecurityControl(control='Registro trattamenti GDPR', status='Aggiornato', owner='DPO'),
            SecurityControl(control='MFA obbligatoria utenti admin', status='Attiva', owner='IT'),
            SecurityControl(control='Backups cifrati documenti HR', status='Attiva', owner='IT'),
            SecurityControl(control='Revisione ruoli e permessi', status='Da rivedere', owner='HR + IT'),
        ]
    )

    TimelineEvent.objects.bulk_create(
        [
            TimelineEvent(
                text=f'Generata bozza cedolini {_month_label(today)} per 4 dipendenti.',
                created_at=now - timedelta(hours=3),
            ),
            TimelineEvent(
                text='Nuova nota spese da approvare: Marco Bellini (182 EUR).',
                created_at=now - timedelta(hours=2),
            ),
            TimelineEvent(
                text='Scadenza visita medica in 1 giorno per Giulia Colombo.',
                created_at=now - timedelta(hours=1),
            ),
        ]
    )


def _payroll_state():
    payroll_state, _ = PayrollState.objects.get_or_create(
        pk=1,
        defaults={
            'month': _month_label(date.today()),
            'status': 'Bozza',
            'sepa_batch_sent': False,
            'f24_generated': False,
            'f24_shared_with_advisor': False,
        },
    )
    return payroll_state


def _serialize_employee(employee):
    return {
        'id': employee.id,
        'name': employee.name,
        'role': employee.role,
        'department': employee.department,
        'contract': employee.contract,
        'startDate': employee.start_date.isoformat(),
        'monthlyNet': employee.monthly_net,
        'ral': employee.ral,
        'vacationBalance': employee.vacation_balance,
        'status': employee.status,
    }


def _serialize_candidate(candidate):
    return {
        'id': candidate.id,
        'name': candidate.name,
        'role': candidate.role,
        'stage': candidate.stage,
        'startDate': candidate.start_date.isoformat(),
        'signed': candidate.signed,
    }


def _serialize_onboarding(task):
    return {
        'id': task.id,
        'title': task.title,
        'owner': task.owner,
        'dueDate': task.due_date.isoformat(),
        'done': task.done,
    }


def _serialize_leave_request(leave_request):
    return {
        'id': leave_request.id,
        'employeeId': leave_request.employee_id,
        'type': leave_request.type,
        'from': leave_request.start_on.isoformat(),
        'to': leave_request.end_on.isoformat(),
        'days': leave_request.days,
        'status': leave_request.status,
    }


def _serialize_attendance(entry):
    return {
        'id': entry.id,
        'employeeId': entry.employee_id,
        'date': entry.date.isoformat(),
        'checkIn': entry.check_in,
        'checkOut': entry.check_out,
        'method': entry.method,
        'location': entry.location,
    }


def _serialize_shift(shift):
    return {
        'id': shift.id,
        'employeeId': shift.employee_id,
        'day': shift.day,
        'start': shift.start,
        'end': shift.end,
        'overtimeHours': shift.overtime_hours,
        'cost': shift.cost,
    }


def _serialize_expense(claim):
    return {
        'id': claim.id,
        'employeeId': claim.employee_id,
        'category': claim.category,
        'submittedOn': claim.submitted_on.isoformat(),
        'amount': claim.amount,
        'status': claim.status,
    }


def _serialize_payroll_row(row):
    return {
        'id': row.id,
        'employeeId': row.employee_id,
        'net': row.net,
        'reimbursements': row.reimbursements,
        'bonus': row.bonus,
        'sent': row.sent,
    }


def _serialize_payroll_state(payroll_state):
    return {
        'month': payroll_state.month,
        'status': payroll_state.status,
        'sepaBatchSent': payroll_state.sepa_batch_sent,
        'f24Generated': payroll_state.f24_generated,
        'f24SharedWithAdvisor': payroll_state.f24_shared_with_advisor,
    }


def _serialize_deadline(deadline):
    return {
        'id': deadline.id,
        'title': deadline.title,
        'category': deadline.category,
        'dueDate': deadline.due_date.isoformat(),
        'owner': deadline.owner,
        'status': deadline.status,
    }


def _serialize_safety_task(task):
    return {
        'id': task.id,
        'employeeId': task.employee_id,
        'type': task.type,
        'dueDate': task.due_date.isoformat(),
        'status': task.status,
    }


def _serialize_device(device):
    return {
        'id': device.id,
        'assetTag': device.asset_tag,
        'kind': device.kind,
        'employeeId': device.employee_id,
        'status': device.status,
        'leaseEnd': device.lease_end.isoformat(),
    }


def _serialize_external_professional(professional):
    return {
        'id': professional.id,
        'name': professional.name,
        'role': professional.role,
        'sharedFlows': professional.shared_flows,
        'status': professional.status,
    }


def _serialize_integration(integration):
    return {
        'id': integration.id,
        'name': integration.name,
        'category': integration.category,
        'status': integration.status,
        'lastSync': _format_datetime(integration.last_sync),
    }


def _serialize_security_control(control):
    return {
        'id': control.id,
        'control': control.control,
        'status': control.status,
        'owner': control.owner,
    }


def _serialize_timeline_event(event):
    return {
        'id': event.id,
        'at': _format_datetime(event.created_at)[11:16],
        'text': event.text,
    }


def _employee_name(employee_id):
    return Employee.objects.filter(pk=employee_id).values_list('name', flat=True).first() or 'Non assegnato'


def _state_payload():
    _ensure_seed_data()

    payroll_state = _payroll_state()

    return {
        'employees': [_serialize_employee(item) for item in Employee.objects.order_by('-id')],
        'candidates': [_serialize_candidate(item) for item in Candidate.objects.order_by('-id')],
        'onboardingTasks': [_serialize_onboarding(item) for item in OnboardingTask.objects.order_by('-id')],
        'leaveRequests': [
            _serialize_leave_request(item)
            for item in LeaveRequest.objects.select_related('employee').order_by('-id')
        ],
        'attendanceEntries': [
            _serialize_attendance(item)
            for item in AttendanceEntry.objects.select_related('employee').order_by('-id')
        ],
        'shiftPlan': [_serialize_shift(item) for item in ShiftPlan.objects.select_related('employee').order_by('-id')],
        'expenseClaims': [
            _serialize_expense(item)
            for item in ExpenseClaim.objects.select_related('employee').order_by('-id')
        ],
        'payrollRows': [_serialize_payroll_row(item) for item in PayrollRow.objects.select_related('employee').order_by('-id')],
        'payrollState': _serialize_payroll_state(payroll_state),
        'complianceDeadlines': [_serialize_deadline(item) for item in ComplianceDeadline.objects.order_by('-id')],
        'safetyTasks': [_serialize_safety_task(item) for item in SafetyTask.objects.select_related('employee').order_by('-id')],
        'devices': [_serialize_device(item) for item in Device.objects.select_related('employee').order_by('-id')],
        'externalProfessionals': [
            _serialize_external_professional(item)
            for item in ExternalProfessional.objects.order_by('-id')
        ],
        'integrations': [_serialize_integration(item) for item in Integration.objects.order_by('-id')],
        'securityControls': [_serialize_security_control(item) for item in SecurityControl.objects.order_by('-id')],
        'timeline': [
            _serialize_timeline_event(item)
            for item in TimelineEvent.objects.order_by('-created_at', '-id')[:8]
        ],
    }


def _response(status_code=200):
    return JsonResponse(_state_payload(), status=status_code)


@require_GET
def bootstrap(request):
    return _response()


@csrf_exempt
@require_POST
def add_employee(request):
    payload = _json_payload(request)
    name = _required_text(payload, 'name')
    role = _required_text(payload, 'role')

    if not name or not role:
        return JsonResponse({'error': 'name and role are required'}, status=400)

    ral = max(10000, _safe_int(payload.get('ral'), 0))

    employee = Employee.objects.create(
        name=name,
        role=role,
        department=_required_text(payload, 'department') or 'Operations',
        contract=_required_text(payload, 'contract') or 'Tempo indeterminato',
        start_date=_parse_date(payload.get('startDate')),
        monthly_net=round((ral * 0.57) / 13),
        ral=ral,
        vacation_balance=0,
        status='Attivo',
    )

    _add_timeline(f'Nuovo dipendente inserito in directory: {employee.name}.')
    return _response(status_code=201)


@csrf_exempt
@require_POST
def create_leave_request(request):
    payload = _json_payload(request)

    employee_id = _safe_int(payload.get('employeeId'), 0)
    employee = Employee.objects.filter(pk=employee_id).first()
    if employee is None:
        return JsonResponse({'error': 'employeeId is required'}, status=400)

    request_type = _required_text(payload, 'type') or 'Ferie'
    days = max(1, _safe_int(payload.get('days'), 1))

    LeaveRequest.objects.create(
        employee=employee,
        type=request_type,
        start_on=_parse_date(payload.get('from')),
        end_on=_parse_date(payload.get('to')),
        days=days,
        status='In attesa',
    )

    _add_timeline(f'Nuova richiesta {request_type.lower()} inserita in approvazione.')
    return _response(status_code=201)


@csrf_exempt
@require_POST
def update_leave_status(request, leave_id):
    leave_request = LeaveRequest.objects.filter(pk=leave_id).first()
    if leave_request is None:
        return JsonResponse({'error': 'leave request not found'}, status=404)

    payload = _json_payload(request)
    status = _required_text(payload, 'status')
    allowed_statuses = {'In attesa', 'Approvata', 'Rifiutata', 'Registrata'}

    if status not in allowed_statuses:
        return JsonResponse({'error': 'invalid leave status'}, status=400)

    leave_request.status = status
    leave_request.save(update_fields=['status'])

    employee_name = _employee_name(leave_request.employee_id)
    request_type = leave_request.type.lower()
    _add_timeline(f'Richiesta {request_type} {status.lower()} per {employee_name}.')

    return _response()


@csrf_exempt
@require_POST
def add_expense_claim(request):
    payload = _json_payload(request)

    employee_id = _safe_int(payload.get('employeeId'), 0)
    employee = Employee.objects.filter(pk=employee_id).first()
    if employee is None:
        return JsonResponse({'error': 'employeeId is required'}, status=400)

    amount = max(1, _safe_int(payload.get('amount'), 0))
    if amount <= 0:
        return JsonResponse({'error': 'amount must be > 0'}, status=400)

    category = _required_text(payload, 'category') or 'Trasferta'

    ExpenseClaim.objects.create(
        employee=employee,
        category=category,
        submitted_on=date.today(),
        amount=amount,
        status='In attesa',
    )

    _add_timeline('Nuova nota spese caricata con foto giustificativo (simulata).')
    return _response(status_code=201)


@csrf_exempt
@require_POST
def update_expense_status(request, claim_id):
    claim = ExpenseClaim.objects.filter(pk=claim_id).first()
    if claim is None:
        return JsonResponse({'error': 'expense claim not found'}, status=404)

    payload = _json_payload(request)
    status = _required_text(payload, 'status')
    allowed_statuses = {'In attesa', 'Approvata', 'Rifiutata'}

    if status not in allowed_statuses:
        return JsonResponse({'error': 'invalid expense status'}, status=400)

    claim.status = status
    claim.save(update_fields=['status'])

    employee_name = _employee_name(claim.employee_id)
    _add_timeline(f'Nota spese {status.lower()} per {employee_name}.')

    return _response()


@csrf_exempt
@require_POST
def finalize_payroll(request):
    payroll_state = _payroll_state()
    payroll_state.status = 'Validato'
    payroll_state.sepa_batch_sent = True
    payroll_state.f24_generated = True
    payroll_state.save(update_fields=['status', 'sepa_batch_sent', 'f24_generated'])

    _add_timeline(f'Cedolini {payroll_state.month} validati e batch SEPA generato.')
    return _response()


@csrf_exempt
@require_POST
def share_f24(request):
    payroll_state = _payroll_state()
    payroll_state.f24_shared_with_advisor = True
    payroll_state.save(update_fields=['f24_shared_with_advisor'])

    target_name = (
        ExternalProfessional.objects.filter(role='Commercialista').values_list('name', flat=True).first()
        or 'commercialista esterno'
    )

    _add_timeline(f'Modello F24 inviato automaticamente a {target_name}.')
    return _response()


@csrf_exempt
@require_POST
def add_compliance_deadline(request):
    payload = _json_payload(request)
    title = _required_text(payload, 'title')

    if not title:
        return JsonResponse({'error': 'title is required'}, status=400)

    ComplianceDeadline.objects.create(
        title=title,
        category=_required_text(payload, 'category') or 'Contratti',
        due_date=_parse_date(payload.get('dueDate')),
        owner=_required_text(payload, 'owner') or 'HR',
        status='In corso',
    )

    _add_timeline(f'Nuova scadenza compliance creata: {title}.')
    return _response(status_code=201)


@csrf_exempt
@require_POST
def complete_compliance_deadline(request, deadline_id):
    deadline = ComplianceDeadline.objects.filter(pk=deadline_id).first()
    if deadline is None:
        return JsonResponse({'error': 'deadline not found'}, status=404)

    deadline.status = 'Completata'
    deadline.save(update_fields=['status'])
    _add_timeline(f'Scadenza completata: {deadline.title}.')

    return _response()


@csrf_exempt
@require_POST
def advance_safety_task(request, task_id):
    task = SafetyTask.objects.filter(pk=task_id).first()
    if task is None:
        return JsonResponse({'error': 'safety task not found'}, status=404)

    if task.status == 'Da pianificare':
        task.status = 'Pianificata'
        task.save(update_fields=['status'])
    elif task.status == 'Pianificata':
        task.status = 'Completata'
        task.save(update_fields=['status'])

    _add_timeline(f'Aggiornato adempimento sicurezza: {task.type}.')
    return _response()


@csrf_exempt
@require_POST
def advance_candidate(request, candidate_id):
    candidate = Candidate.objects.filter(pk=candidate_id).first()
    if candidate is None:
        return JsonResponse({'error': 'candidate not found'}, status=404)

    if candidate.stage == 'Offerta inviata':
        candidate.stage = 'Contratto inviato'
        candidate.save(update_fields=['stage'])
        _add_timeline(f'Contratto inviato in firma elettronica a {candidate.name}.')
    elif candidate.stage == 'Contratto inviato':
        candidate.stage = 'Contratto firmato'
        candidate.signed = True
        candidate.save(update_fields=['stage', 'signed'])
        _add_timeline(f'Contratto firmato digitalmente da {candidate.name}.')
    elif candidate.stage == 'Contratto firmato':
        candidate.stage = 'Onboarding'
        candidate.save(update_fields=['stage'])
        _add_timeline(f'Onboarding attivato per {candidate.name}.')

    return _response()


@csrf_exempt
@require_POST
def toggle_onboarding_task(request, task_id):
    task = OnboardingTask.objects.filter(pk=task_id).first()
    if task is None:
        return JsonResponse({'error': 'onboarding task not found'}, status=404)

    task.done = not task.done
    task.save(update_fields=['done'])
    _add_timeline(f'Checklist onboarding aggiornata: {task.title}.')

    return _response()


@csrf_exempt
@require_POST
def sync_integration(request, integration_id):
    integration = Integration.objects.filter(pk=integration_id).first()
    if integration is None:
        return JsonResponse({'error': 'integration not found'}, status=404)

    integration.status = 'Attiva'
    integration.last_sync = timezone.now()
    integration.save(update_fields=['status', 'last_sync'])

    _add_timeline(f'Sincronizzazione forzata completata: {integration.name}.')
    return _response()


@csrf_exempt
@require_POST
def review_security_control(request, control_id):
    control = SecurityControl.objects.filter(pk=control_id).first()
    if control is None:
        return JsonResponse({'error': 'security control not found'}, status=404)

    control.status = 'Aggiornato'
    control.save(update_fields=['status'])
    _add_timeline(f'Controllo privacy aggiornato: {control.control}.')

    return _response()


@csrf_exempt
@require_POST
def export_report(request):
    _add_timeline('Export report personale in formato Excel completato (simulato).')
    return _response()
