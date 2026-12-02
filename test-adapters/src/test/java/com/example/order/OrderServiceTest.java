package com.example.order;

import static org.junit.jupiter.api.Assertions.*;

import com.example.order.application.OrderNotFoundException;
import com.example.order.application.OrderService;
import com.example.order.domain.*;
import com.example.order.testadapters.*;
import java.math.BigDecimal;
import java.time.Instant;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class OrderServiceTest {
    private static final Instant NOW = Instant.parse("2026-01-01T10:00:00Z");

    private InMemoryOrderRepository repo;
    private RecordingNotifier notifier;
    private OrderService service;

    @BeforeEach
    void setUp() {
        repo = new InMemoryOrderRepository();
        notifier = new RecordingNotifier();
        service = new OrderService(repo, notifier, new FixedTime(NOW));
    }

    private void saveDraftWithLine(String id) {
        Order o = new Order(id);
        o.addLine(new OrderLine("p1", new Money(BigDecimal.TEN), new Quantity(2)));
        repo.save(o);
    }

    @Test
    void confirmPersistsStatusAndPublishesEvent() {
        saveDraftWithLine("o1");

        service.confirm("o1");

        assertEquals(OrderStatus.CONFIRMED, repo.findById("o1").orElseThrow().status());
        assertEquals(1, notifier.published.size());
        assertEquals(new OrderConfirmed("o1", NOW), notifier.published.get(0));
    }

    @Test
    void fullHappyPathPublishesConfirmedThenPayment() {
        saveDraftWithLine("o1");

        service.confirm("o1");
        service.recordPayment("o1");

        assertEquals(OrderStatus.PAID, repo.findById("o1").orElseThrow().status());
        assertEquals(2, notifier.published.size());
        assertInstanceOf(PaymentRecorded.class, notifier.published.get(1));
    }

    @Test
    void payingCancelledOrderFailsAndPublishesNothingNew() {
        saveDraftWithLine("o1");
        service.cancel("o1");
        int before = notifier.published.size();

        assertThrows(IllegalTransitionException.class, () -> service.recordPayment("o1"));

        assertEquals(before, notifier.published.size());
        assertEquals(OrderStatus.CANCELLED, repo.findById("o1").orElseThrow().status());
    }

    @Test
    void unknownOrderThrowsNotFound() {
        assertThrows(OrderNotFoundException.class, () -> service.confirm("missing"));
    }
}
