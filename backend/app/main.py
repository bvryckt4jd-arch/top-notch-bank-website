from fastapi import FastAPI, HTTPException
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    payment_execution_enabled: bool = False

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

app = FastAPI(
    title="TOP NOTCH PAY API",
    version="0.1.0",
    description=(
        "Pre-licensing payment API scaffold. Live payment execution remains "
        "disabled until regulatory and partner launch gates are satisfied."
    ),
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "top-notch-pay-api"}


@app.get("/ready")
def readiness():
    return {
        "status": "not_ready_for_live_payments",
        "environment": settings.app_env,
        "payment_execution_enabled": settings.payment_execution_enabled,
        "reason": (
            "Live payment execution is disabled pending CBN authorisation, "
            "provider/acquirer agreement, production credentials, settlement "
            "approval, security review and operational sign-off."
        ),
    }


@app.post("/v1/payment-intents")
def create_payment_intent():
    if not settings.payment_execution_enabled:
        raise HTTPException(
            status_code=503,
            detail="Live payment execution is not enabled for this pre-licensing build.",
        )
    # Intentionally fail closed until merchant authentication, idempotency,
    # ledger posting, provider adapter, webhook verification and reconciliation
    # are implemented and independently tested.
    raise HTTPException(
        status_code=501,
        detail="Payment-intent processing is not yet implemented.",
    )
