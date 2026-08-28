package com.example.shop.inventory;

/** Available stock for a SKU. */
public final class StockLevel {

    private final String sku;
    private int available;

    public StockLevel(String sku, int available) {
        this.sku = sku;
        this.available = available;
    }

    public String sku() {
        return sku;
    }

    public int available() {
        return available;
    }

    public boolean canFulfill(int quantity) {
        return available >= quantity;
    }

    public void reserve(int quantity) {
        if (!canFulfill(quantity)) {
            throw new IllegalStateException("Insufficient stock for " + sku);
        }
        available -= quantity;
    }

    public void restock(int quantity) {
        available += quantity;
    }
}
