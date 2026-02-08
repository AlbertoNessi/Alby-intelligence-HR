<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'

const API_BASE = '/api'

const currencyFormatter = new Intl.NumberFormat('it-IT', {
  style: 'currency',
  currency: 'EUR',
  maximumFractionDigits: 0,
})

const dateFormatter = new Intl.DateTimeFormat('it-IT', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
})

const monthFormatter = new Intl.DateTimeFormat('it-IT', {
  month: 'long',
  year: 'numeric',
})

const todayIso = new Date().toISOString().slice(0, 10)
const nowLabel = monthFormatter.format(new Date())

const formatCurrency = (value) => currencyFormatter.format(value || 0)
const formatDate = (value) => {
  if (!value) {
    return '-'
  }

  return dateFormatter.format(new Date(value))
}

const modules = [
  {
    id: 'dashboard',
    label: 'Panoramica',
    title: 'Controllo operativo azienda',
    description:
      'Vista unica per attivita HR, paghe, scadenze compliance e adempimenti di sicurezza.',
  },
  {
    id: 'hiring',
    label: 'Assunzioni',
    title: 'Assunzioni digitali e onboarding',
    description: 'Flusso completo da offerta a firma del contratto e attivazione onboarding.',
  },
  {
    id: 'people',
    label: 'Persone',
    title: 'Directory dipendenti',
    description: 'Anagrafica centralizzata con stato contrattuale, reparto e costi.',
  },
  {
    id: 'time',
    label: 'Tempo',
    title: 'Presenze, ferie e turni',
    description: 'Timbrature, richieste ferie e pianificazione turni in un unico modulo.',
  },
  {
    id: 'payroll',
    label: 'Paghe',
    title: 'Cedolini, rimborsi e F24',
    description: 'Preparazione cedolini, pagamento stipendi SEPA e gestione nota spese.',
  },
  {
    id: 'compliance',
    label: 'Scadenze',
    title: 'Scadenzario e compliance',
    description: 'Calendario adempimenti HR con alert, stato e proprietario delle attivita.',
  },
  {
    id: 'safety',
    label: 'Sicurezza',
    title: 'Sicurezza lavoro',
    description: 'Monitoraggio corsi, visite mediche e giustificativi legati alla normativa.',
  },
  {
    id: 'reports',
    label: 'Report',
    title: 'Analytics e budget personale',
    description: 'KPI HR, trend e simulazioni costo azienda e netto dipendente.',
  },
  {
    id: 'assets',
    label: 'Device',
    title: 'Device aziendali',
    description: 'Censimento dispositivi, noleggi, assegnazioni e policy di restituzione.',
  },
  {
    id: 'ecosystem',
    label: 'Ecosistema',
    title: 'Professionisti e integrazioni',
    description: 'Collaborazione con consulenti esterni e stato delle integrazioni API/HRIS.',
  },
  {
    id: 'security',
    label: 'Privacy',
    title: 'Privacy e sicurezza dati',
    description: 'Controlli GDPR, standard ISO e monitoraggio policy dati personali.',
  },
]

const activeModule = ref('dashboard')
const isLoading = ref(true)
const isSubmitting = ref(false)
const apiError = ref('')

const employees = ref([])
const candidates = ref([])
const onboardingTasks = ref([])
const leaveRequests = ref([])
const attendanceEntries = ref([])
const shiftPlan = ref([])
const expenseClaims = ref([])
const payrollRows = ref([])
const complianceDeadlines = ref([])
const safetyTasks = ref([])
const devices = ref([])
const externalProfessionals = ref([])
const integrations = ref([])
const securityControls = ref([])
const timeline = ref([])

const payrollState = reactive({
  month: nowLabel,
  status: 'Bozza',
  sepaBatchSent: false,
  f24Generated: false,
  f24SharedWithAdvisor: false,
})

const draftEmployee = reactive({
  name: '',
  role: '',
  department: 'Operations',
  contract: 'Tempo indeterminato',
  startDate: todayIso,
  ral: 28000,
})

const draftLeave = reactive({
  employeeId: null,
  type: 'Ferie',
  from: todayIso,
  to: todayIso,
  days: 1,
})

const draftExpense = reactive({
  employeeId: null,
  category: 'Trasferta',
  amount: 0,
})

const draftDeadline = reactive({
  title: '',
  category: 'Contratti',
  dueDate: todayIso,
  owner: 'HR',
})

const budgetSimulator = reactive({
  gross: 32000,
  contract: 'Tempo indeterminato',
  incentive: 'Nessuna',
})

const applyState = (state) => {
  employees.value = Array.isArray(state.employees) ? state.employees : []
  candidates.value = Array.isArray(state.candidates) ? state.candidates : []
  onboardingTasks.value = Array.isArray(state.onboardingTasks) ? state.onboardingTasks : []
  leaveRequests.value = Array.isArray(state.leaveRequests) ? state.leaveRequests : []
  attendanceEntries.value = Array.isArray(state.attendanceEntries) ? state.attendanceEntries : []
  shiftPlan.value = Array.isArray(state.shiftPlan) ? state.shiftPlan : []
  expenseClaims.value = Array.isArray(state.expenseClaims) ? state.expenseClaims : []
  payrollRows.value = Array.isArray(state.payrollRows) ? state.payrollRows : []
  complianceDeadlines.value = Array.isArray(state.complianceDeadlines) ? state.complianceDeadlines : []
  safetyTasks.value = Array.isArray(state.safetyTasks) ? state.safetyTasks : []
  devices.value = Array.isArray(state.devices) ? state.devices : []
  externalProfessionals.value = Array.isArray(state.externalProfessionals) ? state.externalProfessionals : []
  integrations.value = Array.isArray(state.integrations) ? state.integrations : []
  securityControls.value = Array.isArray(state.securityControls) ? state.securityControls : []
  timeline.value = Array.isArray(state.timeline) ? state.timeline : []
  Object.assign(payrollState, {
    month: nowLabel,
    status: 'Bozza',
    sepaBatchSent: false,
    f24Generated: false,
    f24SharedWithAdvisor: false,
    ...(state.payrollState ?? {}),
  })
}

