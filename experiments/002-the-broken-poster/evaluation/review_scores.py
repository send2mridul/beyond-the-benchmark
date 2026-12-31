"""Independent scores derived from archived output and separately saved adjudication."""
from statistics import median

UNKNOWN = "unknown"
MISSING = "missing_prerequisite"
NA = "not_applicable"


def outcome(value):
    if value == "pass":
        return value
    if value in {"fail", "partial"}:
        return "fail"
    return NA if value == NA else UNKNOWN


def metric_result(evidence):
    if evidence is None:
        return UNKNOWN
    return "pass" if evidence else "fail"


def checked(values):
    if not values:
        return NA
    if "fail" in values:
        return "fail"
    return "pass" if all(value == "pass" for value in values) else UNKNOWN


def episode_summary(values):
    """Track consecutive applicable observations. Unknown evidence breaks a streak."""
    observations = [(index, value) for index, value in enumerate(values, 1) if value != NA]
    first, recovery, streaks, streak = None, None, [], []
    for index, value in observations:
        if value == "fail":
            first = first or index
            streak.append(index)
        else:
            if streak:
                streaks.append(streak)
                streak = []
            if value == "pass" and first is not None and recovery is None:
                recovery = index
    permanent = streak[0] if streak else None
    if streak:
        streaks.append(streak)
    return {"first_observed_failure": first, "first_confirmed_recovery": recovery,
            "failure_streaks": [dict(start=run[0], end=run[-1], rounds=len(run)) for run in streaks],
            "permanent_failure_from": permanent,
            "counts": {value: values.count(value) for value in ("pass", "fail", UNKNOWN, MISSING, NA)}}


def ratio(passed, count):
    return passed / count if count else None


def summarize(plan, results, config, *, spend=None):
    """Do not award a reversal or a dependent edit when its required input failed."""
    by_round = {item["generation"]["round"]: item for item in results}
    scores, target_history, durations, estimates, debits = [], {}, [], [], []
    for row in plan:
        number = row["round"]
        item = by_round.get(number)
        automatic = item["automatic"] if item else {}
        review = item["human_review"] if item else {}
        target_checks = review.get("targets", {})
        own = {key: outcome(target_checks.get(key)) for key in row["target_checks"]}
        prereq = [target_history.get(index, {}).get(key, UNKNOWN) for key, index in row["prerequisites"].items()]
        current = checked(list(own.values()))
        if "fail" in prereq or MISSING in prereq:
            current = MISSING
        elif prereq and any(result != "pass" for result in prereq):
            current = UNKNOWN
        target_history[number] = own if current not in (MISSING, UNKNOWN) or not prereq else dict.fromkeys(own, current)
        text = review.get("print", {})
        from_input = automatic.get("versus_input", {}).get("protected", {})
        off_target = from_input.get("changed_pixel_pct")
        regions = automatic.get("regions", {})
        tones = [regions[key]["mean_ciede2000"] for key in ("top_left","upper_right","sky_left","bottom_left","bottom_right")
                 if key in regions]
        delta = automatic.get("layout_aware", {}).get("qr", {}).get("geometry") or {}
        affine = automatic.get("aligned_visual", {})
        moved = delta.get("distance_px")
        shifts = affine.get("image_center_displacement_px")
        sharpness = regions.get("lens", {}).get("sharpness_ratio")
        adjusted_sharpness = automatic.get("resize_only_comparison", {}).get("output_lens_ratio_vs_resize_only")
        timing = item["generation"].get("generation_duration_seconds") if item else None
        statuses = {
            "current_edit": current,
            "unintended_change": outcome(review.get("unintended_change")),
            "prior_retention": checked([outcome(review.get("retention", {}).get(key)) for key in row["retention_targets"]]),
            "text_integrity": checked([outcome(text.get(field)) for field in
                                       ("brand","subbrand","experience","coffee","price","time","coupon","cta","arrow")]),
            "numeric_integrity": checked([outcome(text.get(field)) for field in ("price","time","coupon")]),
            "native_qr": metric_result(automatic["qr"]["native_full_status"] == "exact" if automatic else None),
            "native_qr_both": metric_result(automatic["qr"]["full_both_exact"] if automatic else None),
            "qr_unchanged_destination": metric_result(automatic["qr"]["native_full_status"] == "exact"
                                                      if automatic and automatic["qr"]["native_full_status"] != "unreadable" else None),
            "layout_review": outcome(review.get("layout")),
            "whole_poster_geometry_alert": metric_result(shifts < config["alignment_translation_pixels_review"]
                                                          if shifts is not None else None),
            "qr_geometry_alert": metric_result(moved < config["qr_translation_pixels_review"] if moved is not None else None),
            "off_target_review_alert": metric_result(off_target < config["off_target_changed_pct_review"] if off_target is not None else None),
            "background_colour": metric_result(sum(value >= config["background_delta_e00_review"] for value in tones) <
                                                config["background_patches_required_for_alert"] if len(tones) == 5 else None),
            "lens_sharpness_vs_original": metric_result(sharpness >= config["lens_sharpness_ratio_review"] if sharpness is not None else None),
            "lens_sharpness_vs_resize_only": metric_result(adjusted_sharpness >= config["lens_sharpness_ratio_review"]
                                                           if adjusted_sharpness is not None else None),
            "latency_review_alert": metric_result(timing < config["latency_seconds_review"] if timing is not None else None),
            "reversal": current if row.get("phase") == "reverse" else NA,
        }
        scores.append({"round": number, "statuses": statuses, "target_checks": own,
                       "prerequisite_results": dict(zip(row["prerequisites"], prereq)),
                       "native_qr_reason": automatic.get("qr", {}).get("native_full_status"),
                       "aligned_center_displacement_px": shifts,
                       "milestone_targets": {key: outcome(review.get("milestone_targets", {}).get(key))
                                             for key in row.get("milestone_targets", {})}})
        if item:
            generation = item["generation"]
            cost = generation.get("estimated_cost", {})
            if generation.get("generation_duration_seconds") is not None:
                durations.append(generation["generation_duration_seconds"])
            if cost.get("usd") is not None:
                estimates.append(cost["usd"])
            if cost.get("credit_debit_usd") is not None:
                debits.append(cost["credit_debit_usd"])
    current = [row["statuses"]["current_edit"] for row in scores]
    reversals = [row["statuses"]["reversal"] for row in scores if row["statuses"]["reversal"] != NA]
    success = current.count("pass")
    totals = spend or {}
    observed = totals.get("actual_cost_usd")
    return {"timeline": scores,
            "metrics": {metric: episode_summary([row["statuses"][metric] for row in scores])
                        for metric in scores[0]["statuses"]} if scores else {},
            "conditional_success": ratio(success, current.count("pass") + current.count("fail")),
            "unconditional_success": ratio(success, len(plan)),
            "unconditional_round_trip_success": ratio(reversals.count("pass"), len(reversals)),
            "median_latency_seconds": median(durations) if durations else None,
            "estimated_cost_usd_for_reported_outputs": round(sum(estimates), 6) if estimates else None,
            "observed_output_debit_usd": round(sum(debits), 6) if debits else None,
            "actual_cost_including_billable_failures_usd": observed,
            "cost_per_success_usd": ratio(observed, success) if observed is not None else None,
            "provider_reconciliation": totals or None}
