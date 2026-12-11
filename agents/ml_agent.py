"""
ML Agent — K-Nearest Neighbors մոդել
Աշխատանքային հոսք:
1. Dataset-ը load է անում (perfumes.csv)
2. Նոտաները վերածում է feature vector-ի (TF-IDF style)
3. KNN-ով գտնում է top-5 մոտ օծանելիքները
4. Expert Agent-ի profile-ի հիման վրա ֆիլտրում
"""

import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MultiLabelBinarizer
import joblib
import os
import ast


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "perfumes.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "knn_model.pkl")
MLB_PATH = os.path.join(BASE_DIR, "models", "mlb.pkl")
DF_PATH = os.path.join(BASE_DIR, "models", "df_clean.pkl")


def _parse_notes(val):
    """CSV-ից notes-ը parse անել (կարող է լինել string կամ list)"""
    if pd.isna(val) or val == "":
        return []
    if isinstance(val, list):
        return [str(n).strip().lower() for n in val if n]
    val = str(val).strip()
    # Try Python list format
    if val.startswith("["):
        try:
            parsed = ast.literal_eval(val)
            return [str(n).strip().lower() for n in parsed if n]
        except Exception:
            pass
    # Comma-separated
    return [n.strip().lower() for n in val.split(",") if n.strip()]


class MLAgent:
    """
    ML Agent — KNN հիման վրա օծանելիք առաջարկող
    """

    def __init__(self):
        self.model = None
        self.mlb = None
        self.df = None
        self._load_or_train()

    def _load_or_train(self):
        """Load existing model or train a new one"""
        os.makedirs(os.path.join(BASE_DIR, "models"), exist_ok=True)

        if os.path.exists(MODEL_PATH) and os.path.exists(MLB_PATH) and os.path.exists(DF_PATH):
            print("[MLAgent] Loading existing model...")
            self.model = joblib.load(MODEL_PATH)
            self.mlb = joblib.load(MLB_PATH)
            self.df = joblib.load(DF_PATH)
        else:
            print("[MLAgent] Training new model...")
            self._train()

    def _train(self):
        """CSV-ից train անել KNN մոդելը"""
        # Try different encodings — Kaggle CSV-ներն ունեն տարբեր encoding
        for enc in ["utf-8", "latin-1", "cp1252", "iso-8859-1"]:
            try:
                df = pd.read_csv(DATA_PATH, encoding=enc)
                print(f"[MLAgent] CSV loaded with encoding: {enc}")
                break
            except (UnicodeDecodeError, Exception):
                continue
        else:
            raise ValueError("Could not read CSV with any encoding. Check the file.")

        # Normalize column names
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

        # Find notes column (dataset-ը կարող է տարբեր անուններ ունենալ)
        notes_col = None
        for candidate in ["notes", "top_notes", "main_notes", "ingredients", "accords"]:
            if candidate in df.columns:
                notes_col = candidate
                break

        if notes_col is None:
            # Combine all text columns that might have notes
            text_cols = [c for c in df.columns if "note" in c or "accord" in c or "ingredient" in c]
            if text_cols:
                df["notes_combined"] = df[text_cols].apply(
                    lambda row: ",".join([str(v) for v in row if pd.notna(v)]), axis=1
                )
                notes_col = "notes_combined"
            else:
                raise ValueError(f"Notes column not found. Available columns: {list(df.columns)}")

        # Parse notes
        df["notes_list"] = df[notes_col].apply(_parse_notes)

        # Remove rows with empty notes
        df = df[df["notes_list"].apply(len) > 0].copy()
        df = df.reset_index(drop=True)

        # Find name and brand columns
        name_col = next((c for c in df.columns if c in ["name", "perfume", "title", "perfume_name"]), None)
        brand_col = next((c for c in df.columns if c in ["brand", "house", "designer", "manufacturer"]), None)
        gender_col = next((c for c in df.columns if c in ["gender", "for", "sex", "target"]), None)

        # Build feature matrix with MultiLabelBinarizer
        self.mlb = MultiLabelBinarizer()
        X = self.mlb.fit_transform(df["notes_list"])

        # Train KNN
        self.model = NearestNeighbors(n_neighbors=10, metric="cosine", algorithm="brute")
        self.model.fit(X)

        # Save clean dataframe
        df_save = df.copy()
        if name_col:
            df_save["_name"] = df[name_col]
        else:
            df_save["_name"] = "Unknown Perfume"

        if brand_col:
            df_save["_brand"] = df[brand_col]
        else:
            df_save["_brand"] = ""

        if gender_col:
            df_save["_gender"] = df[gender_col]
        else:
            df_save["_gender"] = "Unisex"

        self.df = df_save

        # Save models
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.mlb, MLB_PATH)
        joblib.dump(self.df, DF_PATH)
        print(f"[MLAgent] Trained on {len(df)} perfumes. Model saved.")

    def recommend(self, expert_profile: dict, top_n: int = 5) -> list:
        """
        Expert Agent-ի profile-ի հիման վրա top-N օծանելիք գտնել
        
        Args:
            expert_profile: ExpertAgent.analyze_choices()-ի արդյունք
            top_n: քանի օծանելիք վերադարձնել
        
        Returns:
            list of dicts: [{"name", "brand", "notes", "similarity_pct"}, ...]
        """
        search_keywords = expert_profile.get("search_keywords", [])
        primary_family = expert_profile.get("primary_family", "floral")

        # Ստեղծել query vector — expert-ի keywords-ից
        query_notes = search_keywords + [primary_family]

        # Ստուգել MLBinarizer-ն ճանաչո՞ւմ է այս notes-երը
        known_classes = set(self.mlb.classes_)
        filtered_notes = [n for n in query_notes if n in known_classes]

        if not filtered_notes:
            # Fallback — ամբողջ classes-ից փնտրել հարակից
            filtered_notes = [c for c in known_classes
                              if any(kw in c for kw in search_keywords)][:5]

        if not filtered_notes:
            # Ultimate fallback — random sample
            filtered_notes = list(known_classes)[:5]

        # Query vector
        query_df = pd.DataFrame([[filtered_notes]], columns=["notes_list"])
        query_vec = self.mlb.transform(query_df["notes_list"])

        # KNN search
        distances, indices = self.model.kneighbors(query_vec, n_neighbors=min(top_n + 5, len(self.df)))

        results = []
        seen_names = set()

        for dist, idx in zip(distances[0], indices[0]):
            row = self.df.iloc[idx]
            name = str(row.get("_name", "Unknown"))
            brand = str(row.get("_brand", ""))
            gender = str(row.get("_gender", ""))
            notes_list = row.get("notes_list", [])

            if name in seen_names or name == "Unknown":
                continue
            seen_names.add(name)

            similarity_pct = round((1 - dist) * 100, 1)

            results.append({
                "name": name,
                "brand": brand,
                "gender": gender,
                "notes": notes_list[:8],  # top 8 notes
                "similarity_pct": similarity_pct
            })

            if len(results) >= top_n:
                break

        return results
