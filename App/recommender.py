import os
os.environ["PANDAS_USE_NUMEXPR"] = "0"
os.environ["PANDAS_USE_BOTTLENECK"] = "0"
import pandas as pd
import numpy as np

# =========================
# LOAD + PRECOMPUTE ONCE
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "preprocess_dataset.csv")

if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"Dataset not found at: {CSV_PATH}")

df = pd.read_csv(CSV_PATH)

numeric_features = [
    "price_USD", "storage", "ram", "Weight", "Display_Size",
    "BATTERY", "Year", "5G_support", "camera_back_mp", "camera_front_mp"
]
categorical_features = ["phone_brand", "Chipset", "price_range"]

# Build feature matrix once
X_df = df[numeric_features + categorical_features].copy()

# Numeric preprocessing
X_num = X_df[numeric_features].apply(pd.to_numeric, errors="coerce")
num_means = X_num.mean()
num_stds = X_num.std(ddof=0).replace(0, 1) 
X_num_scaled = (X_num - num_means) / num_stds

# Categorical preprocessing
X_cat = pd.get_dummies(X_df[categorical_features].astype(str), dummy_na=False)

# Full matrix
X_all = pd.concat([X_num_scaled, X_cat], axis=1).astype(float)
X_all_matrix = X_all.to_numpy()

# Map df index -> row position in X_all_matrix
index_to_pos = {idx: pos for pos, idx in enumerate(df.index)}


