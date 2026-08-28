package scenario;

import scenario.minimal.ShippingCalculator.Zone;

/**
 * Proves the over-engineered, Ponytail-minimal, and Karpathy implementations of
 * the shipping calculator are behaviourally identical across a grid of inputs.
 * The optimizers cut the code, not the behaviour — this is the "100% safety
 * maintained" check.
 *
 * Compile & run: see benchmarks/verify_equivalence.sh
 */
public final class Equivalence {

    public static void main(String[] args) {
        scenario.over_engineered.ShippingCalculator over =
                new scenario.over_engineered.ShippingCalculator();
        scenario.minimal.ShippingCalculator min =
                new scenario.minimal.ShippingCalculator();
        scenario.karpathy.ShippingCalculator kar =
                new scenario.karpathy.ShippingCalculator();

        int[] weights = {0, 500, 1000, 4999, 5001, 12000};
        boolean[] loyalties = {false, true};
        int checks = 0;

        for (Zone zone : Zone.values()) {
            var overZone = scenario.over_engineered.ShippingCalculator.Zone.valueOf(zone.name());
            var karZone = scenario.karpathy.ShippingCalculator.Zone.valueOf(zone.name());
            for (int weight : weights) {
                for (boolean loyalty : loyalties) {
                    int expected = min.quoteCents(weight, zone, loyalty);
                    int overCents = over.quote(
                            scenario.over_engineered.ShippingCalculator.ShippingRequest.builder()
                                    .weightGrams(weight)
                                    .zone(overZone)
                                    .loyaltyMember(loyalty)
                                    .build())
                            .cents();
                    int karCents = kar.quoteCents(weight, karZone, loyalty);
                    if (expected != overCents || expected != karCents) {
                        throw new AssertionError(
                                "Mismatch weight=" + weight + " zone=" + zone
                                        + " loyalty=" + loyalty
                                        + " minimal=" + expected
                                        + " over=" + overCents
                                        + " karpathy=" + karCents);
                    }
                    checks++;
                }
            }
        }
        System.out.println("OK: " + checks
                + " input combinations, identical results across all 3 implementations.");
    }
}
