"""Fail-closed provider configuration for TOP NOTCH PAY."""
from __future__ import annotations

import os

from app.providers.paystack import PaystackAdapter, PaystackConfig


def get_paystack_adapter() -> PaystackAdapter:
    # This feature flag is intentionally separate from the global payment
    # execution flag. A valid key alone must never activate payment collection.
    if os.getenv("PAYSTACK_ADAPTER_APPROVED", "false").lower() != "true":
        raise RuntimeError("Paystack adapter has not been approved for this deployment")
    secret = os.getenv("PAYSTACK_SECRET_KEY", "")
    if not secret:
        raise RuntimeError("Paystack secret key is not configured")
    return PaystackAdapter(PaystackConfig(secret_key=secret))
