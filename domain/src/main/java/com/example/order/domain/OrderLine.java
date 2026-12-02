package com.example.order.domain;

import java.util.Objects;

/** Immutable line: price and quantity cannot change after creation. */
public record OrderLine(String productId, Money unitPrice, Quantity quantity) {
    public OrderLine {
        Objects.requireNonNull(productId, "productId");
        Objects.requireNonNull(unitPrice, "unitPrice");
        Objects.requireNonNull(quantity, "quantity");
        if (productId.isBlank()) {
            throw new IllegalArgumentException("productId must not be blank");
        }
    }

    public Money subtotal() { return unitPrice.times(quantity); }
}
