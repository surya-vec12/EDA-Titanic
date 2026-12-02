package com.example.order.domain;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * Order aggregate root. Pure Java: no Spring, JPA, HTTP or DB types.
 * Time is passed in as a parameter so the domain never reads the clock.
 */
public class Order {
    private final String id;
    private final List<OrderLine> lines = new ArrayList<>();
    private final List<DomainEvent> events = new ArrayList<>();
    private OrderStatus status = OrderStatus.DRAFT;

    public Order(String id) {
        this.id = Objects.requireNonNull(id, "id");
    }

    // ---- commands ----

    public void addLine(OrderLine line) {
        Objects.requireNonNull(line, "line");
        if (status != OrderStatus.DRAFT) {
            throw new IllegalTransitionException("Cannot add line when " + status);
        }
        lines.add(line);
    }

    public void confirm(Instant now) {
        if (status != OrderStatus.DRAFT) {
            throw new IllegalTransitionException("Cannot confirm when " + status);
        }
        if (lines.isEmpty()) {
            throw new IllegalTransitionException("Order must contain at least one line before confirmation");
        }
        status = OrderStatus.CONFIRMED;
        events.add(new OrderConfirmed(id, now));
    }

    public void recordPayment(Instant now) {
        if (status == OrderStatus.CANCELLED) {
            throw new IllegalTransitionException("A cancelled order cannot be paid");
        }
        if (status != OrderStatus.CONFIRMED) {
            throw new IllegalTransitionException("Cannot pay when " + status);
        }
        status = OrderStatus.PAID;
        events.add(new PaymentRecorded(id, now));
    }

    /** Design decision (see ADR 0004): PAID and CANCELLED orders cannot be cancelled. */
    public void cancel(Instant now) {
        if (status == OrderStatus.PAID || status == OrderStatus.CANCELLED) {
            throw new IllegalTransitionException("Cannot cancel when " + status);
        }
        status = OrderStatus.CANCELLED;
        events.add(new OrderCancelled(id, now));
    }

    // ---- queries ----

    /** Derived from immutable lines, never stored. */
    public Money total() {
        return lines.stream().map(OrderLine::subtotal).reduce(Money.zero(), Money::add);
    }

    public List<DomainEvent> pullEvents() {
        List<DomainEvent> copy = List.copyOf(events);
        events.clear();
        return copy;
    }

    public List<OrderLine> lines() { return List.copyOf(lines); }
    public OrderStatus status() { return status; }
    public String id() { return id; }
}
