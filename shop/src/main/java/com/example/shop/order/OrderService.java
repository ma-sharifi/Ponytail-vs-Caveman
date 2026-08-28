package com.example.shop.order;

import com.example.shop.inventory.InventoryService;
import com.example.shop.model.Order;
import com.example.shop.model.OrderStatus;
import com.example.shop.notification.NotificationService;
import com.example.shop.payment.PaymentResult;
import com.example.shop.payment.PaymentService;
import com.example.shop.pricing.PricingService;

/** Orchestrates the checkout flow for an order. */
public final class OrderService {

    private final OrderRepository repository;
    private final InventoryService inventory;
    private final PricingService pricing;
    private final PaymentService payment;
    private final NotificationService notifications;

    public OrderService(OrderRepository repository,
                        InventoryService inventory,
                        PricingService pricing,
                        PaymentService payment,
                        NotificationService notifications) {
        this.repository = repository;
        this.inventory = inventory;
        this.pricing = pricing;
        this.payment = payment;
        this.notifications = notifications;
    }

    public PaymentResult checkout(Order order, String discountCode) {
        pricing.applyDiscountCode(order, discountCode);
        inventory.reserveForOrder(order);

        PaymentResult result = payment.payFor(order);
        if (!result.isApproved()) {
            order.markStatus(OrderStatus.CANCELLED);
            repository.save(order);
            notifications.orderCancelled(order);
            return result;
        }

        order.markStatus(OrderStatus.PAID);
        repository.save(order);
        notifications.orderConfirmed(order);
        return result;
    }
}
