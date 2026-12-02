package com.example.order.domain;

/** Positive whole number. Using int makes fractions impossible by type. */
public record Quantity(int value) {
    public Quantity {
        if (value <= 0) {
            throw new IllegalArgumentException("Quantity must be a positive whole number, got " + value);
        }
    }
}
