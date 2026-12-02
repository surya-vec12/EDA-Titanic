package com.example.order.domain;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class QuantityTest {
    @Test
    void positiveQuantityIsAccepted() {
        assertEquals(3, new Quantity(3).value());
    }

    @Test
    void zeroIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> new Quantity(0));
    }

    @Test
    void negativeIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> new Quantity(-1));
    }
}