const parseError = async (response) => {
  try {
    const payload = await response.json()
    if (payload.error) {
      return payload.error
    }
  } catch {
    // ignore
  }

  return `Request failed (${response.status})`
}

const requestState = async (path, options = {}) => {
  const response = await fetch(`${API_BASE}${path}`, options)
  if (!response.ok) {
    throw new Error(await parseError(response))
  }

  return response.json()
}

const loadBootstrap = async () => {
  isLoading.value = true
  apiError.value = ''

  try {
    const state = await requestState('/bootstrap/')
    applyState(state)
  } catch (error) {
    apiError.value = error instanceof Error ? error.message : 'Unable to load backend state'
  } finally {
    isLoading.value = false
  }
}

const postStateMutation = async (path, payload) => {
  isSubmitting.value = true
  apiError.value = ''

  const requestOptions = {
    method: 'POST',
  }

  if (payload !== undefined) {
    requestOptions.headers = {
      'Content-Type': 'application/json',
    }
    requestOptions.body = JSON.stringify(payload)
  }

  try {
    const state = await requestState(path, requestOptions)
    applyState(state)
  } catch (error) {
    apiError.value = error instanceof Error ? error.message : 'Mutation failed'
  } finally {
    isSubmitting.value = false
  }
}

const activeModuleMeta = computed(
  () => modules.find((moduleItem) => moduleItem.id === activeModule.value) ?? modules[0],
)

const employeeMap = computed(() => {
  const map = new Map()

  for (const employee of employees.value) {
    map.set(employee.id, employee)
  }

  return map
})

const getEmployeeName = (employeeId) => employeeMap.value.get(employeeId)?.name ?? 'Non assegnato'

const pendingLeaves = computed(
  () => leaveRequests.value.filter((request) => request.status === 'In attesa').length,
)
const pendingExpenses = computed(
  () => expenseClaims.value.filter((claim) => claim.status === 'In attesa').length,
)
const overdueDeadlines = computed(
  () => complianceDeadlines.value.filter((deadline) => deadline.status === 'Scaduta').length,
)
const openSafetyTasks = computed(
  () => safetyTasks.value.filter((task) => task.status !== 'Completata').length,
)

const totalMonthlyPayroll = computed(() =>
  payrollRows.value.reduce((sum, row) => sum + row.net + row.reimbursements + row.bonus, 0),
)

const totalCompanyCostEstimate = computed(() =>
  employees.value.reduce((sum, employee) => sum + employee.ral * 1.36, 0),
)

const activeHeadcount = computed(
  () => employees.value.filter((employee) => employee.status === 'Attivo').length,
)

const avgVacationBalance = computed(() => {
  if (employees.value.length === 0) {
    return 0
  }

  const totalBalance = employees.value.reduce((sum, employee) => sum + employee.vacationBalance, 0)
  return Math.round((totalBalance / employees.value.length) * 10) / 10
})

const moduleBadges = computed(() => ({
  dashboard: pendingLeaves.value + pendingExpenses.value + overdueDeadlines.value,
  time: pendingLeaves.value,
  payroll: pendingExpenses.value + (payrollState.status === 'Bozza' ? 1 : 0),
  compliance: overdueDeadlines.value,
  safety: openSafetyTasks.value,
  ecosystem: externalProfessionals.value.filter((pro) => pro.status !== 'Connesso').length,
  security: securityControls.value.filter((control) => control.status === 'Da rivedere').length,
}))

const progressHiring = computed(() => {
  const total = candidates.value.length
  if (!total) {
    return 0
  }

  const signed = candidates.value.filter((candidate) => candidate.signed).length
  return Math.round((signed / total) * 100)
})

const topDeadlines = computed(() =>
  [...complianceDeadlines.value]
    .sort((a, b) => new Date(a.dueDate).getTime() - new Date(b.dueDate).getTime())
    .slice(0, 4),
)

const reportRows = computed(() => {
  const absenteeismRate = Math.min(
    12,
    Math.round(((leaveRequests.value.length + 1) / Math.max(1, activeHeadcount.value * 20)) * 100 * 10) /
      10,
  )

  return [
    {
      metric: 'Headcount attivo',
      value: String(activeHeadcount.value),
      trend: '+1 vs mese scorso',
    },
    {
      metric: 'Costo personale stimato annuo',
      value: formatCurrency(totalCompanyCostEstimate.value),
      trend: '+2.8% y/y',
    },
    {
      metric: 'Assenteismo',
      value: `${absenteeismRate}%`,
      trend: '-0.7 pp',
    },
    {
      metric: 'Ferie medie residue',
      value: `${avgVacationBalance.value} giorni`,
      trend: 'stabile',
    },
  ]
})

const payrollDiffVsLastMonth = computed(() => {
  const lastMonth = totalMonthlyPayroll.value * 0.96
  return totalMonthlyPayroll.value - lastMonth
})

const simulationMultiplier = computed(() => {
  switch (budgetSimulator.contract) {
    case 'Apprendistato':
      return 1.24
    case 'Collaborazione':
      return 1.18
    case 'Tempo determinato':
      return 1.31
    default:
      return 1.36
  }
})

const simulationIncentive = computed(() => {
  switch (budgetSimulator.incentive) {
    case 'Under 36':
      return 3200
    case 'Incentivo donne':
      return 5000
    case 'Sud e ZES':
      return 4200
    default:
      return 0
  }
})

const simulatedCompanyCost = computed(() => {
  const gross = Math.max(0, Number(budgetSimulator.gross) || 0)
  return Math.round(gross * simulationMultiplier.value - simulationIncentive.value)
})

const simulatedMonthlyNet = computed(() => {
  const gross = Math.max(0, Number(budgetSimulator.gross) || 0)
  const annualNet = gross * 0.57
  return Math.round(annualNet / 13)
})

