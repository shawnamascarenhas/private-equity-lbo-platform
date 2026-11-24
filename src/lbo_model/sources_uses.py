"""Entry valuation and sources-and-uses calculation for the LBO model."""

from __future__ import annotations

from dataclasses import dataclass

from .inputs import ModelInputs


RECONCILIATION_TOLERANCE = 1e-8


class TransactionModelError(ValueError):
    """Raised when transaction assumptions produce an invalid capital structure."""


@dataclass(frozen=True)
class FundingSource:
    name: str
    amount: float
    leverage: float | None = None


@dataclass(frozen=True)
class SourcesAndUses:
    currency: str
    ltm_ebitda: float
    entry_multiple: float
    entry_enterprise_value: float
    equity_purchase_price: float
    existing_debt_refinanced: float
    transaction_fees: float
    minimum_cash_funded: float
    financing_fees: float
    total_uses: float
    debt_sources: tuple[FundingSource, ...]
    total_new_debt: float
    management_rollover: float
    sponsor_equity: float
    total_sources: float
    sources_uses_check: float
    sponsor_equity_percentage: float

    @property
    def is_reconciled(self) -> bool:
        return abs(self.sources_uses_check) <= RECONCILIATION_TOLERANCE

    def rows(self) -> list[dict[str, str | float]]:
        """Return a flat, export-friendly transaction table."""
        rows: list[dict[str, str | float]] = [
            {"section": "Valuation", "item": "LTM EBITDA", "amount": self.ltm_ebitda},
            {"section": "Valuation", "item": "Entry enterprise value", "amount": self.entry_enterprise_value},
            {"section": "Uses", "item": "Equity purchase price", "amount": self.equity_purchase_price},
            {"section": "Uses", "item": "Existing debt refinanced", "amount": self.existing_debt_refinanced},
            {"section": "Uses", "item": "Transaction fees", "amount": self.transaction_fees},
            {"section": "Uses", "item": "Minimum cash funded", "amount": self.minimum_cash_funded},
            {"section": "Uses", "item": "Financing fees", "amount": self.financing_fees},
            {"section": "Uses", "item": "Total uses", "amount": self.total_uses},
        ]
        rows.extend(
            {"section": "Sources", "item": source.name, "amount": source.amount}
            for source in self.debt_sources
        )
        rows.extend(
            [
                {"section": "Sources", "item": "Management rollover", "amount": self.management_rollover},
                {"section": "Sources", "item": "Sponsor equity", "amount": self.sponsor_equity},
                {"section": "Sources", "item": "Total sources", "amount": self.total_sources},
                {"section": "Check", "item": "Sources less uses", "amount": self.sources_uses_check},
            ]
        )
        return rows


def build_sources_and_uses(inputs: ModelInputs) -> SourcesAndUses:
    """Calculate the acquisition funding at close.

    The case is modeled on a cash-free, debt-free basis. Existing debt reduces
    equity purchase consideration and is then refinanced as a separate use.
    Sponsor equity is the balancing source.
    """
    ltm_ebitda = inputs.ltm.ebitda
    assumptions = inputs.transaction

    entry_enterprise_value = ltm_ebitda * assumptions.entry_multiple
    existing_debt_refinanced = inputs.ltm.debt
    equity_purchase_price = entry_enterprise_value - existing_debt_refinanced
    if equity_purchase_price < 0:
        raise TransactionModelError(
            "Entry enterprise value is below existing debt; equity purchase price would be negative"
        )

    debt_sources = tuple(
        FundingSource(
            name=tranche.name,
            amount=ltm_ebitda * tranche.entry_leverage,
            leverage=tranche.entry_leverage,
        )
        for tranche in sorted(inputs.debt.tranches, key=lambda tranche: tranche.cash_sweep_priority)
    )
    total_new_debt = sum(source.amount for source in debt_sources)
    expected_new_debt = ltm_ebitda * assumptions.initial_leverage
    if abs(total_new_debt - expected_new_debt) > RECONCILIATION_TOLERANCE:
        raise TransactionModelError(
            "Debt tranche funding does not agree with initial leverage: "
            f"{total_new_debt:.6f} versus {expected_new_debt:.6f}"
        )

    transaction_fees = entry_enterprise_value * assumptions.transaction_fee_rate
    financing_fees = total_new_debt * assumptions.financing_fee_rate
    total_uses = (
        equity_purchase_price
        + existing_debt_refinanced
        + transaction_fees
        + assumptions.minimum_cash
        + financing_fees
    )

    sponsor_equity = total_uses - total_new_debt - assumptions.management_rollover
    if sponsor_equity < -RECONCILIATION_TOLERANCE:
        raise TransactionModelError(
            "Debt and management rollover exceed total uses; sponsor equity would be negative"
        )
    sponsor_equity = max(0.0, sponsor_equity)
    total_sources = total_new_debt + assumptions.management_rollover + sponsor_equity
    sources_uses_check = total_sources - total_uses
    if abs(sources_uses_check) > RECONCILIATION_TOLERANCE:
        raise TransactionModelError(f"Sources and uses do not reconcile: {sources_uses_check:.10f}")

    return SourcesAndUses(
        currency=inputs.currency,
        ltm_ebitda=ltm_ebitda,
        entry_multiple=assumptions.entry_multiple,
        entry_enterprise_value=entry_enterprise_value,
        equity_purchase_price=equity_purchase_price,
        existing_debt_refinanced=existing_debt_refinanced,
        transaction_fees=transaction_fees,
        minimum_cash_funded=assumptions.minimum_cash,
        financing_fees=financing_fees,
        total_uses=total_uses,
        debt_sources=debt_sources,
        total_new_debt=total_new_debt,
        management_rollover=assumptions.management_rollover,
        sponsor_equity=sponsor_equity,
        total_sources=total_sources,
        sources_uses_check=sources_uses_check,
        sponsor_equity_percentage=sponsor_equity / total_sources if total_sources else 0.0,
    )
