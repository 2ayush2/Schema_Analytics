import json
import random
from datetime import datetime
import os

# Create the 'json' folder if it doesn't exist
if not os.path.exists("json"):
    os.makedirs("json")
    print("Created folder: json/")

# Seed for reproducibility (remove or change for full randomness)
random.seed(42)

# Lists of realistic components
prefixes = ["fact_", "dim_", "bridge_", "staging_", "mart_"]
business_areas = [
    "sales", "inventory", "customer", "product", "store", "promotion", "marketing",
    "web_events", "supply_chain", "vendor", "employee", "finance", "hr", "fraud",
    "loyalty", "recommendation", "search", "payment", "shipping", "returns",
    "reviews", "traffic", "weather", "competitor", "pricing", "assortment",
    "planogram", "ab_test", "sustainability", "audit", "device", "session",
    "campaign", "attribution", "feedback", "nps", "economic", "tax", "currency",
    "seasonality", "elasticity", "forecast", "demand_planning", "allocation",
    "merchandising", "category_management", "content", "media", "social"
]

data_types = [
    "string", "integer", "bigint", "decimal(12,4)", "decimal(18,6)", "date",
    "timestamp_tz", "boolean", "array<string>", "array<integer>", "object"
]

enums_examples = {
    "channel": ["online", "mobile_app", "in_store", "marketplace", "call_center"],
    "segment": ["new", "active", "at_risk", "churned", "vip"],
    "event_type": ["page_view", "add_to_cart", "checkout", "purchase", "search"],
    "payment_method": ["credit_card", "paypal", "apple_pay", "gift_card"],
    "return_reason": ["defective", "wrong_size", "not_liked", "duplicate"]
}

constraints_options = ["primary_key", "foreign_key", "unique", "not_null"]

# Generate 50 unique table names
table_names = set()
while len(table_names) < 50:
    prefix = random.choice(prefixes)
    area1 = random.choice(business_areas)
    area2 = random.choice(business_areas)
    if random.random() < 0.7:
        name = f"{prefix}{area1}"
    else:
        name = f"{prefix}{area1}_{area2}"
    table_names.add(name)

table_names = sorted(list(table_names))

tables = []
relationships = []
total_rows = 0

for i, table_name in enumerate(table_names):
    is_fact = table_name.startswith("fact_")
    is_dim = table_name.startswith("dim_")

    # Row count variation
    if is_fact:
        row_count = random.choice([10**7, 5*10**7, 10**8, 5*10**8, 10**9, 2*10**9, 5*10**9])
    elif is_dim:
        row_count = random.choice([10**4, 5*10**4, 10**5, 5*10**5, 10**6, 5*10**6])
    else:
        row_count = random.choice([10**5, 10**6, 10**7, 5*10**7])

    total_rows += row_count

    # Generate 8–20 columns per table
    num_cols = random.randint(8, 20)
    columns = []

    # Primary key
    id_col_name = table_name + "_id" if not table_name.endswith("_id") else "id"
    columns.append({
        "name": id_col_name,
        "type": "string",
        "description": f"Primary key for {table_name}",
        "constraints": ["primary_key", "not_null"]
    })

    # Surrogate key for facts/dims
    if random.random() < 0.6 and (is_fact or is_dim):
        columns.append({
            "name": "sk_" + table_name,
            "type": "bigint",
            "description": "Surrogate key",
            "constraints": ["primary_key", "not_null"]
        })

    # SCD Type 2 for some dimensions
    if is_dim and random.random() < 0.5:
        columns.extend([
            {"name": "valid_from", "type": "date", "description": "SCD Type 2 start date"},
            {"name": "valid_to", "type": "date", "nullable": True, "description": "SCD Type 2 end date"},
            {"name": "is_current", "type": "boolean", "description": "Flag for current record"}
        ])

    # Other columns
    used_names = {c["name"] for c in columns}
    possible_col_bases = [
        "amount_usd", "quantity", "price_local", "cost_local", "discount",
        "event_timestamp_utc", "session_id", "visitor_id", "product_id",
        "customer_id", "store_id", "date_key", "promotion_id", "score",
        "status", "source", "medium", "campaign_name", "category_level",
        "brand", "sku", "review_text", "rating", "impressions", "clicks"
    ]

    for _ in range(num_cols - len(columns)):
        base = random.choice(possible_col_bases)
        suffix = "_" + random.choice(["local", "usd", "raw", "final", "adjusted", "flag"]) if random.random() < 0.4 else ""
        col_name = base + suffix

        if col_name in used_names:
            col_name += f"_{len(used_names)}"
        used_names.add(col_name)

        col_type = random.choice(data_types)
        col_def = {
            "name": col_name,
            "type": col_type,
            "description": f"Field capturing {col_name.replace('_', ' ')}"
        }

        # Add enum if matches
        for key, values in enums_examples.items():
            if key in col_name.lower():
                col_def["enum"] = values
                break

        if random.random() < 0.4:
            col_def["nullable"] = True

        if random.random() < 0.3:
            col_def["constraints"] = random.sample(constraints_options, k=random.randint(1, 2))

        if "array" in col_type:
            col_def["description"] += " (list of related IDs or tags)"
        elif col_type == "object":
            col_def["description"] += " (nested JSON structure)"

        columns.append(col_def)

    tables.append({
        "table_name": table_name,
        "description": f"Table containing {table_name.replace('_', ' ')} data",
        "row_count_approx": row_count,
        "columns": columns
    })

    # Random relationships
    if i > 5 and random.random() < 0.6:
        related_table = random.choice(table_names[:i])
        rel_type = "many_to_one" if is_fact else "one_to_many"
        on_field = random.choice(["customer_id", "product_id", "store_id", "session_id", "promotion_id", "campaign_name"])
        via = "array" if random.random() < 0.2 else None
        rel_desc = f"{table_name} → {related_table} ({rel_type}"
        if via:
            rel_desc += f" via {via}"
        rel_desc += f" on {on_field})"
        relationships.append(rel_desc)

# Final metadata
metadata = {
    "dataset_name": "Extreme Stress-Test Enterprise Retail Data Warehouse (50 Tables)",
    "description": "Synthetic massive-scale data warehouse generated for testing analytics AI agents. Includes facts, dimensions, bridges, SCD2, arrays, and nested structures.",
    "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "total_tables": len(tables),
    "total_estimated_rows": total_rows,
    "tables": tables,
    "relationships": relationships,
    "notes": [
        "Highly normalized enterprise schema with billions of rows",
        "Includes array fields, nested objects, SCD Type 2, bridge tables",
        "Designed to stress-test long-context reasoning and schema understanding"
    ]
}

# Save to json folder with timestamped filename
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"json/extreme_50_table_metadata_{timestamp}.json"

with open(filename, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2)

print("Metadata generation complete!")
print(f"Saved to: {filename}")
print(f"Total tables: 50")
print(f"Total estimated rows: {total_rows:,}")
print("\nYou can now use this file to test your analytics model with extreme context load.")