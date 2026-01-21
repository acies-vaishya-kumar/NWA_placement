

import yaml
from src.ingestion.gsheet_ingestor import GoogleSheetIngestor

# ----------------------------
# Pipeline runner
# ----------------------------
def run():
    with open("configs/ingestion.yaml", "r") as f:
        config = yaml.safe_load(f)

    gs_cfg = config["ingestion"]["google_sheets"]

    ingestor = GoogleSheetIngestor(
        spreadsheet_id=gs_cfg["spreadsheet_id"],
        credentials_path=gs_cfg["credentials_path"]
    )

    print("Available tabs in Google Sheet:")
    print(ingestor.list_tabs())

    dfs = ingestor.read_multiple_tabs(gs_cfg["tabs"])

    return dfs


# ----------------------------
# INTERACTIVE MODE SUPPORT
# ----------------------------
# When run in VS Code / Jupyter interactive,
# these variables become directly usable
dfs = run()

df_top = dfs["top_sheet"]
df_consolidated = dfs["consolidated"]

print("Top sheet rows:", len(df_top))
print("Consolidated rows:", len(df_consolidated))

#dhana