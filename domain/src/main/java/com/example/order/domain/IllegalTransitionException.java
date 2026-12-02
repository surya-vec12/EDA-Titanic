package com.example.order.domain;

public class IllegalTransitionException extends RuntimeException {
    public IllegalTransitionException(String message) { super(message); }
}