const addEmployee = async () => {
  if (!draftEmployee.name.trim() || !draftEmployee.role.trim()) {
    return
  }

  await postStateMutation('/employees/', {
    name: draftEmployee.name.trim(),
    role: draftEmployee.role.trim(),
    department: draftEmployee.department,
    contract: draftEmployee.contract,
    startDate: draftEmployee.startDate,
    ral: Number(draftEmployee.ral),
  })

  if (apiError.value) {
    return
  }

  draftEmployee.name = ''
  draftEmployee.role = ''
  draftEmployee.department = 'Operations'
  draftEmployee.contract = 'Tempo indeterminato'
  draftEmployee.startDate = todayIso
  draftEmployee.ral = 28000
}

const createLeaveRequest = async () => {
  if (!draftLeave.employeeId) {
    return
  }

  await postStateMutation('/leave-requests/', {
    employeeId: Number(draftLeave.employeeId),
    type: draftLeave.type,
    from: draftLeave.from,
    to: draftLeave.to,
    days: Math.max(1, Number(draftLeave.days) || 1),
  })
}

const updateLeaveStatus = async (requestId, status) => {
  await postStateMutation(`/leave-requests/${requestId}/status/`, { status })
}

const addExpenseClaim = async () => {
  if (!draftExpense.employeeId) {
    return
  }

  const amount = Math.max(0, Number(draftExpense.amount) || 0)
  if (!amount) {
    return
  }

  await postStateMutation('/expense-claims/', {
    employeeId: Number(draftExpense.employeeId),
    category: draftExpense.category,
    amount,
  })

  if (!apiError.value) {
    draftExpense.amount = 0
  }
}

const updateExpenseStatus = async (claimId, status) => {
  await postStateMutation(`/expense-claims/${claimId}/status/`, { status })
}

const finalizePayroll = async () => {
  await postStateMutation('/payroll/finalize/')
}

const shareF24 = async () => {
  await postStateMutation('/payroll/share-f24/')
}

const addDeadline = async () => {
  if (!draftDeadline.title.trim()) {
    return
  }

  await postStateMutation('/compliance-deadlines/', {
    title: draftDeadline.title.trim(),
    category: draftDeadline.category,
    dueDate: draftDeadline.dueDate,
    owner: draftDeadline.owner,
  })

  if (apiError.value) {
    return
  }

  draftDeadline.title = ''
  draftDeadline.category = 'Contratti'
  draftDeadline.dueDate = todayIso
  draftDeadline.owner = 'HR'
}

const completeDeadline = async (deadlineId) => {
  await postStateMutation(`/compliance-deadlines/${deadlineId}/complete/`)
}

const planSafetyTask = async (taskId) => {
  await postStateMutation(`/safety-tasks/${taskId}/advance/`)
}

const advanceCandidate = async (candidateId) => {
  await postStateMutation(`/candidates/${candidateId}/advance/`)
}

const toggleOnboardingTask = async (taskId) => {
  await postStateMutation(`/onboarding-tasks/${taskId}/toggle/`)
}

const syncIntegration = async (integrationId) => {
  await postStateMutation(`/integrations/${integrationId}/sync/`)
}

const markControlReviewed = async (controlId) => {
  await postStateMutation(`/security-controls/${controlId}/review/`)
}

const exportReport = async () => {
  await postStateMutation('/reports/export/')
}

const jumpToModule = (moduleId) => {
  activeModule.value = moduleId
}

watch(
  employees,
  (employeeList) => {
    if (!employeeList.length) {
      draftLeave.employeeId = null
      draftExpense.employeeId = null
      return
    }

    const firstId = employeeList[0].id
    const hasLeaveEmployee = employeeList.some((employee) => employee.id === Number(draftLeave.employeeId))
    if (!hasLeaveEmployee) {
      draftLeave.employeeId = firstId
    }

    const hasExpenseEmployee = employeeList.some(
      (employee) => employee.id === Number(draftExpense.employeeId),
    )
    if (!hasExpenseEmployee) {
      draftExpense.employeeId = firstId
    }
  },
  { immediate: true },
)

onMounted(async () => {
  await loadBootstrap()
})
</script>

