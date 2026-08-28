package scenario.karpathy;

/**
 * Feature: calculate the shipping cost (in cents) for an order given its
 * weight in grams, its destination zone, and whether the customer is a
 * loyalty member (loyalty members ship free above 5kg).
 *
 * The "Karpathy Guidelines" implementation. Same minimal code Ponytail would
 * arrive at (rule 2: minimum code, nothing speculative), but the discipline the
 * guidelines add is made explicit in the source rather than left implicit:
 *
 * Assumptions (rule 1 — state them, don't assume silently):
 *   - weight is in grams; a negative weight is invalid input and is rejected.
 *   - the three zones and their rates are fixed product data, not configurable.
 *   - "free above 5kg" means strictly greater than 5000g, loyalty members only.
 *   - partial kilos round up (a 1,001g parcel is charged as 2kg).
 *
 * Success criteria (rule 4 — define how we know it's right):
 *   - behaviour is identical to the over-engineered and Ponytail versions across
 *     the full input grid — see benchmarks/verify_equivalence.sh.
 *
 * Scope (rule 3 — surgical): no logging, config, or extension points were added
 * because none were requested.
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
