import hashlib
import hmac

from app.providers.paystack import PaystackAdapter, PaystackConfig


def test_paystack_signature_accepts_valid_signature():
    secret = "local-test-secret"
    body = b'{"event":"charge.success","data":{"reference":"ref_123"}}'
    signature = hmac.new(secret.encode(), body, hashlib.sha512).hexdigest()
    adapter = PaystackAdapter(PaystackConfig(secret_key=secret))
    assert adapter.verify_webhook_signature(body, signature)


def test_paystack_signature_rejects_invalid_signature():
    adapter = PaystackAdapter(PaystackConfig(secret_key="local-test-secret"))
    assert not adapter.verify_webhook_signature(b'{"event":"charge.success"}', "bad")
    assert not adapter.verify_webhook_signature(b'{"event":"charge.success"}', None)
