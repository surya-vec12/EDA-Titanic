package com.example.order.domain;

import java.time.Instant;

public record OrderCancelled(String orderId, Instant at) implements DomainEvent {}
