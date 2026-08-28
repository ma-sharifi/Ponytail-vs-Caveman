package com.example.shop.payment;

/** Outcome of a payment attempt. */
public final class PaymentResult {

    private final boolean approved;
    private final String reference;
    private final String message;

    private PaymentResult(boolean approved, String reference, String message) {
        this.approved = approved;
        this.reference = reference;
        this.message = message;
    }

    public static PaymentResult approved(String reference) {
        return new PaymentResult(true, reference, "approved");
    }

    public static PaymentResult declined(String message) {
        return new PaymentResult(false, null, message);
    }

    public boolean isApproved() {
        return approved;
    }

    public String reference() {
        return reference;
    }

    public String message() {
        return message;
    }
}
