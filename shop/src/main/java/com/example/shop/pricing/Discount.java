package com.example.shop.pricing;

import com.example.shop.model.Money;
import com.example.shop.model.Order;

/** A discount that can be applied to an order. */
public final class Discount {

    private final String code;
    private final int percent;
    private final Money minimumSubtotal;

    public Discount(String code, int percent, Money minimumSubtotal) {
        if (percent < 0 || percent > 100) {
            throw new IllegalArgumentException("percent must be between 0 and 100");
        }
        this.code = code;
        this.percent = percent;
        this.minimumSubtotal = minimumSubtotal;
    }

    public String code() {
        return code;
    }

    public boolean appliesTo(Order order) {
        return !order.subtotal().isGreaterThan(minimumSubtotal)
                ? order.subtotal().equals(minimumSubtotal)
                : true;
    }

    public Money amountFor(Order order) {
        return order.subtotal().percentage(percent);
    }
}
