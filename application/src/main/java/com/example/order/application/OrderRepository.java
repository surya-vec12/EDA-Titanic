package com.example.order.application;

import com.example.order.domain.Order;
import java.util.Optional;

/** Port: persistence. Implemented by adapters (JPA, in-memory, ...). */
public interface OrderRepository {
    Optional<Order> findById(String id);
    void save(Order order);
}
