package com.example.shop.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** An order placed by a customer. Mutable aggregate root. */
public final class Order {

    private final String id;
    private final Customer customer;
    private final List<OrderLine> lines = new ArrayList<>();
    private final String currencyCode;
    private OrderStatus status = OrderStatus.NEW;
    private Money discount;

    public Order(String id, Customer customer, String currencyCode) {
        this.id = id;
        this.customer = customer;
        this.currencyCode = currencyCode;
        this.discount = Money.zero(currencyCode);
    }

    public void addLine(OrderLine line) {
        if (status != OrderStatus.NEW) {
            throw new IllegalStateException("Cannot modify a " + status + " order");
        }
        lines.add(line);
    }

    public Money subtotal() {
        Money total = Money.zero(currencyCode);
        for (OrderLine line : lines) {
            total = total.plus(line.lineTotal());
        }
        return total;
    }

    public Money total() {
        return subtotal().minus(discount);
    }

    public void applyDiscount(Money discount) {
        this.discount = discount;
    }

    public boolean hasPhysicalGoods() {
        for (OrderLine line : lines) {
            if (!line.product().isDigital()) {
                return true;
            }
        }
        return false;
    }

    public String id() {
        return id;
    }

    public Customer customer() {
        return customer;
    }

    public String currencyCode() {
        return currencyCode;
    }

    public OrderStatus status() {
        return status;
    }

    public void markStatus(OrderStatus status) {
        this.status = status;
    }

    public Money discount() {
        return discount;
    }

    public List<OrderLine> lines() {
        return Collections.unmodifiableList(lines);
    }
}
