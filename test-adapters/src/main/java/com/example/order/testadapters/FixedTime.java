package com.example.order.testadapters;

import com.example.order.application.TimePort;
import java.time.Instant;

public class FixedTime implements TimePort {
    private final Instant fixed;

    public FixedTime(Instant fixed) { this.fixed = fixed; }

    @Override
    public Instant now() { return fixed; }
}
