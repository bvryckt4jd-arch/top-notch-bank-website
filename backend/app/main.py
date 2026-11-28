from __future__ import annotations

import hashlib
import json
import os
import secrets
import uuid
from typing import Generator

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.database import get_db, get_session_factory
from app.models import Merchant, PaymentIntent, WebhookEvent
from app.schemas import MerchantCreate, PaymentIntentCreate
from app.provider_registry import get_paystack_adapter
from app.providers.paystack import ProviderRequestError


class Settings(BaseSettings):
    app_env: str = "prelicensing"
    payment_execution_enabled: bool = False
    paystack_adapter_approved: bool = False
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
app = FastAPI(
    title="TOP NOTCH PAY API",
    version="0.2.0",
    description="Merchant-processing foundation. Live payments remain disabled until all regulatory and provider approvals are recorded.",
)


def require_admin(x_admin_key: str | None = Header(default=None)):
    expected = os.getenv("ADMIN_API_KEY", "")
    if not expected or not x_admin_key or not secrets.compare_digest(x_admin_key, expected):
        raise HTTPException(status_code=401, detail="Admin authentication failed.")


def require_merchant(x_merchant_key: str | None = Header(default=None), db: Session = Depends(get_db)) -> Merchant:
    if not x_merchant_key:
        raise HTTPException(status_code=401, detail="X-Merchant-Key header is required.")
    digest = hashlib.sha256(x_merchant_key.encode("utf-8")).hexdigest()
    merchant = db.scalar(select(Merchant).where(Merchant.api_key_hash == digest))
    if not merchant or merchant.status != "active":
        raise HTTPException(status_code=403, detail="Merchant is not active.")
    return merchant


@app.get("/health")
def health():
    return {"status": "ok", "service": "top-notch-pay-api", "mode": "prelicensing"}


@app.get("/ready")
def readiness():
    database_configured = bool(os.getenv("DATABASE_URL"))
    return {
        "status": "prelicensing_ready" if database_configured else "database_not_configured",
        "environment": settings.app_env,
        "database_configured": database_configured,
        "payment_execution_enabled": settings.payment_execution_enabled,
        "paystack_adapter_approved": settings.paystack_adapter_approved,
        "live_processing": False,
        "reason": "Live processing remains blocked until CBN authorisation, Paystack written platform approval, production credentials, settlement/funds-flow approval, security testing and operational sign-off.",
    }


@app.post("/admin/merchants", dependencies=[Depends(require_admin)])
def create_merchant(payload: MerchantCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(Merchant).where(Merchant.email == payload.email))
    if existing:
        raise HTTPException(status_code=409, detail="A merchant with this email already exists.")
    raw_key = "tnp_live_" + secrets.token_urlsafe(32)
    merchant = Merchant(
        legal_name=payload.legal_name,
        display_name=payload.display_name,
        email=str(payload.email),
        status="pending_review",
        api_key_hash=hashlib.sha256(raw_key.encode("utf-8")).hexdigest(),
    )
    db.add(merchant)
    db.commit()
    db.refresh(merchant)
    # The plaintext API key is returned exactly once and is never stored.
    return {"merchant_id": merchant.id, "status": merchant.status, "api_key": raw_key}


