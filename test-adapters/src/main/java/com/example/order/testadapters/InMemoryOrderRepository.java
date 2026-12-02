package com.example.order.testadapters;

import com.example.order.application.OrderRepository;
import com.example.order.domain.Order;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

public class InMemoryOrderRepository implements OrderRepository {
    private final Map<String, Order> store = new HashMap<>();

    @Override
    public Optional<Order> findById(String id) { return Optional.ofNullable(store.get(id)); }

    @Override
    public void save(Order order) { store.put(order.id(), order); }
}
