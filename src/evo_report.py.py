import argparse
import pandas as pd
import json
import os
import matplotlib.pyplot as plt
import logging
from datetime import datetime

# -------------------------------
# Setup Logging
# -------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# -------------------------------
# 1. Funnel Conversion
# -------------------------------
def funnel_report(events_df):
    """
    Generates funnel report per device: Loaded -> Interact -> Clicks -> Purchase
    """
    logging.info("Generating funnel report...")
    steps = ['Loaded', 'Interact', 'Clicks', 'Purchase']
    funnel = []

    for device, device_df in events_df.groupby("device"):
        step_counts = []
        for step in steps:
            users = device_df.loc[device_df["event_name"] == step, "user_id"].nunique()
            step_counts.append(users)

        for i, step in enumerate(steps):
            users = step_counts[i]
            conv_from_start = round((users / step_counts[0]) * 100, 2) if step_counts[0] > 0 else 0
            conv_from_prev = round((users / step_counts[i-1]) * 100, 2) if i != 0 and step_counts[i-1] > 0 else 100.0

            funnel.append({
                "device": device,
                "step": step,
                "users": users,
                "conv_from_prev_pct": conv_from_prev,
                "conv_from_start_pct": conv_from_start
            })
    return funnel

# -------------------------------
# 2. Intent Distribution
# -------------------------------
def intent_report(messages_df, orders_df):
    """
    Generates intent distribution and top 2 intents correlated with purchases
    """
    logging.info("Generating intent report...")
    messages_df["detected_intent"] = messages_df["detected_intent"].fillna("unknown")

    # Total messages
    total = len(messages_df)
    intent_counts = messages_df["detected_intent"].value_counts().reset_index()
    intent_counts.columns = ["intent", "count"]
    intent_counts["pct_of_total"] = round((intent_counts["count"] / total) * 100, 2)

    intents = intent_counts.to_dict(orient="records")

    # Top 2 intents correlated with Purchase
    merged = messages_df.merge(orders_df[['session_id', 'order_id']], on='session_id', how='left')
    merged['purchased'] = merged['order_id'].notna().astype(int)
    purchase_intents = merged.groupby('detected_intent')['purchased'].mean().reset_index()
    purchase_intents = purchase_intents.sort_values('purchased', ascending=False)
    top2_intents = purchase_intents.head(2)['detected_intent'].tolist()

    logging.info(f"Top 2 purchase-related intents: {top2_intents}")
    return intents, top2_intents

# -------------------------------
# 3. Cancellation SLA Check
# -------------------------------
def cancellation_report(orders_df):
    """
    Checks cancellation SLA violations (cancellation after 60 mins)
    """
    logging.info("Generating cancellation SLA report...")
    orders_df["created_at"] = pd.to_datetime(orders_df["created_at"])
    orders_df["canceled_at"] = pd.to_datetime(orders_df["canceled_at"], errors="coerce")

    total_orders = len(orders_df)
    canceled = orders_df["canceled_at"].notna().sum()
    orders_df["violation"] = (orders_df["canceled_at"] - orders_df["created_at"]).dt.total_seconds() > 3600
    violations = orders_df["violation"].sum()
    violation_rate = round((violations / total_orders) * 100, 2) if total_orders > 0 else 0

    return {
        "total_orders": total_orders,
        "canceled": int(canceled),
        "violations": int(violations),
        "violation_rate_pct": violation_rate
    }

# -------------------------------
# 4. Charts
# -------------------------------
def save_charts(funnel, intents, out_dir):
    """
    Saves Funnel and Intent charts as PNG
    """
    os.makedirs(out_dir, exist_ok=True)

    # Funnel Chart
    funnel_df = pd.DataFrame(funnel)
    for device in funnel_df["device"].unique():
        sub = funnel_df[funnel_df["device"] == device]
        plt.plot(sub["step"], sub["users"], marker="o", label=device)

    plt.title("Funnel Conversion by Step")
    plt.xlabel("Step")
    plt.ylabel("Users")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "funnel.png"))
    plt.clf()

    # Intent Chart
    intents_df = pd.DataFrame(intents).head(10)
    plt.bar(intents_df["intent"], intents_df["pct_of_total"])
    plt.xticks(rotation=45, ha="right")
    plt.title("Top 10 Intents Share")
    plt.ylabel("Percentage of Total")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "intents.png"))
    plt.clf()

# -------------------------------
# 5. Main (CLI)
# -------------------------------
def main():
    parser = argparse.ArgumentParser(description="Generate Data Analytics Report")
    parser.add_argument("--events", help="Path to events.csv")
    parser.add_argument("--messages", help="Path to messages.csv")
    parser.add_argument("--orders", help="Path to orders.csv")
    parser.add_argument("--out", help="Output folder path")

    args = parser.parse_args()

    # Default paths if no CLI args provided
    events_path = args.events or r"C:\Users\jilan\Downloads\ds_assignment_data\events.csv"
    messages_path = args.messages or r"C:\Users\jilan\Downloads\ds_assignment_data\messages.csv"
    orders_path = args.orders or r"C:\Users\jilan\Downloads\ds_assignment_data\orders.csv"
    out_dir = args.out or r"C:\Users\jilan\OneDrive\Desktop\stealth_output"

    try:
        events_df = pd.read_csv(events_path)
        messages_df = pd.read_csv(messages_path)
        orders_df = pd.read_csv(orders_path)
    except Exception as e:
        logging.error(f"Error loading CSV files: {e}")
        return

    funnel = funnel_report(events_df)
    intents, top2_intents = intent_report(messages_df, orders_df)
    cancellation = cancellation_report(orders_df)

    report = {
        "funnel": funnel,
        "intents": intents,
        "top2_purchase_intents": top2_intents,
        "cancellation_sla": cancellation
    }

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "report.json"), "w") as f:
        json.dump(report, f, indent=4)

    save_charts(funnel, intents, out_dir)
    logging.info(f"✅ Report and charts saved in {out_dir}")

if __name__ == "__main__":
    main()