@app.post("/admin/merchants/{merchant_id}/activate", dependencies=[Depends(require_admin)])
def activate_merchant(merchant_id: str, db: Session = Depends(get_db)):
    merchant = db.get(Merchant, merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found.")
    merchant.status = "active"
    db.commit()
    return {"merchant_id": merchant.id, "status": merchant.status}


@app.post("/v1/payment-intents")
async def create_payment_intent(
    payload: PaymentIntentCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128),
    merchant: Merchant = Depends(require_merchant),
    db: Session = Depends(get_db),
):
    existing = db.scalar(select(PaymentIntent).where(
        PaymentIntent.merchant_id == merchant.id,
        PaymentIntent.idempotency_key == idempotency_key,
    ))
    if existing:
        return {
            "id": existing.id,
            "status": existing.status,
            "amount_minor": existing.amount_minor,
            "currency": existing.currency,
            "checkout_url": existing.checkout_url,
            "replayed": True,
        }

    intent = PaymentIntent(
        merchant_id=merchant.id,
        idempotency_key=idempotency_key,
        amount_minor=payload.amount_minor,
        currency=payload.currency,
        customer_email=str(payload.customer_email),
        status="created",
        provider="paystack",
    )
    db.add(intent)
    try:
        db.commit()
        db.refresh(intent)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Idempotency conflict. Retry with the original key.")

    # A durable intent can be created during pre-licensing, but no checkout
    # session is opened unless both independent launch switches are enabled.
    if not settings.payment_execution_enabled or not settings.paystack_adapter_approved:
        return {
            "id": intent.id,
            "status": "created_preapproval",
            "amount_minor": intent.amount_minor,
            "currency": intent.currency,
            "checkout_url": None,
            "live_processing": False,
            "message": "Intent recorded. Paystack checkout is disabled pending written platform and regulatory approvals.",
        }

    try:
        adapter = get_paystack_adapter()
        reference = "tnp_" + uuid.uuid4().hex
        result = await adapter.initialize_transaction(
            email=intent.customer_email,
            amount_minor=intent.amount_minor,
            currency=intent.currency,
            reference=reference,
            metadata={"top_notch_pay_intent_id": intent.id, "merchant_id": merchant.id},
        )
        data = result.get("data") or {}
        intent.provider_reference = reference
        intent.checkout_url = data.get("authorization_url")
        intent.status = "checkout_initialized"
        db.commit()
        return {"id": intent.id, "status": intent.status, "checkout_url": intent.checkout_url, "reference": reference}
    except (RuntimeError, ProviderRequestError, ValueError):
        db.rollback()
        raise HTTPException(status_code=503, detail="Paystack checkout could not be initialized. No payment has been confirmed.")


@app.get("/v1/payment-intents/{intent_id}")
def get_payment_intent(intent_id: str, merchant: Merchant = Depends(require_merchant), db: Session = Depends(get_db)):
    intent = db.scalar(select(PaymentIntent).where(
        PaymentIntent.id == intent_id,
        PaymentIntent.merchant_id == merchant.id,
    ))
    if not intent:
        raise HTTPException(status_code=404, detail="Payment intent not found.")
    return {
        "id": intent.id,
        "status": intent.status,
        "amount_minor": intent.amount_minor,
        "currency": intent.currency,
        "provider": intent.provider,
        "provider_reference": intent.provider_reference,
        "checkout_url": intent.checkout_url,
    }


@app.post("/webhooks/paystack")
async def paystack_webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()
    signature = request.headers.get("x-paystack-signature")
    try:
        adapter = get_paystack_adapter()
    except RuntimeError:
        raise HTTPException(status_code=503, detail="Paystack webhook verification is not configured.")
    if not adapter.verify_webhook_signature(raw_body, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature.")
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload.")
    event_type = str(payload.get("event", "unknown"))[:100]
    # Paystack does not provide a universal event UUID; hash the exact signed
    # body for safe retry deduplication.
    event_id = hashlib.sha256(raw_body).hexdigest()
    event = WebhookEvent(
        provider="paystack",
        event_id=event_id,
        event_type=event_type,
        payload_json=raw_body.decode("utf-8"),
        processing_status="received",
    )
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return {"received": True, "duplicate": True}
    # A worker must verify the transaction with Paystack before changing any
    # payment status or writing ledger entries. Webhook receipt is not payment.
    return {"received": True, "duplicate": False, "processing_status": "received"}


@app.get("/admin/processing-status", dependencies=[Depends(require_admin)])
def processing_status(db: Session = Depends(get_db)):
    return {
        "merchants_total": db.query(Merchant).count(),
        "merchants_pending_review": db.query(Merchant).filter(Merchant.status == "pending_review").count(),
        "payment_intents_total": db.query(PaymentIntent).count(),
        "webhook_events_received": db.query(WebhookEvent).count(),
        "live_processing_enabled": False,
        "note": "Payment state transitions and ledger posting remain blocked pending the verified-payment worker and approvals.",
    }
