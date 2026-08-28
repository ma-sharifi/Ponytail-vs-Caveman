package scenario.minimal;

/**
 * Feature: calculate the shipping cost (in cents) for an order given its
 * weight in grams, its destination zone, and whether the customer is a
 * loyalty member (loyalty members ship free above 5kg).
 *
 * The "ponytail" implementation: same behaviour, no ceremony. Rates live in
 * the enum next to the zone they belong to; the calculation is one method.
 */
public final class ShippingCalculator {

    public enum Zone {
        DOMESTIC(495, 100),
        EU(995, 250),
        INTERNATIONAL(1995, 500);

        final int baseCents;
        final int perKiloCents;

        Zone(int baseCents, int perKiloCents) {
            this.baseCents = baseCents;
            this.perKiloCents = perKiloCents;
        }
    }

    /** Shipping cost in cents. Loyalty members ship free above 5kg. */
    public int quoteCents(int weightGrams, Zone zone, boolean loyaltyMember) {
        if (weightGrams < 0) {
            throw new IllegalArgumentException("weight cannot be negative");
        }
        if (loyaltyMember && weightGrams > 5000) {
            return 0;
        }
        int kilos = (int) Math.ceil(weightGrams / 1000.0);
        return zone.baseCents + kilos * zone.perKiloCents;
    }
}
