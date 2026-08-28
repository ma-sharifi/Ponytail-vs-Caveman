package com.example.shop.model;

import java.util.Objects;

/** A registered customer. */
public final class Customer {

    private final String id;
    private final String name;
    private final String email;
    private final boolean loyaltyMember;

    public Customer(String id, String name, String email, boolean loyaltyMember) {
        this.id = Objects.requireNonNull(id, "id");
        this.name = Objects.requireNonNull(name, "name");
        this.email = Objects.requireNonNull(email, "email");
        this.loyaltyMember = loyaltyMember;
    }

    public String id() {
        return id;
    }

    public String name() {
        return name;
    }

    public String email() {
        return email;
    }

    public boolean isLoyaltyMember() {
        return loyaltyMember;
    }
}
