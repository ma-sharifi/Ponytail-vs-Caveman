package com.example.shop.model;

import java.util.Objects;

/** A sellable product in the catalog. */
public final class Product {

    private final String sku;
    private final String name;
    private final Money unitPrice;
    private final boolean digital;

    public Product(String sku, String name, Money unitPrice, boolean digital) {
        this.sku = Objects.requireNonNull(sku, "sku");
        this.name = Objects.requireNonNull(name, "name");
        this.unitPrice = Objects.requireNonNull(unitPrice, "unitPrice");
        this.digital = digital;
    }

    public String sku() {
        return sku;
    }

    public String name() {
        return name;
    }

    public Money unitPrice() {
        return unitPrice;
    }

    public boolean isDigital() {
        return digital;
    }

    @Override
    public String toString() {
        return name + " (" + sku + ")";
    }
}
