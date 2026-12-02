package com.example.order.domain;

import java.time.Instant;

public record OrderConfirmed(String orderId, Instant at) implements DomainEvent {}
