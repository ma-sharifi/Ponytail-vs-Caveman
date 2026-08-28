package com.example.shop;

import com.example.shop.inventory.InventoryService;
import com.example.shop.model.Customer;
import com.example.shop.model.Money;
import com.example.shop.model.Order;
import com.example.shop.model.OrderLine;
import com.example.shop.model.Product;
import com.example.shop.notification.NotificationService;
import com.example.shop.order.OrderRepository;
import com.example.shop.order.OrderService;
import com.example.shop.payment.InMemoryPaymentGateway;
import com.example.shop.payment.PaymentResult;
import com.example.shop.payment.PaymentService;
import com.example.shop.pricing.Discount;
import com.example.shop.pricing.PricingService;

/** Minimal wiring so the shop fixture compiles and runs end to end. */
public final class ShopApp {

    public static void main(String[] args) {
        InventoryService inventory = new InventoryService();
        inventory.register("SKU-BOOK", 10);
        inventory.register("SKU-MUG", 5);

        PricingService pricing = new PricingService();
        pricing.registerDiscount(new Discount("WELCOME10", 10, Money.zero("EUR")));

        OrderService orders = new OrderService(
                new OrderRepository(),
                inventory,
                pricing,
                new PaymentService(new InMemoryPaymentGateway()),
                new NotificationService());

        Customer customer = new Customer("C1", "Ada Lovelace", "ada@example.com", true);
        Product book = new Product("SKU-BOOK", "Clean Code", Money.of("29.99", "EUR"), false);
        Product mug = new Product("SKU-MUG", "Coffee Mug", Money.of("9.50", "EUR"), false);

        Order order = new Order("O-1001", customer, "EUR");
        order.addLine(new OrderLine(book, 1));
        order.addLine(new OrderLine(mug, 2));

        PaymentResult result = orders.checkout(order, "WELCOME10");
        System.out.println("Checkout approved: " + result.isApproved()
                + " (" + result.message() + "), total " + order.total());
    }
}
