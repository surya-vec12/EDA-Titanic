package com.example.order.domain;

import static org.junit.jupiter.api.Assertions.*;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;

class OrderTest {
    private static final Instant NOW = Instant.parse("2026-01-01T10:00:00Z");

    private static OrderLine line(String product, int price, int qty) {
        return new OrderLine(product, new Money(BigDecimal.valueOf(price)), new Quantity(qty));
    }

    private static Order draftWithLine() {
        Order o = new Order("o1");
        o.addLine(line("p1", 10, 1));
        return o;
    }

    private static Order confirmed() {
        Order o = draftWithLine();
        o.confirm(NOW);
        return o;
    }

    // ---------- legal transitions ----------

    @Test
    void draftToConfirmed() {
        Order o = draftWithLine();
        o.confirm(NOW);
        assertEquals(OrderStatus.CONFIRMED, o.status());
    }

    @Test
    void confirmedToPaid() {
        Order o = confirmed();
        o.recordPayment(NOW);
        assertEquals(OrderStatus.PAID, o.status());
    }

    @Test
    void draftToCancelled() {
        Order o = draftWithLine();
        o.cancel(NOW);
        assertEquals(OrderStatus.CANCELLED, o.status());
    }

    @Test
    void confirmedToCancelled() {
        Order o = confirmed();
        o.cancel(NOW);
        assertEquals(OrderStatus.CANCELLED, o.status());
    }

    // ---------- illegal transitions ----------

    @Test
    void cannotConfirmEmptyOrder() {
        Order o = new Order("o1");
        assertThrows(IllegalTransitionException.class, () -> o.confirm(NOW));
        assertEquals(OrderStatus.DRAFT, o.status());
    }

    @Test
    void cancelledOrderCannotBePaid() {
        Order o = draftWithLine();
        o.cancel(NOW);
        assertThrows(IllegalTransitionException.class, () -> o.recordPayment(NOW));
    }

    @Test
    void draftOrderCannotBePaid() {
        Order o = draftWithLine();
        assertThrows(IllegalTransitionException.class, () -> o.recordPayment(NOW));
    }

    @Test
    void paidOrderCannotReturnToDraft() {
        Order o = confirmed();
        o.recordPayment(NOW);
        assertThrows(IllegalTransitionException.class, () -> o.confirm(NOW));
        assertThrows(IllegalTransitionException.class, () -> o.addLine(line("p2", 5, 1)));
        assertEquals(OrderStatus.PAID, o.status());
    }

    @Test
    void paidOrderCannotBeCancelled() {
        Order o = confirmed();
        o.recordPayment(NOW);
        assertThrows(IllegalTransitionException.class, () -> o.cancel(NOW));
    }

    @Test
    void cannotAddLineAfterConfirmation() {
        Order o = confirmed();
        assertThrows(IllegalTransitionException.class, () -> o.addLine(line("p2", 5, 1)));
    }

    // ---------- other rules ----------

    @Test
    void totalIsDerivedFromLines() {
        Order o = new Order("o1");
        o.addLine(line("p1", 10, 2));  // 20
        o.addLine(line("p2", 5, 3));   // 15
        assertEquals(0, new BigDecimal("35").compareTo(o.total().amount()));
    }

    @Test
    void emptyOrderTotalIsZero() {
        assertEquals(0, BigDecimal.ZERO.compareTo(new Order("o1").total().amount()));
    }

    @Test
    void eventsAreEmittedInOrderAndPulledOnce() {
        Order o = confirmed();
        o.recordPayment(NOW);

        List<DomainEvent> events = o.pullEvents();
        assertEquals(2, events.size());
        assertInstanceOf(OrderConfirmed.class, events.get(0));
        assertInstanceOf(PaymentRecorded.class, events.get(1));
        assertTrue(o.pullEvents().isEmpty());
    }

    @Test
    void cancelEmitsOrderCancelled() {
        Order o = draftWithLine();
        o.cancel(NOW);
        assertInstanceOf(OrderCancelled.class, o.pullEvents().get(0));
    }

    @Test
    void failedTransitionEmitsNoEvent() {
        Order o = new Order("o1");
        assertThrows(IllegalTransitionException.class, () -> o.confirm(NOW));
        assertTrue(o.pullEvents().isEmpty());
    }

    @Test
    void linesListIsImmutable() {
        Order o = draftWithLine();
        assertThrows(UnsupportedOperationException.class, () -> o.lines().clear());
    }
}
