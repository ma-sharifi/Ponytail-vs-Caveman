package scenario.over_engineered;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Feature: calculate the shipping cost (in cents) for an order given its
 * weight in grams, its destination zone, and whether the customer is a
 * loyalty member (loyalty members ship free above 5kg).
 *
 * This is the "over-engineered" implementation an eager agent might produce:
 * strategy pattern, a factory, a builder, an enum registry, a result wrapper,
 * defensive config objects, and a rules engine — for what is ultimately a
 * three-line calculation.
 */
public final class ShippingCalculator {

    // --- Zones -------------------------------------------------------------

    public enum Zone {
        DOMESTIC,
        EU,
        INTERNATIONAL
    }

    // --- Strategy contract -------------------------------------------------

    public interface ShippingStrategy {
        int baseCents();

        int perKiloCents();

        boolean supports(Zone zone);
    }

    // --- Concrete strategies ----------------------------------------------

    public static final class DomesticStrategy implements ShippingStrategy {
        @Override
        public int baseCents() {
            return 495;
        }

        @Override
        public int perKiloCents() {
            return 100;
        }

        @Override
        public boolean supports(Zone zone) {
            return zone == Zone.DOMESTIC;
        }
    }

    public static final class EuStrategy implements ShippingStrategy {
        @Override
        public int baseCents() {
            return 995;
        }

        @Override
        public int perKiloCents() {
            return 250;
        }

        @Override
        public boolean supports(Zone zone) {
            return zone == Zone.EU;
        }
    }

    public static final class InternationalStrategy implements ShippingStrategy {
        @Override
        public int baseCents() {
            return 1995;
        }

        @Override
        public int perKiloCents() {
            return 500;
        }

        @Override
        public boolean supports(Zone zone) {
            return zone == Zone.INTERNATIONAL;
        }
    }

    // --- Strategy factory --------------------------------------------------

    public static final class ShippingStrategyFactory {
        private final List<ShippingStrategy> strategies = new ArrayList<>();

        public ShippingStrategyFactory() {
            strategies.add(new DomesticStrategy());
            strategies.add(new EuStrategy());
            strategies.add(new InternationalStrategy());
        }

        public ShippingStrategy forZone(Zone zone) {
            for (ShippingStrategy strategy : strategies) {
                if (strategy.supports(zone)) {
                    return strategy;
                }
            }
            throw new IllegalStateException("No strategy for zone " + zone);
        }
    }

    // --- Request object + builder -----------------------------------------

    public static final class ShippingRequest {
        private final int weightGrams;
        private final Zone zone;
        private final boolean loyaltyMember;

        private ShippingRequest(Builder builder) {
            this.weightGrams = builder.weightGrams;
            this.zone = builder.zone;
            this.loyaltyMember = builder.loyaltyMember;
        }

        public static Builder builder() {
            return new Builder();
        }

        public static final class Builder {
            private int weightGrams;
            private Zone zone = Zone.DOMESTIC;
            private boolean loyaltyMember;

            public Builder weightGrams(int weightGrams) {
                this.weightGrams = weightGrams;
                return this;
            }

            public Builder zone(Zone zone) {
                this.zone = zone;
                return this;
            }

            public Builder loyaltyMember(boolean loyaltyMember) {
                this.loyaltyMember = loyaltyMember;
                return this;
            }

            public ShippingRequest build() {
                if (weightGrams < 0) {
                    throw new IllegalArgumentException("weight cannot be negative");
                }
                return new ShippingRequest(this);
            }
        }
    }

    // --- Result wrapper ----------------------------------------------------

    public static final class ShippingQuote {
        private final int cents;
        private final boolean free;
        private final Map<String, Object> metadata;

        public ShippingQuote(int cents, boolean free, Map<String, Object> metadata) {
            this.cents = cents;
            this.free = free;
            this.metadata = Collections.unmodifiableMap(new HashMap<>(metadata));
        }

        public int cents() {
            return cents;
        }

        public boolean isFree() {
            return free;
        }

        public Optional<Object> metadata(String key) {
            return Optional.ofNullable(metadata.get(key));
        }
    }

    // --- The actual calculation, buried under the machinery ---------------

    private final ShippingStrategyFactory factory;

    public ShippingCalculator() {
        this.factory = new ShippingStrategyFactory();
    }

    public ShippingQuote quote(ShippingRequest request) {
        Map<String, Object> metadata = new HashMap<>();
        metadata.put("zone", request.zone);
        metadata.put("weightGrams", request.weightGrams);

        boolean loyaltyFree = request.loyaltyMember && request.weightGrams > 5000;
        if (loyaltyFree) {
            metadata.put("reason", "loyalty-free-over-5kg");
            return new ShippingQuote(0, true, metadata);
        }

        ShippingStrategy strategy = factory.forZone(request.zone);
        int kilos = (int) Math.ceil(request.weightGrams / 1000.0);
        int cents = strategy.baseCents() + kilos * strategy.perKiloCents();
        metadata.put("strategy", strategy.getClass().getSimpleName());
        return new ShippingQuote(cents, false, metadata);
    }
}