<template>
  <div class="platform">
    <aside class="sidebar">
      <div class="brand">
        <p class="badge">Alby Intelligence HR</p>
        <h1>SME Italia Ops</h1>
        <p>Gestione burocratica, HR e payroll in un unico ambiente operativo.</p>
      </div>

      <nav class="module-nav" aria-label="Moduli applicazione">
        <button
          v-for="moduleItem in modules"
          :key="moduleItem.id"
          type="button"
          class="module-btn"
          :class="{ active: moduleItem.id === activeModule }"
          @click="activeModule = moduleItem.id"
        >
          <span>{{ moduleItem.label }}</span>
          <small v-if="moduleBadges[moduleItem.id]">{{ moduleBadges[moduleItem.id] }}</small>
        </button>
      </nav>

      <section class="sidebar-card">
        <h2>Stato rapido</h2>
        <p><strong>{{ activeHeadcount }}</strong> dipendenti attivi</p>
        <p><strong>{{ pendingLeaves }}</strong> ferie/permessi da approvare</p>
        <p><strong>{{ pendingExpenses }}</strong> note spese in attesa</p>
        <p><strong>{{ overdueDeadlines }}</strong> scadenze scadute</p>
      </section>
    </aside>

    <main class="workspace">
      <header class="workspace-header">
        <div>
          <p class="workspace-eyebrow">{{ activeModuleMeta.label }}</p>
          <h2>{{ activeModuleMeta.title }}</h2>
          <p>{{ activeModuleMeta.description }}</p>
        </div>

        <div class="workspace-meta">
          <span>Periodo paghe: {{ payrollState.month }}</span>
          <span>Stato payroll: {{ payrollState.status }}</span>
        </div>
      </header>

      <p v-if="isLoading" class="status-banner">Caricamento dati dal backend...</p>
      <p v-else-if="isSubmitting" class="status-banner">Salvataggio in corso...</p>
      <p v-if="apiError" class="status-banner error">{{ apiError }}</p>

      <section class="kpi-grid" aria-label="KPI principali">
        <article class="kpi-card">
          <span>Payroll del mese</span>
          <strong>{{ formatCurrency(totalMonthlyPayroll) }}</strong>
          <small>Delta vs mese scorso: {{ formatCurrency(payrollDiffVsLastMonth) }}</small>
        </article>

        <article class="kpi-card">
          <span>Costo annuo stimato</span>
          <strong>{{ formatCurrency(totalCompanyCostEstimate) }}</strong>
          <small>Basato su headcount attuale</small>
        </article>

        <article class="kpi-card">
          <span>Assunzioni con contratto firmato</span>
          <strong>{{ progressHiring }}%</strong>
          <small>Pipeline recruiting + onboarding</small>
        </article>

        <article class="kpi-card warn">
          <span>Alert operativi</span>
          <strong>{{ pendingLeaves + pendingExpenses + overdueDeadlines }}</strong>
          <small>Richieste da risolvere oggi</small>
        </article>
      </section>

      <section v-if="activeModule === 'dashboard'" class="module-layout">
        <article class="panel">
          <header class="panel-head">
            <h3>Scadenze prioritarie</h3>
            <button type="button" class="link-btn" @click="jumpToModule('compliance')">
              Apri scadenzario
            </button>
          </header>

          <div class="list-grid">
            <div v-for="deadline in topDeadlines" :key="deadline.id" class="list-item">
              <div>
                <strong>{{ deadline.title }}</strong>
                <p>{{ deadline.category }} - {{ deadline.owner }}</p>
              </div>
              <div class="list-meta">
                <span>{{ formatDate(deadline.dueDate) }}</span>
                <em :class="['state-pill', deadline.status.toLowerCase().replace(' ', '-')]">
                  {{ deadline.status }}
                </em>
              </div>
            </div>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Quick actions</h3>
          </header>

          <div class="button-grid">
            <button type="button" class="action-btn" @click="jumpToModule('hiring')">
              Nuova assunzione digitale
            </button>
            <button type="button" class="action-btn" @click="jumpToModule('payroll')">
              Prepara cedolini e F24
            </button>
            <button type="button" class="action-btn" @click="jumpToModule('time')">
              Approva ferie e timbrature
            </button>
            <button type="button" class="action-btn" @click="jumpToModule('reports')">
              Apri report e budget
            </button>
          </div>
        </article>

        <article class="panel wide">
          <header class="panel-head">
            <h3>Attivita recenti</h3>
          </header>

          <div class="timeline">
            <div v-for="event in timeline" :key="event.id" class="timeline-row">
              <span>{{ event.at }}</span>
              <p>{{ event.text }}</p>
            </div>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'hiring'" class="module-layout">
        <article class="panel">
          <header class="panel-head">
            <h3>Pipeline assunzioni</h3>
          </header>

          <div class="list-grid">
            <div v-for="candidate in candidates" :key="candidate.id" class="list-item">
              <div>
                <strong>{{ candidate.name }}</strong>
                <p>{{ candidate.role }} - Start {{ formatDate(candidate.startDate) }}</p>
              </div>

              <div class="list-meta">
                <em class="state-pill in-corso">{{ candidate.stage }}</em>
                <button type="button" class="mini-btn" @click="advanceCandidate(candidate.id)">
                  Avanza step
                </button>
              </div>
            </div>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Checklist onboarding</h3>
          </header>

          <div class="list-grid">
            <div v-for="task in onboardingTasks" :key="task.id" class="list-item">
              <div>
                <strong>{{ task.title }}</strong>
                <p>{{ task.owner }} - Entro {{ formatDate(task.dueDate) }}</p>
              </div>

              <button type="button" class="mini-btn" @click="toggleOnboardingTask(task.id)">
                {{ task.done ? 'Riapri' : 'Completa' }}
              </button>
            </div>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'people'" class="module-layout">
        <article class="panel wide">
          <header class="panel-head">
            <h3>Directory dipendenti</h3>
          </header>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Nome</th>
                  <th>Ruolo</th>
                  <th>Reparto</th>
                  <th>Contratto</th>
                  <th>RAL</th>
                  <th>Ferie residue</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="employee in employees" :key="employee.id">
                  <td>{{ employee.name }}</td>
                  <td>{{ employee.role }}</td>
                  <td>{{ employee.department }}</td>
                  <td>{{ employee.contract }}</td>
                  <td>{{ formatCurrency(employee.ral) }}</td>
                  <td>{{ employee.vacationBalance }} giorni</td>
                </tr>
              </tbody>
            </table>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Nuovo dipendente</h3>
          </header>

          <form class="form-grid" @submit.prevent="addEmployee">
            <label>
              Nome e cognome
              <input v-model="draftEmployee.name" type="text" required />
            </label>
            <label>
              Ruolo
              <input v-model="draftEmployee.role" type="text" required />
            </label>
            <label>
              Reparto
              <select v-model="draftEmployee.department">
                <option>Operations</option>
                <option>Commerciale</option>
                <option>Amministrazione</option>
                <option>Produzione</option>
              </select>
            </label>
            <label>
              Contratto
              <select v-model="draftEmployee.contract">
                <option>Tempo indeterminato</option>
                <option>Tempo determinato</option>
                <option>Part-time</option>
                <option>Intermittente</option>
                <option>Apprendistato</option>
              </select>
            </label>
            <label>
              Data inizio
              <input v-model="draftEmployee.startDate" type="date" />
            </label>
            <label>
              RAL
              <input v-model.number="draftEmployee.ral" type="number" min="10000" step="500" />
            </label>
            <button class="action-btn" type="submit">Salva dipendente</button>
          </form>
        </article>
      </section>

      <section v-else-if="activeModule === 'time'" class="module-layout">
        <article class="panel">
          <header class="panel-head">
            <h3>Richieste ferie e permessi</h3>
          </header>

          <div class="list-grid">
            <div v-for="request in leaveRequests" :key="request.id" class="list-item">
              <div>
                <strong>{{ getEmployeeName(request.employeeId) }}</strong>
                <p>
                  {{ request.type }} - {{ formatDate(request.from) }} / {{ formatDate(request.to) }}
                  ({{ request.days }}g)
                </p>
              </div>

              <div class="list-meta inline-actions">
                <em class="state-pill" :class="request.status.toLowerCase().replace(' ', '-')">
                  {{ request.status }}
                </em>
                <button
                  v-if="request.status === 'In attesa'"
                  type="button"
                  class="mini-btn"
                  @click="updateLeaveStatus(request.id, 'Approvata')"
                >
                  Approva
                </button>
                <button
                  v-if="request.status === 'In attesa'"
                  type="button"
                  class="mini-btn ghost"
                  @click="updateLeaveStatus(request.id, 'Rifiutata')"
                >
                  Rifiuta
                </button>
              </div>
            </div>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Nuova richiesta</h3>
          </header>

          <form class="form-grid" @submit.prevent="createLeaveRequest">
            <label>
              Dipendente
              <select v-model.number="draftLeave.employeeId">
                <option v-for="employee in employees" :key="employee.id" :value="employee.id">
                  {{ employee.name }}
                </option>
              </select>
            </label>
            <label>
              Tipologia
              <select v-model="draftLeave.type">
                <option>Ferie</option>
                <option>Permesso</option>
                <option>Malattia</option>
              </select>
            </label>
            <label>
              Dal
              <input v-model="draftLeave.from" type="date" />
            </label>
            <label>
              Al
              <input v-model="draftLeave.to" type="date" />
            </label>
            <label>
              Giorni
              <input v-model.number="draftLeave.days" type="number" min="1" />
            </label>
            <button class="action-btn" type="submit">Invia richiesta</button>
          </form>
        </article>

        <article class="panel wide">
          <header class="panel-head">
            <h3>Timbrature e turni</h3>
          </header>

          <div class="split-grid">
            <div>
              <h4>Timbrature oggi</h4>
              <div class="list-grid compact">
                <div v-for="entry in attendanceEntries" :key="entry.id" class="list-item">
                  <div>
                    <strong>{{ getEmployeeName(entry.employeeId) }}</strong>
                    <p>{{ entry.checkIn }} - {{ entry.checkOut }} ({{ entry.method }})</p>
                  </div>
                  <span>{{ entry.location }}</span>
                </div>
              </div>
            </div>

            <div>
              <h4>Piano turni settimanale</h4>
              <div class="list-grid compact">
                <div v-for="shift in shiftPlan" :key="shift.id" class="list-item">
                  <div>
                    <strong>{{ getEmployeeName(shift.employeeId) }} - {{ shift.day }}</strong>
                    <p>{{ shift.start }} - {{ shift.end }} | Straordinario: {{ shift.overtimeHours }}h</p>
                  </div>
                  <span>{{ formatCurrency(shift.cost) }}</span>
                </div>
              </div>
            </div>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'payroll'" class="module-layout">
        <article class="panel">
          <header class="panel-head">
            <h3>Workflow cedolini</h3>
          </header>

          <div class="list-grid">
            <div v-for="row in payrollRows" :key="row.id" class="list-item">
              <div>
                <strong>{{ getEmployeeName(row.employeeId) }}</strong>
                <p>
                  Netto {{ formatCurrency(row.net) }} | Rimborsi {{ formatCurrency(row.reimbursements) }} |
                  Variabili {{ formatCurrency(row.bonus) }}
                </p>
              </div>

              <em class="state-pill" :class="row.sent ? 'completata' : 'in-corso'">
                {{ row.sent ? 'Cedolino inviato' : 'Da inviare' }}
              </em>
            </div>
          </div>

          <div class="inline-actions top-space">
            <button type="button" class="action-btn" @click="finalizePayroll">
              Valida cedolini e genera batch SEPA
            </button>
            <button
              type="button"
              class="action-btn ghost"
              :disabled="!payrollState.f24Generated"
              @click="shareF24"
            >
              Invia F24 al commercialista
            </button>
          </div>

          <p class="module-note">
            Batch SEPA: <strong>{{ payrollState.sepaBatchSent ? 'Pronto' : 'Non generato' }}</strong> |
            F24: <strong>{{ payrollState.f24Generated ? 'Generato' : 'Da generare' }}</strong>
          </p>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Nota spese</h3>
          </header>

          <form class="form-grid" @submit.prevent="addExpenseClaim">
            <label>
              Dipendente
              <select v-model.number="draftExpense.employeeId">
                <option v-for="employee in employees" :key="employee.id" :value="employee.id">
                  {{ employee.name }}
                </option>
              </select>
            </label>
            <label>
              Categoria
              <select v-model="draftExpense.category">
                <option>Trasferta</option>
                <option>Carburante</option>
                <option>Cancelleria</option>
                <option>Rappresentanza</option>
              </select>
            </label>
            <label>
              Importo
              <input v-model.number="draftExpense.amount" type="number" min="1" step="1" />
            </label>
            <button class="action-btn" type="submit">Carica spesa</button>
          </form>

          <div class="list-grid top-space">
            <div v-for="claim in expenseClaims" :key="claim.id" class="list-item">
              <div>
                <strong>{{ getEmployeeName(claim.employeeId) }}</strong>
                <p>{{ claim.category }} - {{ formatCurrency(claim.amount) }}</p>
              </div>

              <div class="list-meta inline-actions">
                <em class="state-pill" :class="claim.status.toLowerCase().replace(' ', '-')">
                  {{ claim.status }}
                </em>
                <button
                  v-if="claim.status === 'In attesa'"
                  type="button"
                  class="mini-btn"
                  @click="updateExpenseStatus(claim.id, 'Approvata')"
                >
                  Approva
                </button>
                <button
                  v-if="claim.status === 'In attesa'"
                  type="button"
                  class="mini-btn ghost"
                  @click="updateExpenseStatus(claim.id, 'Rifiutata')"
                >
                  Rifiuta
                </button>
              </div>
            </div>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'compliance'" class="module-layout">
        <article class="panel wide">
          <header class="panel-head">
            <h3>Scadenzario HR digitale</h3>
          </header>

          <div class="list-grid">
            <div v-for="deadline in complianceDeadlines" :key="deadline.id" class="list-item">
              <div>
                <strong>{{ deadline.title }}</strong>
                <p>{{ deadline.category }} - Owner: {{ deadline.owner }}</p>
              </div>

              <div class="list-meta inline-actions">
                <span>{{ formatDate(deadline.dueDate) }}</span>
                <em :class="['state-pill', deadline.status.toLowerCase().replace(' ', '-')]">
                  {{ deadline.status }}
                </em>
                <button
                  v-if="deadline.status !== 'Completata'"
                  type="button"
                  class="mini-btn"
                  @click="completeDeadline(deadline.id)"
                >
                  Segna completata
                </button>
              </div>
            </div>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Nuovo adempimento</h3>
          </header>

          <form class="form-grid" @submit.prevent="addDeadline">
            <label>
              Titolo
              <input v-model="draftDeadline.title" type="text" required />
            </label>
            <label>
              Categoria
              <select v-model="draftDeadline.category">
                <option>Contratti</option>
                <option>Paghe</option>
                <option>Sicurezza</option>
                <option>Visite mediche</option>
              </select>
            </label>
            <label>
              Scadenza
              <input v-model="draftDeadline.dueDate" type="date" />
            </label>
            <label>
              Owner
              <select v-model="draftDeadline.owner">
                <option>HR</option>
                <option>Finance</option>
                <option>RSPP</option>
                <option>IT</option>
              </select>
            </label>
            <button class="action-btn" type="submit">Aggiungi scadenza</button>
          </form>
        </article>
      </section>

      <section v-else-if="activeModule === 'safety'" class="module-layout">
        <article class="panel wide">
          <header class="panel-head">
            <h3>Corsi sicurezza e visite mediche</h3>
          </header>

          <div class="list-grid">
            <div v-for="task in safetyTasks" :key="task.id" class="list-item">
              <div>
                <strong>{{ task.type }}</strong>
                <p>{{ getEmployeeName(task.employeeId) }} - Entro {{ formatDate(task.dueDate) }}</p>
              </div>

              <div class="list-meta inline-actions">
                <em class="state-pill" :class="task.status.toLowerCase().replace(' ', '-')">
                  {{ task.status }}
                </em>
                <button
                  v-if="task.status !== 'Completata'"
                  type="button"
                  class="mini-btn"
                  @click="planSafetyTask(task.id)"
                >
                  Avanza
                </button>
              </div>
            </div>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'reports'" class="module-layout">
        <article class="panel wide">
          <header class="panel-head">
            <h3>Report HR e KPI</h3>
            <button type="button" class="link-btn" @click="exportReport">Esporta Excel</button>
          </header>

          <div class="metric-grid">
            <div v-for="item in reportRows" :key="item.metric" class="metric-card">
              <span>{{ item.metric }}</span>
              <strong>{{ item.value }}</strong>
              <small>{{ item.trend }}</small>
            </div>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Simulatore costo azienda / netto</h3>
          </header>

          <form class="form-grid" @submit.prevent>
            <label>
              Lordo annuo
              <input v-model.number="budgetSimulator.gross" type="number" min="10000" step="500" />
            </label>
            <label>
              Tipologia rapporto
              <select v-model="budgetSimulator.contract">
                <option>Tempo indeterminato</option>
                <option>Tempo determinato</option>
                <option>Apprendistato</option>
                <option>Collaborazione</option>
              </select>
            </label>
            <label>
              Agevolazione
              <select v-model="budgetSimulator.incentive">
                <option>Nessuna</option>
                <option>Under 36</option>
                <option>Incentivo donne</option>
                <option>Sud e ZES</option>
              </select>
            </label>
          </form>

          <div class="calc-result">
            <p>
              Costo azienda stimato: <strong>{{ formatCurrency(simulatedCompanyCost) }}</strong>
            </p>
            <p>Netto mensile stimato: <strong>{{ formatCurrency(simulatedMonthlyNet) }}</strong></p>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'assets'" class="module-layout">
        <article class="panel wide">
          <header class="panel-head">
            <h3>Device aziendali</h3>
          </header>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Asset tag</th>
                  <th>Tipologia</th>
                  <th>Assegnatario</th>
                  <th>Stato</th>
                  <th>Fine noleggio</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="device in devices" :key="device.id">
                  <td>{{ device.assetTag }}</td>
                  <td>{{ device.kind }}</td>
                  <td>{{ getEmployeeName(device.employeeId) }}</td>
                  <td>{{ device.status }}</td>
                  <td>{{ formatDate(device.leaseEnd) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'ecosystem'" class="module-layout">
        <article class="panel">
          <header class="panel-head">
            <h3>Professionisti esterni</h3>
          </header>

          <div class="list-grid">
            <div v-for="professional in externalProfessionals" :key="professional.id" class="list-item">
              <div>
                <strong>{{ professional.name }}</strong>
                <p>{{ professional.role }} - Flussi: {{ professional.sharedFlows.join(', ') }}</p>
              </div>
              <em class="state-pill" :class="professional.status === 'Connesso' ? 'completata' : 'in-corso'">
                {{ professional.status }}
              </em>
            </div>
          </div>
        </article>

        <article class="panel">
          <header class="panel-head">
            <h3>Integrazioni HRIS/ATS/API</h3>
          </header>

          <div class="list-grid">
            <div v-for="integration in integrations" :key="integration.id" class="list-item">
              <div>
                <strong>{{ integration.name }}</strong>
                <p>{{ integration.category }} - Ultimo sync {{ integration.lastSync }}</p>
              </div>

              <button type="button" class="mini-btn" @click="syncIntegration(integration.id)">
                Sincronizza ora
              </button>
            </div>
          </div>
        </article>
      </section>

      <section v-else-if="activeModule === 'security'" class="module-layout">
        <article class="panel wide">
          <header class="panel-head">
            <h3>Privacy e sicurezza dati</h3>
          </header>

          <div class="list-grid">
            <div v-for="control in securityControls" :key="control.id" class="list-item">
              <div>
                <strong>{{ control.control }}</strong>
                <p>Owner: {{ control.owner }}</p>
              </div>

              <div class="inline-actions">
                <em class="state-pill" :class="control.status.toLowerCase().replace(' ', '-')">
                  {{ control.status }}
                </em>
                <button
                  v-if="control.status === 'Da rivedere'"
                  type="button"
                  class="mini-btn"
                  @click="markControlReviewed(control.id)"
                >
                  Segna aggiornato
                </button>
              </div>
            </div>
          </div>
        </article>
      </section>
    </main>
  </div>
</template>

<style scoped>
.platform {
  display: grid;
  grid-template-columns: 285px 1fr;
  gap: 1rem;
  min-height: calc(100vh - 3rem);
}

.sidebar {
  border: 1px solid var(--line);
  background: linear-gradient(180deg, rgba(17, 36, 63, 0.95), rgba(24, 62, 87, 0.95));
  border-radius: 22px;
  padding: 1rem;
  display: grid;
  align-content: start;
  gap: 1rem;
  color: #eff6ff;
  position: sticky;
  top: 1rem;
  max-height: calc(100vh - 2.5rem);
  overflow: auto;
}

.brand {
  display: grid;
  gap: 0.4rem;
}

.badge {
  margin: 0;
  font-size: 0.73rem;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: rgba(255, 255, 255, 0.72);
}

.brand h1 {
  margin: 0;
  font-family: var(--font-heading);
  font-size: 1.45rem;
  line-height: 1.1;
}

.brand p {
  margin: 0;
  color: rgba(255, 255, 255, 0.88);
  font-size: 0.9rem;
}

.module-nav {
  display: grid;
  gap: 0.4rem;
}

.module-btn {
  appearance: none;
  border: 1px solid rgba(255, 255, 255, 0.15);
  background: rgba(255, 255, 255, 0.06);
  border-radius: 11px;
  color: inherit;
  padding: 0.52rem 0.65rem;
  font: inherit;
  text-align: left;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
}

.module-btn:hover {
  transform: translateX(2px);
  border-color: rgba(255, 255, 255, 0.35);
}

.module-btn.active {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.45);
}

.module-btn small {
  display: inline-grid;
  place-items: center;
  min-width: 1.3rem;
  padding: 0 0.3rem;
  border-radius: 99px;
  font-size: 0.73rem;
  background: #f9b25f;
  color: #2f220f;
}

.sidebar-card {
  border: 1px solid rgba(255, 255, 255, 0.17);
  border-radius: 13px;
  padding: 0.75rem;
  background: rgba(255, 255, 255, 0.07);
  display: grid;
  gap: 0.4rem;
}

.sidebar-card h2 {
  margin: 0;
  font-family: var(--font-heading);
  font-size: 1rem;
}

.sidebar-card p {
  margin: 0;
  color: rgba(255, 255, 255, 0.85);
  font-size: 0.88rem;
}

.workspace {
  border: 1px solid var(--line);
  border-radius: 22px;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.86);
  backdrop-filter: blur(5px);
  display: grid;
  align-content: start;
  gap: 1rem;
}

