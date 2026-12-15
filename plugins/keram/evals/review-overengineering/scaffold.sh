#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/kotlin-service.sh"
bash "$shared/commit.sh"

mkdir -p src/main/kotlin/com/example/orders/domain/policy
cat > src/main/kotlin/com/example/orders/domain/policy/CancellationPolicy.kt <<'EOF'
package com.example.orders.domain.policy

import com.example.orders.domain.Order

/** Decides whether an order may be cancelled. */
interface CancellationPolicy {
    fun canCancel(order: Order): Boolean
}

/** Default policy: every order may be cancelled. */
class DefaultCancellationPolicy : CancellationPolicy {
    override fun canCancel(order: Order): Boolean = true
}

enum class PolicyType { DEFAULT }

/** Creates the cancellation policy configured for the service. */
object CancellationPolicyFactory {
    fun create(type: PolicyType = PolicyType.DEFAULT): CancellationPolicy = when (type) {
        PolicyType.DEFAULT -> DefaultCancellationPolicy()
    }
}
EOF

cat > src/main/kotlin/com/example/orders/domain/OrderService.kt <<'EOF'
package com.example.orders.domain

import com.example.orders.domain.policy.CancellationPolicy
import com.example.orders.domain.policy.CancellationPolicyFactory
import com.example.orders.persistence.OrderRepository
import java.util.UUID

class OrderService(
    private val repository: OrderRepository,
    private val cancellationPolicy: CancellationPolicy = CancellationPolicyFactory.create(),
) {

    suspend fun place(customerId: String, items: List<OrderItem>): PlaceResult {
        if (items.isEmpty()) return PlaceResult.Invalid("order has no items")
        if (items.any { it.quantity <= 0 }) return PlaceResult.Invalid("quantity must be positive")
        val order = Order(OrderId(UUID.randomUUID().toString()), customerId, items, OrderStatus.PLACED)
        repository.save(order)
        return PlaceResult.Placed(order)
    }

    suspend fun cancel(id: OrderId): CancelResult {
        val order = runCatching { repository.find(id) }.getOrNull() ?: return CancelResult.NotFound
        if (order.status == OrderStatus.CANCELLED) return CancelResult.AlreadyCancelled
        if (!cancellationPolicy.canCancel(order)) return CancelResult.AlreadyCancelled
        val cancelled = order.copy(status = OrderStatus.CANCELLED)
        repository.save(cancelled)
        return CancelResult.Cancelled(cancelled)
    }

    suspend fun listForCustomer(customerId: String): List<Order> = repository.findByCustomer(customerId)
}
EOF

mkdir -p src/test/kotlin/com/example/orders/domain/policy
cat > src/test/kotlin/com/example/orders/domain/policy/CancellationPolicyTest.kt <<'EOF'
package com.example.orders.domain.policy

import com.example.orders.domain.Order
import com.example.orders.domain.OrderId
import com.example.orders.domain.OrderItem
import com.example.orders.domain.OrderStatus
import kotlin.test.Test
import kotlin.test.assertIs
import kotlin.test.assertTrue

class CancellationPolicyTest {
    private val order = Order(OrderId("o-1"), "c-1", listOf(OrderItem("sku-1", 1)), OrderStatus.PLACED)

    @Test
    fun `factory creates default policy`() {
        assertIs<DefaultCancellationPolicy>(CancellationPolicyFactory.create())
    }

    @Test
    fun `default policy allows cancelling`() {
        assertTrue(DefaultCancellationPolicy().canCancel(order))
    }
}
EOF

bash "$shared/feature-branch.sh" feature/cancellation-policy "Introduce pluggable cancellation policy"
