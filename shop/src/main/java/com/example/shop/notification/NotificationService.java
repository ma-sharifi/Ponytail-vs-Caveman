package com.example.shop.notification;

import com.example.shop.model.Customer;
import com.example.shop.model.Order;

/** Sends order-related notifications to customers. */
public final class NotificationService {

    public void orderConfirmed(Order order) {
        Customer customer = order.customer();
        System.out.println("Email to " + customer.email()
                + ": order " + order.id() + " confirmed, total " + order.total());
    }

    public void orderCancelled(Order order) {
        Customer customer = order.customer();
        System.out.println("Email to " + customer.email()
                + ": order " + order.id() + " was cancelled");
    }
}