.workspace-header {
  border: 1px solid var(--line);
  border-radius: 16px;
  background: linear-gradient(140deg, rgba(255, 251, 245, 0.96), rgba(229, 242, 247, 0.95));
  padding: 0.95rem;
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  align-items: start;
}

.workspace-eyebrow {
  margin: 0;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  font-size: 0.72rem;
  color: var(--accent);
}

.workspace-header h2 {
  margin: 0.2rem 0 0;
  font-family: var(--font-heading);
  font-size: clamp(1.25rem, 2vw, 1.85rem);
}

.workspace-header p {
  margin: 0.45rem 0 0;
  color: var(--muted);
  max-width: 64ch;
}

.workspace-meta {
  display: grid;
  gap: 0.35rem;
  font-size: 0.86rem;
  color: var(--muted);
  text-align: right;
}

.status-banner {
  margin: 0;
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 0.55rem 0.65rem;
  font-size: 0.83rem;
  color: #0f506d;
  background: rgba(34, 127, 168, 0.1);
}

.status-banner.error {
  color: #7f1e1e;
  background: rgba(198, 56, 56, 0.12);
  border-color: rgba(198, 56, 56, 0.28);
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.75rem;
}

.kpi-card {
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 0.7rem;
  background: #ffffff;
  display: grid;
  gap: 0.35rem;
  animation: rise 0.36s ease both;
}

