package com.example.order.domain;

import java.time.Instant;

public sealed interface DomainEvent permits OrderConfirmed, PaymentRecorded, OrderCancelled {
    String orderId();
    Instant at();
}
