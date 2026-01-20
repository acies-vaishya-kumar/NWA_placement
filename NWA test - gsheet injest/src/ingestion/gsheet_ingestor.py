import pandas as pd
import gspread
from google.oauth2.service_account import Credentials


class GoogleSheetIngestor:
    def __init__(self, spreadsheet_id: str, credentials_path: str):
        scopes = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
        creds = Credentials.from_service_account_file(credentials_path, scopes=scopes)

        self.client = gspread.authorize(creds)
        self.sheet = self.client.open_by_key(spreadsheet_id)

    def list_tabs(self):
        return [ws.title for ws in self.sheet.worksheets()]

    def _make_unique_headers(self, headers):
        seen = {}
        new_headers = []

        for h in headers:
            h = h.strip() if h else "unnamed"
            if h in seen:
                seen[h] += 1
                new_headers.append(f"{h}_{seen[h]}")
            else:
                seen[h] = 0
                new_headers.append(h)

        return new_headers

    def read_tab(self, tab_name: str) -> pd.DataFrame:
        ws = self.sheet.worksheet(tab_name)

        values = ws.get_all_values()

        raw_headers = values[0]
        data = values[1:]

        headers = self._make_unique_headers(raw_headers)

        df = pd.DataFrame(data, columns=headers)
        return df

    def read_multiple_tabs(self, tabs_config: dict) -> dict:
        dfs = {}
        available_tabs = self.list_tabs()

        for sheet_tab, cfg in tabs_config.items():
            if sheet_tab not in available_tabs:
                raise ValueError(
                    f"Sheet tab '{sheet_tab}' not found. Available: {available_tabs}"
                )

            df = self.read_tab(sheet_tab)
            dfs[cfg["logical_name"]] = df

        return dfs