.kpi-card:nth-child(2) {
  animation-delay: 0.04s;
}

.kpi-card:nth-child(3) {
  animation-delay: 0.08s;
}

.kpi-card:nth-child(4) {
  animation-delay: 0.12s;
}

.kpi-card span {
  font-size: 0.8rem;
  color: var(--muted);
}

.kpi-card strong {
  font-size: 1.28rem;
  font-family: var(--font-heading);
}

.kpi-card small {
  color: var(--muted);
  font-size: 0.79rem;
}

.kpi-card.warn {
  background: linear-gradient(145deg, rgba(255, 241, 215, 0.92), rgba(255, 246, 230, 0.96));
}

.module-layout {
  display: grid;
  gap: 0.8rem;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.panel {
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 0.8rem;
  background: #fff;
  display: grid;
  align-content: start;
  gap: 0.65rem;
}

.panel.wide {
  grid-column: 1 / -1;
}

.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.8rem;
}

.panel-head h3 {
  margin: 0;
  font-family: var(--font-heading);
  font-size: 1.02rem;
}

.link-btn {
  border: 0;
  background: transparent;
  color: var(--accent);
  font: inherit;
  font-size: 0.86rem;
  cursor: pointer;
  padding: 0;
}

.button-grid {
  display: grid;
  gap: 0.5rem;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
}

