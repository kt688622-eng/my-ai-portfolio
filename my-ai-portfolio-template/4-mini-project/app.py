from pathlib import Path

import pandas as pd
import streamlit as st


DATA_FILE = Path(__file__).with_name("customer_purchases.csv")
REQUIRED_COLUMNS = {
    "customer_id",
    "city_tier",
    "last_purchase_date",
    "orders_12m",
    "spend_12m",
    "top_category",
}
SEGMENT_ORDER = [
    "Champions",
    "High-value at risk",
    "Frequent shoppers",
    "Recent customers",
    "Growing opportunity",
]


def load_customer_data(path: Path) -> pd.DataFrame:
    customers = pd.read_csv(path)
    missing_columns = REQUIRED_COLUMNS.difference(customers.columns)
    if missing_columns:
        raise ValueError(
            "The customer file is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )
    if customers.empty:
        raise ValueError("The customer file has no records.")

    customers["last_purchase_date"] = pd.to_datetime(
        customers["last_purchase_date"], errors="coerce"
    )
    for column in ("orders_12m", "spend_12m"):
        customers[column] = pd.to_numeric(customers[column], errors="coerce")

    invalid_rows = customers[
        customers[
            ["customer_id", "city_tier", "last_purchase_date", "orders_12m",
             "spend_12m", "top_category"]
        ].isna().any(axis=1)
        | (customers["orders_12m"] < 0)
        | (customers["spend_12m"] < 0)
    ]
    if not invalid_rows.empty:
        raise ValueError(
            f"{len(invalid_rows)} row(s) have missing or invalid customer data. "
            "Please fix the CSV and reload the app."
        )
    return customers


def assign_segments(customers: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    result = customers.copy()
    result["recency_days"] = (
        as_of.normalize() - result["last_purchase_date"].dt.normalize()
    ).dt.days.clip(lower=0)

    high_spend = result["spend_12m"].quantile(0.75)
    high_frequency = result["orders_12m"].quantile(0.75)
    result["segment"] = "Growing opportunity"

    champions = (
        (result["spend_12m"] >= high_spend)
        & (result["orders_12m"] >= high_frequency)
        & (result["recency_days"] <= 90)
    )
    result.loc[champions, "segment"] = "Champions"

    high_value_at_risk = (
        (result["segment"] == "Growing opportunity")
        & (result["spend_12m"] >= high_spend)
        & (result["recency_days"] > 90)
    )
    result.loc[high_value_at_risk, "segment"] = "High-value at risk"

    frequent = (
        (result["segment"] == "Growing opportunity")
        & (result["orders_12m"] >= high_frequency)
    )
    result.loc[frequent, "segment"] = "Frequent shoppers"

    recent = (
        (result["segment"] == "Growing opportunity")
        & (result["recency_days"] <= 30)
    )
    result.loc[recent, "segment"] = "Recent customers"
    return result


def build_segment_profiles(customers: pd.DataFrame) -> pd.DataFrame:
    profiles = []
    for segment in SEGMENT_ORDER:
        group = customers[customers["segment"] == segment]
        if group.empty:
            continue
        profiles.append(
            {
                "segment": segment,
                "customers": len(group),
                "total_spend": group["spend_12m"].sum(),
                "avg_spend": group["spend_12m"].mean(),
                "avg_orders": group["orders_12m"].mean(),
                "avg_recency": group["recency_days"].mean(),
                "top_category": group["top_category"].mode().iloc[0],
                "top_city_tier": group["city_tier"].mode().iloc[0],
            }
        )
    return pd.DataFrame(profiles)


def campaign_content(profile: pd.Series) -> dict:
    segment = profile["segment"]
    category = profile["top_category"]
    spend_threshold = int(round(profile["avg_spend"] / 100) * 100)

    campaigns = {
        "Champions": (
            f"VIP 15% off {category} plus early access to new arrivals.",
            f"Earn a bonus reward on your next order over {spend_threshold:,}.",
            f"VIP thank-you! Get 15% off {category} and early access. Shop today!",
        ),
        "High-value at risk": (
            f"Welcome back: take 20% off {category} on your next order.",
            "Enjoy free delivery on your next purchase.",
            f"We miss you! Come back for 20% off {category}. Shop today!",
        ),
        "Frequent shoppers": (
            f"Save 10% when you bundle your favorite {category} picks.",
            f"Get a bonus reward on your next {category} purchase.",
            f"Your next {category} favorite awaits. Enjoy 10% off when you shop today!",
        ),
        "Recent customers": (
            f"Enjoy 10% off your next {category} order as a welcome-back perk.",
            f"Discover more {category} favorites with free delivery.",
            f"Thanks for shopping! Get 10% off your next {category} order. Shop now!",
        ),
        "Growing opportunity": (
            f"Discover {category}: get 10% off your first order in the category.",
            f"Try something new and get free delivery on a {category} order.",
            f"Explore {category} and save 10% on your next order. Shop today!",
        ),
    }
    offers = campaigns[segment]
    sms = offers[2]
    if len(sms) > 160:
        sms = sms[:157].rstrip() + "..."
    return {"offers": offers[:2], "sms": sms}


def main() -> None:
    st.set_page_config(page_title="Customer Segments", page_icon="🛍️", layout="wide")
    st.title("Customer Segmentation & Campaign Planner")
    st.caption(
        "Understand purchase behavior, identify customer segments, and plan "
        "targeted campaigns."
    )

    try:
        customers = load_customer_data(DATA_FILE)
    except (OSError, pd.errors.ParserError, ValueError) as error:
        st.error(f"Could not load {DATA_FILE.name}: {error}")
        st.stop()

    as_of = pd.Timestamp.now().normalize()
    customers = assign_segments(customers, as_of)
    profiles = build_segment_profiles(customers)
    profiles["customer_share"] = profiles["customers"] / len(customers) * 100

    st.caption(f"Analysis based on {len(customers):,} customers · {as_of:%b %d, %Y}")

    size_chart, value_chart = st.columns(2)
    with size_chart:
        st.subheader("Segment size")
        st.bar_chart(
            profiles.set_index("segment")[["customers"]],
            color="#4F46E5",
            horizontal=True,
        )
    with value_chart:
        st.subheader("Customer value")
        st.bar_chart(
            profiles.set_index("segment")[["total_spend"]],
            color="#0F9D8A",
            horizontal=True,
        )

    summary = profiles[
        ["segment", "customers", "customer_share", "avg_spend", "avg_orders",
         "avg_recency", "total_spend"]
    ].rename(
        columns={
            "segment": "Segment",
            "customers": "Customers",
            "customer_share": "Share (%)",
            "avg_spend": "Avg. spend (12m)",
            "avg_orders": "Avg. orders (12m)",
            "avg_recency": "Avg. days since purchase",
            "total_spend": "Total spend (12m)",
        }
    )
    st.dataframe(
        summary.style.format(
            {
                "Share (%)": "{:.1f}%",
                "Avg. spend (12m)": "{:,.0f}",
                "Avg. orders (12m)": "{:.1f}",
                "Avg. days since purchase": "{:.0f}",
                "Total spend (12m)": "{:,.0f}",
            }
        ),
        hide_index=True,
        use_container_width=True,
    )

    st.subheader("Segment personas & campaign ideas")
    for start in range(0, len(profiles), 2):
        columns = st.columns(2)
        for column, (_, profile) in zip(columns, profiles.iloc[start:start + 2].iterrows()):
            content = campaign_content(profile)
            with column:
                with st.container(border=True):
                    st.markdown(f"### {profile['segment']}")
                    st.markdown(
                        f"**{int(profile['customers']):,} customers** "
                        f"({profile['customer_share']:.1f}% of the base) · "
                        f"Top category: **{profile['top_category']}**"
                    )
                    st.write(
                        f"Typically from **{profile['top_city_tier']}**, this group "
                        f"spends **{profile['avg_spend']:,.0f}** and places "
                        f"**{profile['avg_orders']:.1f} orders** per year on average. "
                        f"Their last purchase was about **{profile['avg_recency']:.0f} "
                        "days ago**."
                    )
                    st.markdown("**Campaign offers**")
                    for offer in content["offers"]:
                        st.markdown(f"- {offer}")
                    st.markdown("**Promotional SMS**")
                    st.info(content["sms"])
                    st.caption(f"{len(content['sms'])}/160 characters")


if __name__ == "__main__":
    main()
