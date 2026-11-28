# cost_model.py
# All billing calculations live here (compute, storage, data transfer, totals).
# Keeping the math in one place makes it easy to test and change.

# --- Example prices (USD) ---
CPU_PRICE_PER_HOUR = 0.05       # per CPU hour
STORAGE_PRICE_PER_GB = 0.02     # per GB per month
BANDWIDTH_PRICE_PER_GB = 0.09   # per GB transferred
FREE_BANDWIDTH_GB = 10          # first 10 GB are free


def calculate_cost(cpu_hours, storage_gb, bandwidth_gb):
    """Return the cost breakdown for one month of usage."""
    compute_cost = cpu_hours * CPU_PRICE_PER_HOUR
    storage_cost = storage_gb * STORAGE_PRICE_PER_GB

    # Only pay for bandwidth above the free amount (never below zero)
    billable_bandwidth = max(0, bandwidth_gb - FREE_BANDWIDTH_GB)
    bandwidth_cost = billable_bandwidth * BANDWIDTH_PRICE_PER_GB

    total_cost = compute_cost + storage_cost + bandwidth_cost

    return {
        "compute_cost": round(compute_cost, 2),
        "storage_cost": round(storage_cost, 2),
        "bandwidth_cost": round(bandwidth_cost, 2),
        "total_cost": round(total_cost, 2),
    }


def simulate_months(cpu_hours, storage_gb, bandwidth_gb, months=6, growth=0.10):
    """Simulate costs over several months, with usage growing each month."""
    results = []

    for month in range(1, months + 1):
        # Month 1 uses the starting values; each later month grows by `growth`
        factor = (1 + growth) ** (month - 1)

        month_cpu = cpu_hours * factor
        month_storage = storage_gb * factor
        month_bandwidth = bandwidth_gb * factor

        cost = calculate_cost(month_cpu, month_storage, month_bandwidth)

        # Add the month number and usage so the results are easy to read
        cost["month"] = month
        cost["cpu_hours"] = round(month_cpu, 2)
        cost["storage_gb"] = round(month_storage, 2)
        cost["bandwidth_gb"] = round(month_bandwidth, 2)

        results.append(cost)

    return results


# --- Small test: run "python cost_model.py" to see an example ---
if __name__ == "__main__":
    print("One month:")
    print(calculate_cost(cpu_hours=720, storage_gb=100, bandwidth_gb=50))

    print("\nSix months with 10% growth:")
    for row in simulate_months(cpu_hours=720, storage_gb=100, bandwidth_gb=50):
        print(f"Month {row['month']}: ${row['total_cost']}")