.action-btn,
.mini-btn {
  appearance: none;
  border: 1px solid transparent;
  border-radius: 10px;
  background: #176d72;
  color: #ecf7f7;
  padding: 0.5rem 0.7rem;
  font: inherit;
  font-size: 0.88rem;
  cursor: pointer;
  transition: transform 0.2s ease, filter 0.2s ease, border-color 0.2s ease;
}

.action-btn:hover,
.mini-btn:hover {
  transform: translateY(-1px);
  filter: brightness(1.04);
}

.action-btn.ghost,
.mini-btn.ghost {
  background: transparent;
  border-color: var(--line);
  color: var(--ink);
}

.action-btn:disabled,
.mini-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.list-grid {
  display: grid;
  gap: 0.5rem;
}

.list-grid.compact {
  gap: 0.4rem;
}

.list-item {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 0.58rem 0.65rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.9rem;
  background: rgba(255, 255, 255, 0.95);
}

.list-item strong {
  font-size: 0.93rem;
}

.list-item p,
.list-item span {
  margin: 0.18rem 0 0;
  font-size: 0.84rem;
  color: var(--muted);
}

.list-meta {
  text-align: right;
  display: grid;
  gap: 0.35rem;
  justify-items: end;
}

.inline-actions {
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.split-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.7rem;
}

