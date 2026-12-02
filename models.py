"""The shared 13-field contract for historical and live demo transactions."""

from datetime import datetime, timezone
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    transaction_id: str = Field(min_length=1, max_length=100)
    sender_name: str = Field(min_length=2, max_length=100)
    # These are synthetic identifiers, kept as strings to preserve leading zeros.
    sender_phone: str = Field(pattern=r"^000[0-9]{8}$")
    receiver_name: str = Field(min_length=2, max_length=100)
    receiver_phone: str = Field(pattern=r"^000[0-9]{8}$")
    bank_id: int | None = Field(default=None, ge=1, le=4)
    wallet_id: int | None = Field(default=None, ge=1, le=4)
    status_id: int = Field(ge=1, le=4)
    type_id: int = Field(ge=1, le=4)
    currency_id: int = Field(ge=1, le=3)
    amount: Decimal = Field(
        gt=0, max_digits=18, decimal_places=2, allow_inf_nan=False
    )
    transaction_timestamp: datetime
    reference_number: str = Field(min_length=1, max_length=100)

    @field_validator("sender_phone", "receiver_phone", mode="before")
    @classmethod
    def require_demo_number(cls, value):
        if not isinstance(value, str):
            raise ValueError("Use a synthetic number as text.")
        if len(value) != 11 or not value.startswith("000"):
            raise ValueError(
                "استخدم رقمًا تجريبيًا من زر تعبئة نموذج تجريبي."
            )
        if not value.isascii() or not value.isdecimal():
            raise ValueError("Use only ASCII digits in the synthetic number.")
        return value

    @model_validator(mode="after")
    def check_rails_and_time(self):
        timestamp = self.transaction_timestamp
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("transaction_timestamp must include a UTC offset.")
        self.transaction_timestamp = timestamp.astimezone(timezone.utc)

        # 1: bank -> bank, 2: wallet -> wallet,
        # 3: bank -> wallet, 4: wallet -> bank.
        needs_bank = self.type_id in (1, 3, 4)
        needs_wallet = self.type_id in (2, 3, 4)
        if (self.bank_id is not None) != needs_bank:
            raise ValueError("bank_id is inconsistent with type_id.")
        if (self.wallet_id is not None) != needs_wallet:
            raise ValueError("wallet_id is inconsistent with type_id.")
        return self
