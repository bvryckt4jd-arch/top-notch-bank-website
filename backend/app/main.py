from __future__ import annotations
import hashlib, json, os, secrets, uuid
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from pydantic_settings import BaseSettings, SettingsConfigDict
from app.database import get_db
from app.models import Merchant, PaymentIntent, WebhookEvent
from app.schemas import MerchantCreate, PaymentIntentCreate, ConnectAccountRequest
from app.provider_registry import get_paystack_adapter
from app.providers.paystack import ProviderRequestError

class Settings(BaseSettings):
    app_env: str = "prelicensing"
    payment_execution_enabled: bool = False
    paystack_adapter_approved: bool = False
    paystack_connect_approved: bool = False
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
app = FastAPI(title="TOP NOTCH PAY API", version="0.3.0",
    description="Paystack Connect platform foundation. Live payment execution remains disabled pending approvals.")

def require_admin(x_admin_key: str | None = Header(default=None)):
    expected = os.getenv("ADMIN_API_KEY", "")
    if not expected or not x_admin_key or not secrets.compare_digest(x_admin_key, expected):
        raise HTTPException(status_code=401, detail="Admin authentication failed.")

def require_merchant(x_merchant_key: str | None = Header(default=None), db: Session = Depends(get_db)) -> Merchant:
    if not x_merchant_key:
        raise HTTPException(status_code=401, detail="X-Merchant-Key header is required.")
    digest = hashlib.sha256(x_merchant_key.encode()).hexdigest()
    merchant = db.scalar(select(Merchant).where(Merchant.api_key_hash == digest))
    if not merchant or merchant.status != "active":
        raise HTTPException(status_code=403, detail="Merchant is not active.")
    return merchant

@app.get("/health")
def health():
    return {"status": "ok", "service": "top-notch-pay-api", "mode": "prelicensing"}

@app.get("/ready")
def readiness():
    db_configured = bool(os.getenv("DATABASE_URL"))
    return {"status": "prelicensing_ready" if db_configured else "database_not_configured",
        "environment": settings.app_env, "database_configured": db_configured,
        "payment_execution_enabled": settings.payment_execution_enabled,
        "paystack_adapter_approved": settings.paystack_adapter_approved,
        "paystack_connect_approved": settings.paystack_connect_approved,
        "live_processing": False,
        "reason": "Live processing is blocked pending CBN authorisation, Paystack Connect/platform approval, production credentials, funds-flow and settlement approval, security testing and operational sign-off."}

@app.post("/admin/merchants", dependencies=[Depends(require_admin)])
def create_merchant(payload: MerchantCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Merchant).where(Merchant.email == str(payload.email))):
        raise HTTPException(status_code=409, detail="A merchant with this email already exists.")
    raw_key = "tnp_live_" + secrets.token_urlsafe(32)
    merchant = Merchant(legal_name=payload.legal_name, display_name=payload.display_name,
        email=str(payload.email), status="pending_review",
        api_key_hash=hashlib.sha256(raw_key.encode()).hexdigest())
    db.add(merchant); db.commit(); db.refresh(merchant)
    return {"merchant_id": merchant.id, "status": merchant.status, "api_key": raw_key}

@app.post("/admin/merchants/{merchant_id}/activate", dependencies=[Depends(require_admin)])
def activate_merchant(merchant_id: str, db: Session = Depends(get_db)):
    merchant = db.get(Merchant, merchant_id)
    if not merchant: raise HTTPException(status_code=404, detail="Merchant not found.")
    merchant.status = "active"; db.commit()
    return {"merchant_id": merchant.id, "status": merchant.status}

@app.post("/admin/merchants/{merchant_id}/paystack-connect", dependencies=[Depends(require_admin)])
async def create_connect_submerchant(merchant_id: str, payload: ConnectAccountRequest, db: Session = Depends(get_db)):
    if not settings.paystack_adapter_approved or not settings.paystack_connect_approved:
        raise HTTPException(status_code=423, detail="Paystack Connect account creation is locked pending written provider approval.")
    merchant = db.get(Merchant, merchant_id)
    if not merchant: raise HTTPException(status_code=404, detail="Merchant not found.")
    if merchant.status != "active": raise HTTPException(status_code=409, detail="Complete merchant KYB review before Connect onboarding.")
    if merchant.paystack_connect_account_id: raise HTTPException(status_code=409, detail="Connect account already exists.")
    try:
        adapter = get_paystack_adapter()
        result = await adapter.create_connect_account(business_name=merchant.legal_name,
            email=merchant.email, currency="NGN", split_type=payload.split_type,
            platform_share=payload.platform_share, own_risk=payload.own_risk, require_onboarding=True)
        data = result.get("data") or {}
        account_id = data.get("account_id")
        if not account_id: raise ProviderRequestError("Paystack response did not include account_id")
        merchant.paystack_connect_account_id = account_id
        merchant.paystack_connect_setup_link = data.get("setup_link")
        merchant.paystack_connect_status = str(data.get("status", "created"))
        db.commit()
        return {"merchant_id": merchant.id, "connect_account_id": account_id,
            "connect_status": merchant.paystack_connect_status, "setup_link": merchant.paystack_connect_setup_link}
    except (RuntimeError, ProviderRequestError, ValueError):
        db.rollback()
        raise HTTPException(status_code=503, detail="Paystack Connect onboarding request failed.")