.split-grid h4 {
  margin: 0 0 0.4rem;
  font-family: var(--font-heading);
  font-size: 0.95rem;
}

.state-pill {
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  border: 1px solid transparent;
  padding: 0.14rem 0.55rem;
  font-size: 0.72rem;
  line-height: 1.2;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-family: var(--font-heading);
}

.state-pill.in-corso,
.state-pill.registrata,
.state-pill.pianificata,
.state-pill.da-pianificare {
  background: rgba(34, 127, 168, 0.13);
  border-color: rgba(34, 127, 168, 0.32);
  color: #0f506d;
}

.state-pill.in-attesa,
.state-pill.da-rivedere,
.state-pill.scaduta {
  background: rgba(214, 136, 35, 0.16);
  border-color: rgba(214, 136, 35, 0.3);
  color: #73490f;
}

.state-pill.approvata,
.state-pill.completata,
.state-pill.aggiornato,
.state-pill.attiva,
.state-pill.firmato {
  background: rgba(38, 138, 92, 0.14);
  border-color: rgba(38, 138, 92, 0.32);
  color: #11593a;
}

.state-pill.rifiutata {
  background: rgba(198, 56, 56, 0.14);
  border-color: rgba(198, 56, 56, 0.34);
  color: #7f1e1e;
}

.form-grid {
  display: grid;
  gap: 0.45rem;
}

.form-grid label {
  display: grid;
  gap: 0.25rem;
  font-size: 0.85rem;
  color: var(--muted);
}

.form-grid input,
.form-grid select {
  width: 100%;
  border: 1px solid var(--line);
  border-radius: 9px;
  padding: 0.45rem 0.5rem;
  font: inherit;
  color: var(--ink);
  background: #fff;
}

.form-grid input:focus,
.form-grid select:focus {
  outline: none;
  border-color: color-mix(in srgb, var(--accent) 60%, white);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 14%, transparent);
}

.table-wrap {
  overflow: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.86rem;
}

thead th {
  text-align: left;
  font-family: var(--font-heading);
  border-bottom: 1px solid var(--line);
  padding: 0.45rem;
  white-space: nowrap;
}

tbody td {
  border-bottom: 1px solid color-mix(in srgb, var(--line) 75%, white);
  padding: 0.45rem;
  white-space: nowrap;
}

.timeline {
  display: grid;
  gap: 0.45rem;
}

.timeline-row {
  border-left: 2px solid color-mix(in srgb, var(--accent) 36%, white);
  padding: 0.35rem 0 0.35rem 0.6rem;
}

.timeline-row span {
  display: inline-block;
  font-size: 0.72rem;
  font-family: var(--font-heading);
  color: var(--accent);
}

.timeline-row p {
  margin: 0.22rem 0 0;
  color: var(--muted);
  font-size: 0.87rem;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 0.5rem;
}

.metric-card {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 0.55rem;
  display: grid;
  gap: 0.25rem;
}

.metric-card span {
  color: var(--muted);
  font-size: 0.8rem;
}

.metric-card strong {
  font-family: var(--font-heading);
  font-size: 1.08rem;
}

.metric-card small {
  color: var(--muted);
  font-size: 0.78rem;
}

.calc-result {
  border: 1px dashed var(--line);
  border-radius: 12px;
  padding: 0.65rem;
  display: grid;
  gap: 0.3rem;
  background: rgba(239, 247, 248, 0.7);
}

.calc-result p,
.module-note {
  margin: 0;
  color: var(--muted);
  font-size: 0.87rem;
}

.top-space {
  margin-top: 0.4rem;
}

@keyframes rise {
  from {
    opacity: 0;
    transform: translateY(8px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 1200px) {
  .platform {
    grid-template-columns: 1fr;
  }

  .sidebar {
    position: static;
    max-height: none;
  }

  .module-nav {
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  }

  .workspace-meta {
    text-align: left;
  }
}

@media (max-width: 900px) {
  .workspace-header {
    flex-direction: column;
  }

  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .module-layout,
  .split-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 600px) {
  .kpi-grid {
    grid-template-columns: 1fr;
  }

  .workspace {
    padding: 0.75rem;
  }

  .sidebar {
    padding: 0.75rem;
  }
}
</style>
