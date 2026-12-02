package com.example.order.testadapters;

import com.example.order.application.NotificationPort;
import com.example.order.domain.DomainEvent;
import java.util.ArrayList;
import java.util.List;

public class RecordingNotifier implements NotificationPort {
    public final List<DomainEvent> published = new ArrayList<>();

    @Override
    public void publish(DomainEvent event) { published.add(event); }
}
