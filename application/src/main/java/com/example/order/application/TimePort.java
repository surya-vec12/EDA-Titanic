package com.example.order.application;

import java.time.Instant;

/** Port: time source. Keeps clock access out of the domain. */
public interface TimePort {
    Instant now();
}
