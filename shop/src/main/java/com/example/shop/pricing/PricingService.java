package com.example.shop.pricing;

import com.example.shop.model.Money;
import com.example.shop.model.Order;

import java.util.HashMap;
import java.util.Map;

/** Resolves discount codes and applies them to orders. */
public final class PricingService {

    private final Map<String, Discount> discounts = new HashMap<>();

    public void registerDiscount(Discount discount) {
        discounts.put(discount.code().toUpperCase(), discount);
    }

    public Money applyDiscountCode(Order order, String code) {
        if (code == null || code.isBlank()) {
            return order.total();
        }
        Discount discount = discounts.get(code.toUpperCase());
        if (discount == null || !discount.appliesTo(order)) {
            return order.total();
        }
        order.applyDiscount(discount.amountFor(order));
        return order.total();
    }
}
