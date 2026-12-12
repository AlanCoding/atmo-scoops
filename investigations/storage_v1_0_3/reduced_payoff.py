"""Algebra on saved budgets only: no hardware compile or cycle integration."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def calculate():
    coupled = json.loads((HERE / "coupled_comparison.json").read_text())
    reduced = json.loads((HERE / "comparison.json").read_text())
    valve, gas = coupled["control"], coupled["candidate"]
    period_days = reduced["reference"]["period_min"] / 1440
    mv, mg = (case["dry_tonnes"] * 1000 for case in (valve, gas))
    yv, yg = (case["product_kg"] for case in (valve, gas))

    def payoff(mass, yield_kg):
        return mass * period_days / yield_kg

    for case in (valve, gas):
        assert math.isclose(payoff(case["dry_tonnes"] * 1000, case["product_kg"]),
                            case["liquid_only_days"], rel_tol=1e-10)
        assert math.isclose(sum(case["masses_kg"].values()),
                            case["dry_tonnes"] * 1000, rel_tol=1e-10)

    break_even_yield = yv * mg / mv
    extra_later_loss = gas["lost_kg"] - valve["lost_kg"]
    assert math.isclose(payoff(mg, break_even_yield), payoff(mv, yv), rel_tol=1e-12)
    return {
        "scope": "Saved-budget algebra, not a new feasible cycle or storage optimum",
        "sources": ["coupled_comparison.json", "comparison.json"],
        "period_days": period_days,
        "mass_delta_kg_by_system": {
            key: gas["masses_kg"][key] - value
            for key, value in valve["masses_kg"].items()
        },
        "dry_mass_saved_kg": mv - mg,
        "equal_yield_gas_payoff_days": payoff(mg, yv),
        "equal_yield_days_saved": payoff(mv, yv) - payoff(mg, yv),
        "break_even_gas_yield_kg": break_even_yield,
        "required_yield_recovery_kg": break_even_yield - yg,
        "extra_later_loss_kg": extra_later_loss,
        "required_fraction_of_extra_later_loss": (break_even_yield - yg) / extra_later_loss,
        "recover_extra_later_loss_counterfactual": {
            "assumption": "Recover gas as liquid without additional hardware or energy; not demonstrated",
            "yield_kg": yg + extra_later_loss,
            "payoff_days": payoff(mg, yg + extra_later_loss),
            "additional_dry_mass_at_break_even_kg": mv * (yg + extra_later_loss) / yv - mg,
        },
        "shaft_energy_delta_MJ": gas["shaft_MJ"] - valve["shaft_MJ"],
        "plant_energy_delta_MJ": gas["plant_MJ"] - valve["plant_MJ"],
        "product_to_gas_reduced_study": next(x for x in reduced["storage"] if x["mode"] == "product"),
    }


if __name__ == "__main__":
    result = calculate()
    (HERE / "reduced_payoff.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
