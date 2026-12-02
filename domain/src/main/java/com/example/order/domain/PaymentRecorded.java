package com.example.order.domain;

import java.time.Instant;

public record PaymentRecorded(String orderId, Instant at) implements DomainEvent {}
