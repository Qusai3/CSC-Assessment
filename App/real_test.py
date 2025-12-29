import pandas as pd

from llm_client import llm_call
from service import recommend_with_ai
from ranker import rank_phones

CSV_PATH = "preprocess_dataset.csv"  # must exist inside App/ OR use full path


def load_dataset(csv_path: str) -> list[dict]:
    print(f"[1] Loading CSV: {csv_path}")
    df = pd.read_csv(csv_path)
    print(f"[2] CSV loaded. Rows={len(df)} Cols={len(df.columns)}")

    rename_map = {
        "BATTERY": "battery",
        "5G_support": "5g",
        "phone_name": "model_name",
        "Phone": "model_name",
        "Model": "model_name",
        "Name": "model_name",
    }
    for k, v in rename_map.items():
        if k in df.columns and v not in df.columns:
            df = df.rename(columns={k: v})

    phones = df.to_dict(orient="records")
    print(f"[3] Converted to dicts: {len(phones)} phones")
    print(f"[4] Sample keys: {list(phones[0].keys()) if phones else 'NO DATA'}")
    return phones


def main():
    print("[0] real_test.py started")

    user_req = {
        "budget_max": 350,
        "ram_min": 8,
        "storage_min": 128,
        "prefer_5g": True,
    }
    print(f"[A] user_req = {user_req}")

    phones = load_dataset(CSV_PATH)

    print("[5] Ranking phones...")
    ranked_phones = rank_phones(user_req, phones)
    print(f"[6] Ranked phones count: {len(ranked_phones)}")

    if len(ranked_phones) < 2:
        raise SystemExit(
            "Not enough phones matched filters. Try higher budget / remove prefer_5g / lower ram_min."
        )

    print("[7] Calling AI for top 2...")
    results = recommend_with_ai(user_req, ranked_phones, llm_call, top_n=2)

    print("[8] Printing results...")
    for i, r in enumerate(results, 1):
        print(f"\nRecommendation #{i}: {r['phone_name']}")
        print("-" * 60)

        info = r["phone_info"]
        print("Phone info:")
        for k, v in info.items():
            print(f"- {k}: {v}")
        print("Explanation:")
        print(r["ai"]["explanation"])

        print("\nPros:")
        for idx, p in enumerate(r["ai"]["pros"], 1):
            print(f"{idx}. {p}")

        print("\nCons:")
        for idx, c in enumerate(r["ai"]["cons"], 1):
            print(f"{idx}. {c}")

    print("\n[9] Done.")


if __name__ == "__main__":
    main()