@app.post("/v1/payment-intents")
async def create_payment_intent(payload: PaymentIntentCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128),
    merchant: Merchant = Depends(require_merchant), db: Session = Depends(get_db)):
    existing = db.scalar(select(PaymentIntent).where(
        PaymentIntent.merchant_id == merchant.id, PaymentIntent.idempotency_key == idempotency_key))
    if existing:
        return {"id": existing.id, "status": existing.status, "amount_minor": existing.amount_minor,
            "currency": existing.currency, "checkout_url": existing.checkout_url, "replayed": True}
    intent = PaymentIntent(merchant_id=merchant.id, idempotency_key=idempotency_key,
        amount_minor=payload.amount_minor, currency=payload.currency,
        customer_email=str(payload.customer_email), status="created", provider="paystack")
    db.add(intent)
    try:
        db.commit(); db.refresh(intent)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Idempotency conflict. Retry with the original key.")
    if not settings.payment_execution_enabled or not settings.paystack_adapter_approved or not settings.paystack_connect_approved:
        return {"id": intent.id, "status": "created_preapproval", "amount_minor": intent.amount_minor,
            "currency": intent.currency, "checkout_url": None, "live_processing": False,
            "message": "Intent recorded only. Provider checkout remains disabled pending approvals."}
    if not merchant.paystack_connect_account_id:
        raise HTTPException(status_code=409, detail="Merchant has no approved Paystack Connect account.")
    try:
        adapter = get_paystack_adapter()
        reference = "tnp_" + uuid.uuid4().hex
        result = await adapter.initialize_transaction(email=intent.customer_email,
            amount_minor=intent.amount_minor, currency=intent.currency, reference=reference,
            connect_account_id=merchant.paystack_connect_account_id,
            metadata={"top_notch_pay_intent_id": intent.id, "merchant_id": merchant.id})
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
    intent = db.scalar(select(PaymentIntent).where(PaymentIntent.id == intent_id, PaymentIntent.merchant_id == merchant.id))
    if not intent: raise HTTPException(status_code=404, detail="Payment intent not found.")
    return {"id": intent.id, "status": intent.status, "amount_minor": intent.amount_minor,
        "currency": intent.currency, "provider": intent.provider,
        "provider_reference": intent.provider_reference, "checkout_url": intent.checkout_url}

@app.post("/webhooks/paystack")
async def paystack_webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()
    try: adapter = get_paystack_adapter()
    except RuntimeError: raise HTTPException(status_code=503, detail="Paystack webhook verification is not configured.")
    if not adapter.verify_webhook_signature(raw_body, request.headers.get("x-paystack-signature")):
        raise HTTPException(status_code=401, detail="Invalid webhook signature.")
    try: payload = json.loads(raw_body)
    except json.JSONDecodeError: raise HTTPException(status_code=400, detail="Invalid JSON payload.")
    event = WebhookEvent(provider="paystack", event_id=hashlib.sha256(raw_body).hexdigest(),
        event_type=str(payload.get("event", "unknown"))[:100], payload_json=raw_body.decode(),
        processing_status="received")
    db.add(event)
    try: db.commit()
    except IntegrityError:
        db.rollback(); return {"received": True, "duplicate": True}
    return {"received": True, "duplicate": False, "processing_status": "received"}

@app.get("/admin/processing-status", dependencies=[Depends(require_admin)])
def processing_status(db: Session = Depends(get_db)):
    return {"merchants_total": db.query(Merchant).count(),
        "merchants_pending_review": db.query(Merchant).filter(Merchant.status == "pending_review").count(),
        "merchants_with_connect": db.query(Merchant).filter(Merchant.paystack_connect_account_id.is_not(None)).count(),
        "payment_intents_total": db.query(PaymentIntent).count(),
        "webhook_events_received": db.query(WebhookEvent).count(),
        "live_processing_enabled": False,
        "note": "Webhook verification/worker, payment status transitions and balanced ledger posting remain pending."}
