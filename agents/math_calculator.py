import os
import json
import re

def _parse_number(value: str) -> float:
    """Strip $, commas, % and return a float."""
    return float(re.sub(r"[$,%]", "", str(value).replace(",", "")))

def _fmt_dollars(n: float) -> str:
    return f"${n:,.0f}"

def _fmt_pct(n: float) -> str:
    return f"{n:.2f}%"

def run_math_calculator(task_description: str) -> str:
    """
    Subagent 2: Performs financial math in pure Python — no LLM involved.
    Parses the LIVE DATA JSON injected by the orchestrator and computes
    every required metric deterministically.
    """

    # ── Extract the LIVE DATA block ──────────────────────────────────────
    if "USING THIS LIVE DATA:" not in task_description:
        return json.dumps({"error": "No LIVE DATA block found in task description."})

    raw_json = task_description.split("USING THIS LIVE DATA:")[1].strip()

    # Handle cases where multiple LIVE DATA blocks were appended across calls
    # (take everything up to the second occurrence of "USING THIS LIVE DATA" if present)
    try:
        data = json.loads(raw_json)
    except json.JSONDecodeError:
        # Try to extract just the first JSON object
        match = re.search(r'\{.*\}', raw_json, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
            except Exception as e:
                return json.dumps({"error": f"Failed to parse LIVE DATA: {str(e)}", "raw": raw_json[:300]})
        else:
            return json.dumps({"error": "Could not find JSON object in LIVE DATA."})

    results = {}

    try:
        # ── Revenue ──────────────────────────────────────────────────────
        if all(k in data for k in ["q1_saa_mrr", "q1_professional_services", "q1_marketplace"]):
            q1_saas = _parse_number(data["q1_saa_mrr"])
            q2_saas = _parse_number(data["q2_saa_mrr"])
            q1_prof = _parse_number(data["q1_professional_services"])
            q2_prof = _parse_number(data["q2_professional_services"])
            q1_mkt  = _parse_number(data["q1_marketplace"])
            q2_mkt  = _parse_number(data["q2_marketplace"])

            q1_rev = q1_saas + q1_prof + q1_mkt
            q2_rev = q2_saas + q2_prof + q2_mkt
            rev_growth = ((q2_rev - q1_rev) / q1_rev) * 100

            results["q1_total_revenue"]       = _fmt_dollars(q1_rev)
            results["q2_total_revenue"]       = _fmt_dollars(q2_rev)
            results["revenue_growth_rate"]    = _fmt_pct(rev_growth)

        # ── Operating Costs ───────────────────────────────────────────────
        if "q1_total_operating_cost" in data:
            # Strip any expression like "$210,000 + ... = $783,000" — take the last number
            raw_q1 = str(data["q1_total_operating_cost"])
            raw_q2 = str(data["q2_total_operating_cost"])
            q1_opex = _parse_number(raw_q1.split("=")[-1].strip())
            q2_opex = _parse_number(raw_q2.split("=")[-1].strip())
            opex_growth = ((q2_opex - q1_opex) / q1_opex) * 100

            results["q1_total_opex"]    = _fmt_dollars(q1_opex)
            results["q2_total_opex"]    = _fmt_dollars(q2_opex)
            results["opex_growth_rate"] = _fmt_pct(opex_growth)

            # ── Gross Profit & Margin (needs both revenue and opex) ──────
            if "q1_total_revenue" in results:
                q1_rev_n = _parse_number(results["q1_total_revenue"])
                q2_rev_n = _parse_number(results["q2_total_revenue"])

                q1_gross  = q1_rev_n - q1_opex
                q2_gross  = q2_rev_n - q2_opex
                q1_margin = (q1_gross / q1_rev_n) * 100
                q2_margin = (q2_gross / q2_rev_n) * 100

                results["q1_gross_profit"]  = _fmt_dollars(q1_gross)
                results["q2_gross_profit"]  = _fmt_dollars(q2_gross)
                results["q1_profit_margin"] = _fmt_pct(q1_margin)
                results["q2_profit_margin"] = _fmt_pct(q2_margin)

        # ── SaaS MRR Growth ───────────────────────────────────────────────
        if "q1_saa_mrr" in data and "q2_saa_mrr" in data and "q1_total_revenue" not in results:
            # Standalone MRR call (no revenue keys present)
            q1_mrr = _parse_number(data["q1_saa_mrr"])
            q2_mrr = _parse_number(data["q2_saa_mrr"])
            mrr_growth = ((q2_mrr - q1_mrr) / q1_mrr) * 100
            results["q1_saas_mrr"]       = _fmt_dollars(q1_mrr)
            results["q2_saas_mrr"]       = _fmt_dollars(q2_mrr)
            results["mrr_growth_rate"]   = _fmt_pct(mrr_growth)
            results["mrr_abs_increase"]  = _fmt_dollars(q2_mrr - q1_mrr)

        # ── Subscriber Growth ─────────────────────────────────────────────
        if "q1_total_active_subscribers" in data:
            q1_subs = _parse_number(data["q1_total_active_subscribers"])
            q2_subs = _parse_number(data["q2_total_active_subscribers"])
            sub_growth = ((q2_subs - q1_subs) / q1_subs) * 100
            results["q1_subscribers"]        = int(q1_subs)
            results["q2_subscribers"]        = int(q2_subs)
            results["subscriber_growth_rate"] = _fmt_pct(sub_growth)

    except Exception as e:
        results["error"] = f"Calculation error: {str(e)}"

    return json.dumps(results, indent=2)