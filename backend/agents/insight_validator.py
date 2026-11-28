
import re


# ----------------------------------
# 1. Metric aliases
# ----------------------------------

METRIC_ALIASES = {
    "sales": [
        "sales",
        "revenue",
        "turnover"
    ],
    "profit": [
        "profit",
        "earnings"
    ],
    "quantity": [
        "quantity",
        "units sold",
        "items sold",
        "volume sold"
    ]
}


STAT_ALIASES = {
    "sum": [
        "total",
        "sum",
        "overall",
        "combined"
    ],
    "average": [
        "average",
        "avg",
        "mean"
    ],
    "minimum": [
        "minimum",
        "min",
        "lowest"
    ],
    "maximum": [
        "maximum",
        "max",
        "highest"
    ]
}


IGNORED_COLUMNS = {
    "id",
    "order_id",
    "customer_id",
    "product_id",
    "user_id"
}


# Explicit dataset-wide context
DATASET_SCOPE_PATTERNS = [
    r"\bacross all products\b",
    r"\ball products combined\b",
    r"\bfor all products\b",
    r"\bacross products\b",
    r"\bentire dataset\b",
    r"\bwhole dataset\b",
    r"\bacross the dataset\b",
    r"\bdataset[- ]wide\b",
    r"\boverall business\b",
    r"\bbusiness[- ]wide\b",
    r"\bcompany[- ]wide\b",
    r"\bgrand total\b",
    r"\ball records combined\b",
    r"\bacross all records\b",
    r"\btotal across all\b",
    r"\boverall\b"
]


# ----------------------------------
# 2. Number utilities
# ----------------------------------

def normalize_number(value):

    try:
        cleaned = (
            str(value)
            .replace(",", "")
            .replace("$", "")
            .replace("₹", "")
            .replace("€", "")
            .replace("%", "")
            .strip()
        )

        return float(cleaned)

    except (ValueError, TypeError):
        return None


def numbers_match(actual, expected, tolerance=0.011):

    actual_value = normalize_number(actual)
    expected_value = normalize_number(expected)

    if actual_value is None or expected_value is None:
        return False

    return abs(actual_value - expected_value) <= tolerance


# ----------------------------------
# 3. Main validation function
# ----------------------------------

