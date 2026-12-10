<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <label for="budget-slider" class="budget-label">
          {{ t('restocking.budget') }}: <strong>{{ formatCurrency(budget, currentCurrency) }}</strong>
        </label>
        <input
          id="budget-slider"
          v-model.number="budget"
          type="range"
          min="0"
          :max="maxBudget"
          :step="STEP"
          class="budget-slider"
        />
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommendedItems') }} ({{ recommended.length }})</h3>
        </div>

        <div v-if="recommended.length === 0" class="empty">{{ t('restocking.noneFit') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.itemName') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th>{{ t('restocking.table.quantity') }}</th>
                <th>{{ t('restocking.table.unitCost') }}</th>
                <th>{{ t('restocking.table.lineTotal') }}</th>
                <th>{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in recommended" :key="item.id">
                <td><strong>{{ item.item_sku }}</strong></td>
                <td>{{ item.item_name }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td>{{ item.quantity }}</td>
                <td>{{ formatCurrencyWithDecimals(item.unit_cost, currentCurrency, 2) }}</td>
                <td><strong>{{ formatCurrency(item.cost, currentCurrency) }}</strong></td>
                <td>{{ item.lead_time_days }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="summary">
          <div>{{ t('restocking.totalCost') }}: <strong>{{ formatCurrency(totalCost, currentCurrency) }}</strong> / {{ formatCurrency(budget, currentCurrency) }}</div>
          <div>{{ t('restocking.remainingBudget') }}: <strong>{{ formatCurrency(budget - totalCost, currentCurrency) }}</strong></div>
        </div>

        <div class="actions">
          <button
            type="button"
            class="place-order"
            :disabled="recommended.length === 0 || submitting"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
          <span v-if="placedOrder" class="message success-text">
            {{ t('restocking.orderPlaced', { orderNumber: placedOrder.order_number }) }}
            <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
          </span>
          <span v-if="submitError" class="message error-text">{{ submitError }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

const STEP = 50

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency } = useI18n()
    const loading = ref(true)
    const error = ref(null)
    const forecasts = ref([])
    const budget = ref(0)
    const submitting = ref(false)
    const submitError = ref(null)
    const placedOrder = ref(null)

    // Increasing trend first, then largest demand gap first
    const candidates = computed(() =>
      forecasts.value
        .map(f => {
          const quantity = f.forecasted_demand - f.current_demand
          return { ...f, quantity, cost: quantity * f.unit_cost }
        })
        .filter(c => c.quantity > 0)
        .sort((a, b) => {
          const ai = a.trend === 'increasing' ? 0 : 1
          const bi = b.trend === 'increasing' ? 0 : 1
          return ai - bi || b.quantity - a.quantity
        })
    )

    const maxBudget = computed(() => {
      const total = candidates.value.reduce((sum, c) => sum + c.cost, 0)
      return Math.ceil(total / STEP) * STEP
    })

    // Greedy: take each whole item in priority order if it fits the remaining budget, else skip and try cheaper later ones
    const recommended = computed(() => {
      let remaining = budget.value
      const picked = []
      for (const c of candidates.value) {
        if (c.cost <= remaining) {
          picked.push(c)
          remaining -= c.cost
        }
      }
      return picked
    })

    const totalCost = computed(() => recommended.value.reduce((sum, c) => sum + c.cost, 0))

    const loadForecasts = async () => {
      try {
        loading.value = true
        error.value = null
        forecasts.value = await api.getDemandForecasts()
        budget.value = maxBudget.value
      } catch (err) {
        error.value = t('restocking.loadFailed', { message: err.message })
      } finally {
        loading.value = false
      }
    }

    const placeOrder = async () => {
      submitting.value = true
      submitError.value = null
      placedOrder.value = null
      try {
        placedOrder.value = await api.createRestockingOrder(
          recommended.value.map(r => ({ sku: r.item_sku, quantity: r.quantity }))
        )
      } catch (err) {
        submitError.value = t('restocking.orderFailed', {
          message: err.response?.data?.detail || err.message
        })
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadForecasts)

    return {
      t,
      currentCurrency,
      formatCurrency,
      formatCurrencyWithDecimals,
      STEP,
      loading,
      error,
      budget,
      maxBudget,
      recommended,
      totalCost,
      submitting,
      submitError,
      placedOrder,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-label {
  display: block;
  color: #64748b;
  margin-bottom: 0.75rem;
}

.budget-label strong {
  color: #0f172a;
}

.budget-slider {
  width: 100%;
}

.empty {
  padding: 1.5rem;
  color: #64748b;
  text-align: center;
}

.summary {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.5rem 2rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #e2e8f0;
  color: #64748b;
}

.summary strong {
  color: #0f172a;
}

.actions {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0 1.5rem 1.25rem;
}

.place-order {
  background: #0f172a;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 0.5rem 1.25rem;
  font-weight: 600;
  cursor: pointer;
}

.place-order:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.success-text {
  color: #059669;
}

.error-text {
  color: #dc2626;
}
</style>
