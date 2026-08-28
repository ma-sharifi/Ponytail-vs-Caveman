package com.example.shop.inventory;

import com.example.shop.model.Order;
import com.example.shop.model.OrderLine;

import java.util.HashMap;
import java.util.Map;

/** Tracks stock levels and reserves inventory for orders. */
public final class InventoryService {

    private final Map<String, StockLevel> stock = new HashMap<>();

    public void register(String sku, int quantity) {
        stock.put(sku, new StockLevel(sku, quantity));
    }

    public boolean isAvailable(String sku, int quantity) {
        StockLevel level = stock.get(sku);
        return level != null && level.canFulfill(quantity);
    }

    public void reserveForOrder(Order order) {
        for (OrderLine line : order.lines()) {
            if (line.product().isDigital()) {
                continue;
            }
            String sku = line.product().sku();
            StockLevel level = stock.get(sku);
            if (level == null) {
                throw new IllegalStateException("Unknown SKU: " + sku);
            }
            level.reserve(line.quantity());
        }
    }

    public int availableFor(String sku) {
        StockLevel level = stock.get(sku);
        return level == null ? 0 : level.available();
    }
}
