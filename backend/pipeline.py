import pandas as pd
import duckdb
import ydata_profiling
from pathlib import Path
import asyncio
from typing import List, Callable, Dict, Any
import json

class DataProcessor:
    def __init__(self):
        self.dataframes = {}
        self.db = duckdb.connect(":memory:")
        self.profiling_reports = {}
        
    async def process_files(
        self,
        file_paths: List[str],
        progress_callback: Callable[[float], None]
    ):
        """Process multiple data files with progress reporting (incremental)"""
        start_idx = len(self.dataframes)
        total_files = len(file_paths)
        for idx, file_path in enumerate(file_paths):
            try:
                progress = (idx / total_files) * 100
                await self._report_progress(progress, progress_callback)
                df = self._load_file(file_path)
                df.attrs['source_file'] = Path(file_path).stem
                clean_df = await self._clean_data(df, progress_callback)
                profile = ydata_profiling.ProfileReport(
                    clean_df,
                    title=f"Profile Report - {Path(file_path).name}",
                    minimal=True
                )
                table_name = f"table_{start_idx+idx}"
                self.dataframes[table_name] = clean_df
                self.db.register(table_name, clean_df)
                self.profiling_reports[table_name] = profile.to_json()
            except Exception as e:
                await self._report_error(str(e), progress_callback)
                continue
        await self._report_progress(100, progress_callback)
    
    def _load_file(self, file_path: str) -> pd.DataFrame:
        """Load data file based on extension"""
        ext = Path(file_path).suffix.lower()
        
        if ext == '.csv':
            return pd.read_csv(file_path)
        elif ext in ['.xls', '.xlsx']:
            return pd.read_excel(file_path)
        elif ext == '.parquet':
            return pd.read_parquet(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    
    async def _clean_data(
        self,
        df: pd.DataFrame,
        progress_callback: Callable[[float], None]
    ) -> pd.DataFrame:
        """Clean and preprocess the dataframe"""
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Handle missing values
        for column in df.columns:
            if df[column].dtype in ['int64', 'float64']:
                df[column].fillna(df[column].mean(), inplace=True)
            else:
                df[column].fillna(df[column].mode()[0], inplace=True)
        
        # Convert date columns
        for column in df.columns:
            try:
                if df[column].dtype == 'object':
                    pd.to_datetime(df[column], errors='raise')
                    df[column] = pd.to_datetime(df[column])
            except:
                continue
        
        return df
    
    async def _report_progress(
        self,
        progress: float,
        callback: Callable[[float], None]
    ):
        """Report progress via callback"""
        await callback(progress)
    
    async def _report_error(
        self,
        error: str,
        callback: Callable[[float], None]
    ):
        """Report error via callback"""
        await callback({
            "type": "error",
            "message": error
        })
    
    def get_current_data(self) -> Dict[str, Any]:
        """Get current data state for AI queries"""
        return {
            "tables": {
                name: {
                    "schema": df.dtypes.to_dict(),
                    "sample": df.head().to_dict()
                }
                for name, df in self.dataframes.items()
            }
        }
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get summary of all loaded data, including possible keys/correlations"""
        summary = {}
        # Map table_name to title
        table_titles = {}
        for name, df in self.dataframes.items():
            if hasattr(df, 'attrs') and 'source_file' in df.attrs:
                table_titles[name] = df.attrs['source_file']
            else:
                table_titles[name] = name
        # Detect possible keys/correlations
        correlations = self._detect_correlations()
        for name, df in self.dataframes.items():
            title = table_titles[name]
            # Corrige nomes das tabelas nas correlações
            corr_list = []
            for corr in correlations.get(name, []):
                corr_copy = corr.copy()
                corr_copy['table'] = table_titles.get(corr['table'], corr['table'])
                corr_list.append(corr_copy)
            summary[name] = {
                "title": title,
                "rows": len(df),
                "columns": list(df.columns),
                "profile": self.profiling_reports.get(name, {}),
                "correlations": corr_list
            }
        return {"tables": summary}

    def _detect_correlations(self) -> Dict[str, list]:
        """Detect possible keys/correlations between tables"""
        result = {name: [] for name in self.dataframes}
        tables = list(self.dataframes.items())
        for i, (name_a, df_a) in enumerate(tables):
            for j, (name_b, df_b) in enumerate(tables):
                if i >= j:
                    continue
                # Check for columns with same name and similar values
                common_cols = set(df_a.columns) & set(df_b.columns)
                for col in common_cols:
                    # Compare unique values
                    vals_a = set(df_a[col].dropna().unique())
                    vals_b = set(df_b[col].dropna().unique())
                    if len(vals_a) > 0 and len(vals_b) > 0:
                        overlap = len(vals_a & vals_b) / min(len(vals_a), len(vals_b))
                        if overlap > 0.5:
                            result[name_a].append({
                                "table": name_b,
                                "column": col,
                                "type": "provável chave para junção",
                                "overlap": round(overlap*100, 1)
                            })
                            result[name_b].append({
                                "table": name_a,
                                "column": col,
                                "type": "provável chave para junção",
                                "overlap": round(overlap*100, 1)
                            })
        return result
    
    def execute_query(self, sql: str) -> pd.DataFrame:
        """Execute SQL query using DuckDB"""
        return self.db.execute(sql).df()