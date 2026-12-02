package com.example.order.domain;

import java.math.BigDecimal;
import java.util.Objects;

public record Money(BigDecimal amount) {
    public Money {
        Objects.requireNonNull(amount, "amount");
        if (amount.signum() < 0) {
            throw new IllegalArgumentException("Money cannot be negative");
        }
    }

    public static Money zero() { return new Money(BigDecimal.ZERO); }

    public Money add(Money other) { return new Money(amount.add(other.amount)); }

    public Money times(Quantity q) {
        return new Money(amount.multiply(BigDecimal.valueOf(q.value())));
    }
}