def cosine_similarity_matrix(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    dots = X @ y
    X_norms = np.linalg.norm(X, axis=1)
    y_norm = np.linalg.norm(y)
    denom = X_norms * y_norm
    denom[denom == 0] = 1e-9
    return dots / denom


def _apply_hard_filters(
    base_df: pd.DataFrame,
    price_min=None, price_max=None, brand=None,
    min_ram=None, min_storage=None, min_back_camera=None,
    min_battery=None, need_5g=None, min_year=None,
    max_weight=None, min_display_size=None, chipset=None,
) -> pd.DataFrame:
    df_filtered = base_df

    if price_min is not None:
        df_filtered = df_filtered[df_filtered["price_USD"] >= price_min]
    if price_max is not None:
        df_filtered = df_filtered[df_filtered["price_USD"] <= price_max]
    if brand is not None:
        df_filtered = df_filtered[df_filtered["phone_brand"].str.lower() == str(brand).lower()]
    # if need_5g is True:
    #     df_filtered = df_filtered[df_filtered["5G_support"] == 1]
    if min_ram is not None:
        df_filtered = df_filtered[df_filtered["ram"] >= min_ram]
    if min_storage is not None:
        df_filtered = df_filtered[df_filtered["storage"] >= min_storage]
    if min_back_camera is not None:
        df_filtered = df_filtered[df_filtered["camera_back_mp"] >= min_back_camera]
    if min_battery is not None:
        df_filtered = df_filtered[df_filtered["BATTERY"] >= min_battery]
    if min_year is not None:
        df_filtered = df_filtered[df_filtered["Year"] >= min_year]
    if max_weight is not None:
        df_filtered = df_filtered[df_filtered["Weight"] <= max_weight]
    if min_display_size is not None:
        df_filtered = df_filtered[df_filtered["Display_Size"] >= min_display_size]
    if chipset is not None:
        df_filtered = df_filtered[df_filtered["Chipset"].str.lower() == str(chipset).lower()]

    return df_filtered


def recommend_phones(
    price_min=None, price_max=None, brand=None,
    min_ram=None, min_storage=None, min_back_camera=None,
    min_battery=None, need_5g=None, min_year=None,
    max_weight=None, min_display_size=None, chipset=None,
    top_n=2
):
    """
    Returns up to top_n recommended phones based on cosine similarity, after applying filters.
    Fixes included:
      - Take MORE candidates before drop_duplicates to avoid ending with < top_n.
      - Auto-relax filters if < top_n results remain after filtering.
    """

    # 1) Hard filter pass
    df_filtered = _apply_hard_filters(
        df,
        price_min=price_min, price_max=price_max, brand=brand,
        min_ram=min_ram, min_storage=min_storage, min_back_camera=min_back_camera,
        min_battery=min_battery, need_5g=need_5g, min_year=min_year,
        max_weight=max_weight, min_display_size=min_display_size, chipset=chipset
    )

    # 2) Auto-relax if too strict (keep budget+ RAM + Storage, drop brand/chipset/camera/etc first)
    if len(df_filtered) < top_n:
        df_filtered = df.copy()
        df_filtered = _apply_hard_filters(
            df_filtered,
            price_min=price_min, price_max=price_max,
            need_5g=need_5g,
            min_ram=min_ram, min_storage=min_storage,
            min_battery=min_battery,
            min_year=min_year,
            max_weight=max_weight,
            min_display_size=min_display_size
            # brand/chipset/min_back_camera intentionally relaxed
        )

    if df_filtered.empty:
        return df_filtered

    # 3) Build user "preference vector"
    user_row = {col: np.nan for col in (numeric_features + categorical_features)}

    if price_min is not None and price_max is not None:
        user_row["price_USD"] = (price_min + price_max) / 2
    elif price_min is not None:
        user_row["price_USD"] = price_min
    elif price_max is not None:
        user_row["price_USD"] = price_max

    if min_storage is not None:
        user_row["storage"] = min_storage
    if min_ram is not None:
        user_row["ram"] = min_ram
    if max_weight is not None:
        user_row["Weight"] = max_weight
    if min_display_size is not None:
        user_row["Display_Size"] = min_display_size
    if min_battery is not None:
        user_row["BATTERY"] = min_battery
    if min_year is not None:
        user_row["Year"] = min_year
    # # if need_5g is True:
    # #     user_row["5G_support"] = 1
    # elif need_5g is False:
    #     user_row["5G_support"] = 0
    if min_back_camera is not None:
        user_row["camera_back_mp"] = min_back_camera

    if brand is not None:
        user_row["phone_brand"] = brand
    if chipset is not None:
        user_row["Chipset"] = chipset

    user_df = pd.DataFrame([user_row])

    # 4) Preprocess user
    user_num = user_df[numeric_features].apply(pd.to_numeric, errors="coerce")
    user_num_scaled = ((user_num - num_means) / num_stds).fillna(0)

    user_cat = pd.get_dummies(user_df[categorical_features].astype(str), dummy_na=False)
    user_cat = user_cat.reindex(columns=X_cat.columns, fill_value=0)

    # Ensure no NaN/None dummy columns accidentally activated
    nan_cols = [c for c in user_cat.columns if c.lower().endswith("_nan") or c.lower().endswith("_none")]
    if nan_cols:
        user_cat[nan_cols] = 0

    user_vec = pd.concat([user_num_scaled, user_cat], axis=1).astype(float).to_numpy().flatten()

    # 5) Similarity against filtered subset matrix
    positions = [index_to_pos[i] for i in df_filtered.index]
    X_filtered_matrix = X_all_matrix[positions, :].astype(float)

    sims = cosine_similarity_matrix(X_filtered_matrix, user_vec)

    # FIX A: take more than top_n to survive dedupe
    k = min(len(df_filtered), max(top_n * 10, 20))
    top_idx = np.argsort(-sims)[:k]

    results = df_filtered.iloc[top_idx].copy()
    results["similarity"] = sims[top_idx]
    results["ui_score"] = (results["similarity"] * 100).round(1)

    # Dedupe after taking many candidates
    results = results.drop_duplicates(subset=["phone_brand", "phone_model"]).head(top_n)

    # If still < top_n, final fallback: expand to full df (keep only budget if exists)
    if len(results) < top_n:
        fallback_df = df.copy()
        if price_max is not None:
            fallback_df = fallback_df[fallback_df["price_USD"] <= price_max]
        if fallback_df.empty:
            fallback_df = df.copy()

        positions_fb = [index_to_pos[i] for i in fallback_df.index]
        X_fb = X_all_matrix[positions_fb, :].astype(float)
        sims_fb = cosine_similarity_matrix(X_fb, user_vec)

        k_fb = min(len(fallback_df), max(top_n * 20, 50))
        top_fb = np.argsort(-sims_fb)[:k_fb]

        fb = fallback_df.iloc[top_fb].copy()
        fb["similarity"] = sims_fb[top_fb]
        fb["ui_score"] = (fb["similarity"] * 100).round(1)

        fb = fb.drop_duplicates(subset=["phone_brand", "phone_model"]).head(top_n)

        results = fb

    # Human-readable "why"
    def _safe_int_series(s):
        return pd.to_numeric(s, errors="coerce").fillna(0).astype(int)

    results["why"] = (
        "Price $" + _safe_int_series(results["price_USD"]).astype(str)
        + ", RAM " + _safe_int_series(results["ram"]).astype(str) + "GB"
        + ", Storage " + _safe_int_series(results["storage"]).astype(str) + "GB"
        + ", BackCam " + _safe_int_series(results["camera_back_mp"]).astype(str) + "MP"
        + ", Battery " + _safe_int_series(results["BATTERY"]).astype(str) + "mAh"
        # + ", 5G " + results["5G_support"].map({1: "Yes", 0: "No"}).fillna("Unknown")
    )

    cols = [
        "phone_brand", "phone_model", "price_USD",
        "ram", "storage", "camera_back_mp", "camera_front_mp",
        "BATTERY", "Display_Size", "Weight", "Year", "5G_support",
        "Chipset", "similarity", "ui_score", "why"
    ]
    # Ensure all cols exist
    cols = [c for c in cols if c in results.columns]
    return results[cols]
