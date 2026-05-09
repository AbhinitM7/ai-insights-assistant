import logging
import pandas as pd
import os
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class CSVTool:
    def __init__(self):
        self.dataframes = {}
        self._load_csvs()

    def _load_csvs(self):
        csv_dir = settings.csv_data_dir
        if not os.path.exists(csv_dir):
            return
        for fname in os.listdir(csv_dir):
            if fname.endswith(".csv"):
                key = fname.replace(".csv", "")
                try:
                    df = pd.read_csv(os.path.join(csv_dir, fname))
                    self.dataframes[key] = df
                    logger.info(f"Loaded CSV: {fname} ({len(df)} rows)")
                except Exception as e:
                    logger.error(f"Failed to load {fname}: {e}")

    def get_summary(self, dataset: str) -> dict:
        if dataset not in self.dataframes:
            return {"error": f"Dataset '{dataset}' not found",
                    "available": list(self.dataframes.keys())}
        df = self.dataframes[dataset]
        return {
            "dataset": dataset,
            "rows": len(df),
            "columns": list(df.columns),
            "sample": df.head(5).fillna("").to_dict(orient="records")
        }

    def query_top(self, dataset: str, sort_by: str,
                  top_n: int = 10, ascending: bool = False) -> dict:
        if dataset not in self.dataframes:
            return {"error": f"Dataset '{dataset}' not found"}
        df = self.dataframes[dataset]
        if sort_by not in df.columns:
            return {"error": f"Column '{sort_by}' not found in {dataset}"}
        result = df.sort_values(sort_by, ascending=ascending).head(top_n)
        return {
            "dataset": dataset,
            "sort_by": sort_by,
            "rows": result.fillna("").to_dict(orient="records")
        }

    def filter_data(self, dataset: str, filters: dict) -> dict:
        if dataset not in self.dataframes:
            return {"error": f"Dataset '{dataset}' not found"}
        df = self.dataframes[dataset].copy()
        try:
            for col, val in filters.items():
                if col in df.columns:
                    df = df[df[col].astype(str).str.lower() == str(val).lower()]
            return {
                "dataset": dataset,
                "rows": df.fillna("").to_dict(orient="records"),
                "count": len(df)
            }
        except Exception as e:
            return {"error": str(e)}

    def get_available_datasets(self) -> list:
        return list(self.dataframes.keys())