package com.example.order.application;

import com.example.order.domain.DomainEvent;

/** Port: notifications / event publishing. */
public interface NotificationPort {
    void publish(DomainEvent event);
}
