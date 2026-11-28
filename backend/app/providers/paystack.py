"""Paystack API adapter, including Connect platform/sub-merchant endpoints."""
from __future__ import annotations
import hashlib, hmac
from dataclasses import dataclass
from typing import Any
import httpx

class ProviderConfigurationError(RuntimeError): pass
class ProviderRequestError(RuntimeError): pass

@dataclass(frozen=True)
class PaystackConfig:
    secret_key: str
    base_url: str = "https://api.paystack.co"
    timeout_seconds: float = 15.0

class PaystackAdapter:
    def __init__(self, config: PaystackConfig):
        if not config.secret_key: raise ProviderConfigurationError("Paystack secret key is not configured")
        self.config = config

    async def create_connect_account(self, *, business_name: str, email: str, currency: str,
        split_type: str, platform_share: int, own_risk: bool, require_onboarding: bool = True) -> dict[str, Any]:
        if currency != "NGN": raise ValueError("This initial Connect flow is restricted to NGN")
        if split_type not in {"percentage", "flat"}: raise ValueError("Invalid split_type")
        if platform_share < 0: raise ValueError("platform_share cannot be negative")
        payload = {"business_name": business_name, "currency": currency, "emails": [email],
            "split_type": split_type, "platform_share": platform_share,
            "own_risk": own_risk, "require_onboarding": require_onboarding}
        return await self._request("POST", "/connect/accounts", payload)

    async def initialize_transaction(self, *, email: str, amount_minor: int, currency: str,
        reference: str, callback_url: str | None = None, metadata: dict[str, Any] | None = None,
        connect_account_id: str | None = None) -> dict[str, Any]:
        if amount_minor <= 0: raise ValueError("amount_minor must be a positive integer")
        if currency != "NGN": raise ValueError("This initial adapter is restricted to NGN")
        payload = {"email": email, "amount": amount_minor, "currency": currency, "reference": reference}
        if callback_url: payload["callback_url"] = callback_url
        if metadata: payload["metadata"] = metadata
        headers = {"X-Connect-Account": connect_account_id} if connect_account_id else None
        return await self._request("POST", "/transaction/initialize", payload, headers)

    async def verify_transaction(self, reference: str) -> dict[str, Any]:
        if not reference or len(reference) > 100: raise ValueError("Invalid transaction reference")
        return await self._request("GET", f"/transaction/verify/{reference}")

    def verify_webhook_signature(self, raw_body: bytes, signature: str | None) -> bool:
        if not signature: return False
        expected = hmac.new(self.config.secret_key.encode(), raw_body, hashlib.sha512).hexdigest()
        return hmac.compare_digest(expected, signature)

    async def _request(self, method: str, path: str, payload: dict[str, Any] | None = None,
        extra_headers: dict[str, str] | None = None) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.config.secret_key}",
            "Content-Type": "application/json", "Accept": "application/json"}
        if extra_headers: headers.update(extra_headers)
        try:
            async with httpx.AsyncClient(base_url=self.config.base_url, timeout=self.config.timeout_seconds) as client:
                response = await client.request(method, path, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise ProviderRequestError("Paystack request failed") from exc
        if not isinstance(data, dict) or data.get("status") is False:
            raise ProviderRequestError("Paystack returned an unsuccessful response")
        return data
