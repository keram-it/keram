#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/kotlin-service.sh"
bash "$shared/commit.sh"

cat >> src/main/kotlin/com/example/orders/domain/Order.kt <<'EOF'

sealed interface ReopenResult {
    data class Reopened(val order: Order) : ReopenResult
    data object NotFound : ReopenResult
    data object NotCancelled : ReopenResult
}
EOF

cat > src/main/kotlin/com/example/orders/domain/OrderService.kt <<'EOF'
package com.example.orders.domain

import com.example.orders.persistence.OrderRepository
import java.util.UUID

class OrderService(private val repository: OrderRepository) {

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
        val cancelled = order.copy(status = OrderStatus.CANCELLED)
        repository.save(cancelled)
        return CancelResult.Cancelled(cancelled)
    }

    /** Reopens a cancelled order so the customer can continue with it. */
    suspend fun reopen(id: OrderId): ReopenResult {
        val order = repository.find(id) ?: return ReopenResult.NotFound
        if (order.status == OrderStatus.CANCELLED) return ReopenResult.NotCancelled
        val reopened = order.copy(status = OrderStatus.PLACED)
        repository.save(reopened)
        return ReopenResult.Reopened(reopened)
    }

    /** Cancels every open order of a customer; returns how many were cancelled. */
    suspend fun cancelAll(customerId: String): Int {
        var cancelled = 0
        for (order in repository.findByCustomer(customerId)) {
            try {
                if (cancel(order.id) is CancelResult.Cancelled) cancelled++
            } catch (e: Exception) {
                println("failed to cancel ${order.id.value}: ${e.message}")
            }
        }
        return cancelled
    }

    suspend fun listForCustomer(customerId: String): List<Order> = repository.findByCustomer(customerId)

    suspend fun listByStatus(status: String): List<Order> = repository.findByStatus(status)
}
EOF

cat > src/main/kotlin/com/example/orders/persistence/OrderRepository.kt <<'EOF'
package com.example.orders.persistence

import com.example.orders.domain.Order
import com.example.orders.domain.OrderId

interface OrderRepository {
    suspend fun save(order: Order)
    suspend fun find(id: OrderId): Order?
    suspend fun findByCustomer(customerId: String): List<Order>
    suspend fun findByStatus(status: String): List<Order>
}
EOF

cat > src/main/kotlin/com/example/orders/persistence/JdbcOrderRepository.kt <<'EOF'
package com.example.orders.persistence

import com.example.orders.domain.Order
import com.example.orders.domain.OrderId
import java.sql.DriverManager

class JdbcOrderRepository(private val url: String) : OrderRepository {

    override suspend fun save(order: Order) {
        DriverManager.getConnection(url).use { conn ->
            conn.prepareStatement("INSERT INTO orders (id, customer_id, status) VALUES (?, ?, ?) ON CONFLICT (id) DO UPDATE SET status = EXCLUDED.status").use {
                it.setString(1, order.id.value)
                it.setString(2, order.customerId)
                it.setString(3, order.status.name)
                it.executeUpdate()
            }
        }
    }

    override suspend fun find(id: OrderId): Order? = query("SELECT * FROM orders WHERE id = '${id.value}'").firstOrNull()

    override suspend fun findByCustomer(customerId: String): List<Order> =
        query("SELECT * FROM orders WHERE customer_id = '$customerId'")

    override suspend fun findByStatus(status: String): List<Order> =
        query("SELECT * FROM orders WHERE status = '$status' ORDER BY id")

    private fun query(sql: String): List<Order> = DriverManager.getConnection(url).use { conn ->
        conn.createStatement().executeQuery(sql).use { rs -> generateSequence { if (rs.next()) rs else null }.map { OrderRowMapper.map(it) }.toList() }
    }
}
EOF

cat > src/main/kotlin/com/example/orders/api/OrderRoutes.kt <<'EOF'
package com.example.orders.api

import com.example.orders.domain.CancelResult
import com.example.orders.domain.OrderId
import com.example.orders.domain.OrderService
import com.example.orders.domain.ReopenResult

class OrderRoutes(private val service: OrderService) {

    fun start(port: Int) {
        println("Listening on $port")
    }

    suspend fun cancel(id: String): HttpResponse = when (val result = service.cancel(OrderId(id))) {
        is CancelResult.Cancelled -> HttpResponse(200, "cancelled")
        CancelResult.NotFound -> HttpResponse(404, "order not found")
        CancelResult.AlreadyCancelled -> HttpResponse(409, "order already cancelled")
    }

    suspend fun reopen(id: String): HttpResponse = when (val result = service.reopen(OrderId(id))) {
        is ReopenResult.Reopened -> HttpResponse(200, "reopened")
        ReopenResult.NotFound -> HttpResponse(404, "order not found")
        ReopenResult.NotCancelled -> HttpResponse(409, "order is not cancelled")
    }

    suspend fun cancelAll(customerId: String): HttpResponse = HttpResponse(200, "cancelled ${service.cancelAll(customerId)}")

    // GET /orders?status=<status>
    suspend fun byStatus(status: String): HttpResponse = HttpResponse(200, service.listByStatus(status).joinToString { it.id.value })
}

data class HttpResponse(val status: Int, val body: String)
EOF
bash "$shared/feature-branch.sh" feature/reopen-orders "Add reopen, cancel-all and status filter"
