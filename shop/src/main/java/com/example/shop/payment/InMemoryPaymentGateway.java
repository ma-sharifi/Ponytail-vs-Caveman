package com.example.shop.payment;

import com.example.shop.model.Money;

import java.util.UUID;

/** A fake gateway used for local development and tests. */
public final class InMemoryPaymentGateway implements PaymentGateway {

    @Override
    public PaymentResult charge(String customerId, Money amount) {
        if (amount.isNegative()) {
            return PaymentResult.declined("amount cannot be negative");
        }
        return PaymentResult.approved("ref-" + UUID.randomUUID());
    }
}