def validate_insights(profile: dict, analysis: dict):

    if isinstance(analysis, dict):
        analysis_text = analysis.get("analysis", "")
    else:
        analysis_text = str(analysis)

    if not isinstance(analysis_text, str):
        analysis_text = str(analysis_text)

    supported_claims = []
    contradicted_claims = []
    unverified_details = []

    # ----------------------------------
    # Prepare reference data
    # ----------------------------------

    numeric_summary = profile.get("numeric_summary", {})
    product_analysis = profile.get("product_analysis", [])

    product_lookup = {}

    for product in product_analysis:

        product_name = str(
            product.get("product", "Unknown")
        ).strip()

        if product_name:
            product_lookup[product_name.lower()] = product

    skipped_columns = [
        column
        for column in numeric_summary
        if column.lower().strip() in IGNORED_COLUMNS
    ]

    # ----------------------------------
    # Build canonical metric mapping
    # ----------------------------------

    metric_aliases = {
        metric: list(aliases)
        for metric, aliases in METRIC_ALIASES.items()
    }

    column_to_metric = {}

    for column in numeric_summary:

        normalized_column = column.lower().strip()

        if normalized_column in IGNORED_COLUMNS:
            continue

        canonical_metric = None

        for metric, aliases in metric_aliases.items():

            if (
                normalized_column == metric
                or normalized_column in aliases
            ):
                canonical_metric = metric
                break

        if canonical_metric is None:

            canonical_metric = normalized_column

            metric_aliases.setdefault(
                canonical_metric, []
            ).append(normalized_column)

        column_to_metric[normalized_column] = canonical_metric

    # ----------------------------------
    # Find metric mentions
    # ----------------------------------

    def find_metric(context):

        context_lower = context.lower()
        candidates = []

        for metric, aliases in metric_aliases.items():

            for alias in set([metric] + aliases):

                pattern = r"\b" + re.escape(alias) + r"\b"

                for match in re.finditer(pattern, context_lower):

                    candidates.append({
                        "metric": metric,
                        "position": match.start(),
                        "length": len(alias)
                    })

        return candidates

    # ----------------------------------
    # Find statistic mentions
    # ----------------------------------

    def find_statistic(context):

        context_lower = context.lower()
        candidates = []

        for statistic, aliases in STAT_ALIASES.items():

            for alias in aliases:

                pattern = r"\b" + re.escape(alias) + r"\b"

                for match in re.finditer(pattern, context_lower):

                    candidates.append({
                        "statistic": statistic,
                        "position": match.start()
                    })

        return candidates

    # ----------------------------------
    # Dataset scope detection
    # ----------------------------------

    def has_dataset_scope(text):

        text_lower = text.lower()

        return any(
            re.search(pattern, text_lower)
            for pattern in DATASET_SCOPE_PATTERNS
        )

    # ----------------------------------
    # Add validation claim
    # ----------------------------------

    def add_claim(status, claim, expected, actual, source):

        record = {
            "claim": claim,
            "expected_value": expected,
            "actual_value": actual,
            "status": status,
            "source": source
        }

        if status == "supported":
            supported_claims.append(record)

        elif status == "contradicted":
            contradicted_claims.append(record)

        else:
            unverified_details.append(record)

    # ----------------------------------
    # Find nearest product in line
    # ----------------------------------

    def find_product(line, number_position):

        line_lower = line.lower()
        product_mentions = []

        for name in product_lookup:

            pattern = (
                r"(?<!\w)" + re.escape(name) + r"(?!\w)"
            )

            for match in re.finditer(pattern, line_lower):

                product_mentions.append({
                    "name": name,
                    "distance": abs(
                        match.start() - number_position
                    )
                })

        if not product_mentions:
            return None

        nearest = min(
            product_mentions,
            key=lambda item: item["distance"]
        )

        return nearest["name"]

    # ----------------------------------
    # Find matching dataset column
    # ----------------------------------

    def find_matching_column(metric):

        for column in numeric_summary:

            normalized_column = column.lower().strip()

            if (
                normalized_column in column_to_metric
                and column_to_metric[normalized_column] == metric
            ):
                return column

        return None

    # ----------------------------------
    # 4. Extract numeric claims
    # ----------------------------------

    number_pattern = re.compile(
        r"(?<![\w.,])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?(?![\w.,])"
    )

    classified_keys = set()

    for line in analysis_text.splitlines():

        if not line.strip():
            continue

        line_lower = line.lower()

        for number_match in number_pattern.finditer(line):

            raw_number = number_match.group()

            actual_value = normalize_number(raw_number)

            if actual_value is None:
                continue
            is_percentage = "%" in raw_number

            # Identify nearest product
            product_name = find_product(
                line,
                number_match.start()
            )

            # ----------------------------------
            # Profit margin validation
            # ----------------------------------

            is_margin = bool(
                re.search(
                    r"\b(profit\s+margin|margin|margin\s+percentage)\b",
                    line_lower
                )
            )

            if is_percentage and is_margin:

                if not product_name:
                    continue

                product_data = product_lookup[product_name]

                total_sales = normalize_number(
                    product_data.get("total_sales")
                )

                total_profit = normalize_number(
                    product_data.get("total_profit")
                )

                description = (
                    f"{product_name.title()} profit_margin"
                )

                unique_key = (
                    "product",
                    product_name,
                    "profit_margin",
                    actual_value
                )

                if unique_key in classified_keys:
                    continue

                classified_keys.add(unique_key)

                if (
                    total_sales is None
                    or total_profit is None
                    or total_sales == 0
                ):

                    add_claim(
                        "unverified",
                        description,
                        None,
                        actual_value,
                        "product"
                    )

                else:

                    expected = (
                        total_profit / total_sales
                    ) * 100

                    if numbers_match(
                        actual_value,
                        expected,
                        tolerance=0.05
                    ):

                        add_claim(
                            "supported",
                            description,
                            round(expected, 2),
                            actual_value,
                            "product"
                        )

                    else:

                        add_claim(
                            "contradicted",
                            description,
                            round(expected, 2),
                            actual_value,
                            "product"
                        )

                continue

            # Ignore percentages unrelated to profit margin
            if is_percentage:
                continue

            # ----------------------------------
            # Identify metric near number
            # ----------------------------------

            # Small context prevents unrelated metrics
            # elsewhere in a long line from being matched.
            start = max(0, number_match.start() - 35)
            end = min(
                len(line),
                number_match.end() + 35
            )

            context = line[start:end]

            metric_candidates = find_metric(context)

            if not metric_candidates:
                continue

            number_position = number_match.start() - start

            nearest_metric = min(
                metric_candidates,
                key=lambda item: abs(
                    item["position"] - number_position
                )
            )

            metric = nearest_metric["metric"]

            # ----------------------------------
            # Product-level validation
            # ----------------------------------

            if product_name:

                product_data = product_lookup[product_name]

                expected = product_data.get(
                    f"total_{metric}"
                )

                description = (
                    f"{product_name.title()} total_{metric}"
                )

                unique_key = (
                    "product",
                    product_name,
                    metric,
                    actual_value
                )

                if unique_key in classified_keys:
                    continue

                classified_keys.add(unique_key)

                if expected is None:

                    add_claim(
                        "unverified",
                        description,
                        None,
                        actual_value,
                        "product"
                    )

                elif numbers_match(actual_value, expected):

                    add_claim(
                        "supported",
                        description,
                        expected,
                        actual_value,
                        "product"
                    )

                else:

                    add_claim(
                        "contradicted",
                        description,
                        expected,
                        actual_value,
                        "product"
                    )

                # Never compare product values with dataset totals
                continue

            # ----------------------------------
            # Dataset-level validation
            # ----------------------------------

            # Dataset-wide claims need explicit scope.
            if not has_dataset_scope(line):
                continue

            statistic_candidates = find_statistic(line)

            if not statistic_candidates:
                continue

            matching_column = find_matching_column(metric)

            if matching_column is None:
                continue

            # Prefer the statistic nearest to the number
            statistic = min(
                statistic_candidates,
                key=lambda item: abs(
                    item["position"] - number_match.start()
                )
            )["statistic"]

            expected = numeric_summary[
                matching_column
            ].get(statistic)

            description = (
                f"{matching_column} {statistic}"
            )

            unique_key = (
                "summary",
                matching_column,
                statistic,
                actual_value
            )

            if unique_key in classified_keys:
                continue

            classified_keys.add(unique_key)

            if expected is None:

                add_claim(
                    "unverified",
                    description,
                    None,
                    actual_value,
                    "numeric_summary"
                )

            elif numbers_match(actual_value, expected):

                add_claim(
                    "supported",
                    description,
                    expected,
                    actual_value,
                    "numeric_summary"
                )

            else:

                add_claim(
                    "contradicted",
                    description,
                    expected,
                    actual_value,
                    "numeric_summary"
                )

    # ----------------------------------
    # 5. Final validation summary
    # ----------------------------------

    total_checked = (
        len(supported_claims)
        + len(contradicted_claims)
        + len(unverified_details)
    )

    return {
        "agent": "Insight Validator",
        "status": "success",

        "checks_performed": total_checked,

        "supported_claims": len(supported_claims),
        "contradicted_claims": len(contradicted_claims),
        "unverified_claims": len(unverified_details),

        "validated_claims": supported_claims,
        "contradicted_details": contradicted_claims,
        "unverified_details": unverified_details,

        "ignored_columns": skipped_columns,

        "validation_method": (
            "scope_aware_numeric_and_profit_margin_matching"
        ),

        "note": (
            "Product-level numeric claims are compared only "
            "against their respective product reference values. "
            "Dataset-level statistics are checked only when "
            "explicit dataset-wide context is detected. "
            "Profit margins are calculated from product total "
            "profit divided by product total sales. "
            "Unverified claims cannot be confirmed because "
            "the required reference value is unavailable. "
            "This rule-based method does not provide complete "
            "semantic verification of natural-language claims."
        )
    }
