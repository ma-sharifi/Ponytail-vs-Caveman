package com.example.shop.payment;

import com.example.shop.model.Order;

/** Coordinates charging an order through a payment gateway. */
public final class PaymentService {

    private final PaymentGateway gateway;

    public PaymentService(PaymentGateway gateway) {
        this.gateway = gateway;
    }

    public PaymentResult payFor(Order order) {
        return gateway.charge(order.customer().id(), order.total());
    }
}
