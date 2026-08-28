package com.example.shop.payment;

import com.example.shop.model.Money;

/** Abstraction over an external payment provider. */
public interface PaymentGateway {

    PaymentResult charge(String customerId, Money amount);
}
