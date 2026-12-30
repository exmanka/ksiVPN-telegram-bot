"""Renewal prices must agree across the payment row, invoice and bot message."""

from decimal import Decimal
from unittest.mock import AsyncMock

import pytest

from src.payments.enums import PaymentProviderName
from src.payments.models import CreatedInvoice, Money
from src.payments.service import PaymentService


@pytest.mark.parametrize(
    "monthly_price, days, discount, test_user, expected_price, expected_savings",
    [
        (199, 30, 0, False, 199, 0),
        (199, 90, .20, False, 478, 119),
        (199, 365, .30, False, 1695, 726),
        (75, 90, .20, False, 180, 45),
        (75, 365, .30, False, 639, 274),
        (99, 365, .30, False, 844, 361),  # Charge 843.15 rounds up, savings 360.50 rounds half up.
        (305, 90, .20, False, 732, 183),  # A repeating daily rate, exact final price.
        (199, 365, .15, False, 2058, 363),  # Pre-promotion discount saved in the FSM.
        (199, 90, .20, True, 5, 1),
        (1, 30, 0, False, 2, 0),  # Provider minimum.
    ],
)
async def test_whole_ruble_renewal(
    monkeypatch, monthly_price, days, discount, test_user, expected_price, expected_savings,
):
    monkeypatch.setattr("src.database.clients_db.get_clientID_by_telegramID", AsyncMock(return_value=4))
    monkeypatch.setattr(
        "src.database.subscriptions_db.get_subscription_info_by_clientID",
        AsyncMock(return_value=(1, "Standard", None, monthly_price)),
    )
    insert = AsyncMock(return_value=42)
    monkeypatch.setattr("src.payments.repository.insert_payment", insert)
    monkeypatch.setattr("src.payments.repository.update_provider_external_id", AsyncMock())
    provider = AsyncMock()
    provider.create_invoice.return_value = CreatedInvoice("invoice-42", "https://example.com/pay")
    service = PaymentService(
        providers={PaymentProviderName.YOOMONEY: provider},
        on_payment_succeeded=AsyncMock(),
        test_user_ids=[100] if test_user else [],
        test_price=Decimal("2"),
    )

    result = await service.initiate(
        telegram_id=100, days_number=days, discount=discount, provider_name=PaymentProviderName.YOOMONEY,
    )

    amount = Decimal(f"{expected_price}.00")
    assert insert.await_args.kwargs["price"] == amount
    assert insert.await_args.kwargs["days_number"] == days
    invoice = provider.create_invoice.await_args.kwargs["amount"]
    assert invoice == Money(amount, "RUB")
    assert str(invoice.amount) == f"{expected_price}.00"
    assert result.price == expected_price
    assert result.discount_amount == expected_savings
