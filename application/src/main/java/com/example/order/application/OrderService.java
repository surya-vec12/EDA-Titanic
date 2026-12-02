package com.example.order.application;

import com.example.order.domain.Order;

/** Use cases. Pattern: load -> call aggregate -> save -> publish events. */
public class OrderService {
    private final OrderRepository repository;
    private final NotificationPort notifier;
    private final TimePort time;

    public OrderService(OrderRepository repository, NotificationPort notifier, TimePort time) {
        this.repository = repository;
        this.notifier = notifier;
        this.time = time;
    }

    public void confirm(String orderId) {
        Order order = load(orderId);
        order.confirm(time.now());
        saveAndPublish(order);
    }

    public void recordPayment(String orderId) {
        Order order = load(orderId);
        order.recordPayment(time.now());
        saveAndPublish(order);
    }

    public void cancel(String orderId) {
        Order order = load(orderId);
        order.cancel(time.now());
        saveAndPublish(order);
    }

    private Order load(String orderId) {
        return repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    private void saveAndPublish(Order order) {
        repository.save(order);
        order.pullEvents().forEach(notifier::publish);
    }
}
