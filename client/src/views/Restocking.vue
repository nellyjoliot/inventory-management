<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

const { t, currentCurrency, currentLocale } = useI18n()

const demand = ref([])
const loading = ref(true)
const error = ref(null)
const budget = ref(0)
const submitting = ref(false)
const submitError = ref(null)
const confirmation = ref(null)

const money = (v) => formatCurrency(v, currentCurrency.value)
const moneyExact = (v) => formatCurrencyWithDecimals(v, currentCurrency.value, 2)

const needOf = (item) => Math.max(item.forecasted_demand - item.current_stock, 0)
const growthOf = (item) => item.forecasted_demand - item.current_demand

const fullRestockCost = computed(() =>
  demand.value.reduce((sum, i) => sum + needOf(i) * i.unit_cost, 0)
)
const step = computed(() => (fullRestockCost.value >= 10000 ? 100 : 10))
const maxBudget = computed(() =>
  Math.max(step.value, Math.ceil(fullRestockCost.value / step.value) * step.value)
)

const recommendations = computed(() => {
  const ranked = demand.value
    .filter(i => needOf(i) > 0 && growthOf(i) > 0 && i.unit_cost > 0)
    .sort((a, b) => growthOf(b) - growthOf(a))
  let remaining = budget.value
  const result = []
  for (const item of ranked) {
    const qty = Math.min(Math.floor(remaining / item.unit_cost), needOf(item))
    if (qty < 1) continue
    const lineTotal = qty * item.unit_cost
    remaining -= lineTotal
    result.push({
      item_sku: item.item_sku,
      item_name: item.item_name,
      trend: item.trend,
      growth: growthOf(item),
      quantity: qty,
      unit_cost: item.unit_cost,
      line_total: lineTotal,
      lead_time_days: item.lead_time_days
    })
  }
  return result
})

const totalCost = computed(() => recommendations.value.reduce((s, r) => s + r.line_total, 0))
const remainingBudget = computed(() => budget.value - totalCost.value)
const leadTime = computed(() =>
  recommendations.value.reduce((m, r) => Math.max(m, r.lead_time_days), 0)
)

const formatDate = (s) => {
  const d = new Date(s)
  if (isNaN(d.getTime())) return s
  return d.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
    year: 'numeric', month: 'short', day: 'numeric'
  })
}

const loadData = async () => {
  try {
    loading.value = true
    error.value = null
    demand.value = await api.getDemandForecasts()
  } catch (err) {
    error.value = 'Failed to load demand data: ' + err.message
    console.error(err)
  } finally {
    loading.value = false
  }
}

const placeOrder = async () => {
  if (!recommendations.value.length || submitting.value) return
  submitting.value = true
  submitError.value = null
  confirmation.value = null
  try {
    const order = await api.createRestockOrder({
      budget: budget.value,
      items: recommendations.value.map(r => ({ item_sku: r.item_sku, quantity: r.quantity }))
    })
    confirmation.value = { id: order.id, date: order.estimated_delivery }
    await loadData()
  } catch (err) {
    submitError.value = err.response?.data?.detail || t('restocking.failed')
    if (typeof submitError.value !== 'string') submitError.value = JSON.stringify(submitError.value)
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  await loadData()
  budget.value = Math.round(maxBudget.value / 2 / step.value) * step.value
})
</script>

<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading && !demand.length" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-row">
          <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
          <span class="budget-value">{{ money(budget) }}</span>
        </div>
        <input
          id="budget-slider"
          v-model.number="budget"
          type="range"
          min="0"
          :max="maxBudget"
          :step="step"
          class="slider"
        />
        <div class="slider-scale">
          <span>{{ money(0) }}</span>
          <span>{{ money(maxBudget) }}</span>
        </div>
      </div>

      <div class="summary-grid">
        <div class="summary-card">
          <div class="summary-label">{{ t('restocking.totalCost') }}</div>
          <div class="summary-value">{{ moneyExact(totalCost) }}</div>
        </div>
        <div class="summary-card">
          <div class="summary-label">{{ t('restocking.budgetRemaining') }}</div>
          <div class="summary-value">{{ moneyExact(remainingBudget) }}</div>
        </div>
        <div class="summary-card">
          <div class="summary-label">{{ t('restocking.estLeadTime') }}</div>
          <div class="summary-value">{{ t('restocking.days', { count: leadTime }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommended') }} ({{ recommendations.length }})</h3>
          <button
            class="place-btn"
            :disabled="!recommendations.length || submitting"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.submitting') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="confirmation" class="notice success" role="status">
          {{ t('restocking.confirmed', { id: confirmation.id, date: formatDate(confirmation.date) }) }}
        </div>
        <div v-if="submitError" class="notice danger" role="alert">{{ submitError }}</div>

        <div v-if="!recommendations.length" class="empty">{{ t('restocking.noRecommendations') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.sku') }}</th>
                <th>{{ t('restocking.name') }}</th>
                <th>{{ t('restocking.trend') }}</th>
                <th class="num">{{ t('restocking.growth') }}</th>
                <th class="num">{{ t('restocking.quantity') }}</th>
                <th class="num">{{ t('restocking.unitCost') }}</th>
                <th class="num">{{ t('restocking.lineTotal') }}</th>
                <th class="num">{{ t('restocking.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in recommendations" :key="r.item_sku">
                <td><strong>{{ r.item_sku }}</strong></td>
                <td>{{ r.item_name }}</td>
                <td>{{ r.trend }}</td>
                <td class="num">+{{ r.growth }}</td>
                <td class="num">{{ r.quantity }}</td>
                <td class="num">{{ moneyExact(r.unit_cost) }}</td>
                <td class="num">{{ moneyExact(r.line_total) }}</td>
                <td class="num">{{ r.lead_time_days }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.budget-card { padding: var(--space-5); margin-bottom: var(--space-5); }
.budget-row { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 0.75rem; }
.budget-label { font-weight: 600; color: #0f172a; }
.budget-value { font-size: 1.5rem; font-weight: 700; color: #0f172a; }
.slider { width: 100%; accent-color: #475569; }
.slider-scale { display: flex; justify-content: space-between; font-size: 0.813rem; color: #64748b; }
.summary-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--space-4); margin-bottom: var(--space-5); }
.summary-card { background: white; border: 1px solid #e2e8f0; border-radius: var(--radius-md); padding: var(--space-4); box-shadow: var(--shadow-sm); }
.summary-label { font-size: 0.813rem; color: #64748b; }
.summary-value { font-size: 1.25rem; font-weight: 600; color: #0f172a; margin-top: 0.25rem; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.place-btn { background: var(--color-accent); color: white; border: none; border-radius: 6px; padding: 0.5rem 1rem; font-weight: 500; cursor: pointer; }
.place-btn:disabled { background: #cbd5e1; cursor: not-allowed; }
.num { text-align: right; }
.empty { padding: 2rem; text-align: center; color: #64748b; }
.notice { margin: 0.75rem 1rem; padding: 0.625rem 0.875rem; border-radius: 6px; font-size: 0.875rem; }
.notice.success { background: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; }
.notice.danger { background: #fef2f2; color: #991b1b; border: 1px solid #fecaca; }
</style>
