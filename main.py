import os
import re
import sys
import pandas as pd
import click
from datetime import datetime
from sqlalchemy import create_engine, text
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Настройка кодировки для Windows консоли
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

load_dotenv()

# Настройки Google API
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
SPREADSHEET_ID = '1AXGsVD1Dp4YfuKdaSfT5SY0detbbDmmMBzJXsLG7-30'
SHEET_NAME = 'Тест'

DB_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost:5433/test_db')

class GoogleSheetsClient:
    def __init__(self, credentials_path='credentials.json'):
        self.credentials_path = credentials_path
        self.creds = None
        self._authenticate()

    def _authenticate(self):
        if os.path.exists('token.json'):
            self.creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    self.creds.refresh(Request())
                except Exception:
                    self.creds = None
            
            if not self.creds:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            with open('token.json', 'w') as token:
                token.write(self.creds.to_json())

    def get_sheet_data(self, spreadsheet_id, range_name):
        service = build('sheets', 'v4', credentials=self.creds)
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
        values = result.get('values', [])
        return pd.DataFrame(values[1:], columns=values[0]) if values else pd.DataFrame()

def clean_contract_number(contract_str):
    if pd.isna(contract_str) or not isinstance(contract_str, str):
        return contract_str
    match = re.search(r'^([^\s\-]+)', contract_str)
    return match.group(1) if match else contract_str

def process_data(df, sheet_name):
    df = df.copy()
    df['sheet_name'] = sheet_name
    contract_col = next((col for col in df.columns if 'договор' in col.lower()), None)
    if contract_col:
        df[contract_col] = df[contract_col].apply(clean_contract_number)
    cols_to_drop = [col for col in df.columns if 'категория' in col.lower()]
    df = df.drop(columns=cols_to_drop)
    df['inserted_at'] = datetime.now()
    return df

@click.group()
def cli():
    pass

@cli.command()
@click.option('--spreadsheet_id', default=SPREADSHEET_ID)
@click.option('--sheet_name', default=SHEET_NAME)
def upload(spreadsheet_id, sheet_name):
    click.echo("Начинаю процесс выгрузки...")
    try:
        client = GoogleSheetsClient()
        df = client.get_sheet_data(spreadsheet_id, sheet_name)
        if df.empty:
            click.echo("Данные не найдены.")
            return

        click.echo(f"Получено {len(df)} строк. Обработка...")
        
        date_col = next((col for col in df.columns if 'дата' in col.lower()), None)
        if date_col:
            df = df.dropna(subset=[date_col])
            df = df[df[date_col].astype(str).str.strip() != '']
            
            df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
            df = df.dropna(subset=[date_col])
            
            target_date_str = '2026-03-01'
            target_date = pd.to_datetime(target_date_str).date()
            
            df_to_upload = df[df[date_col].dt.date == target_date]

            if df_to_upload.empty:
                click.echo(f"В исходных данных нет записей за {target_date_str}.")
                available = sorted(df[date_col].dt.date.unique().astype(str))
                click.echo(f"Доступные даты в таблице: {available[:10]}")
                return

            df_to_upload = process_data(df_to_upload, sheet_name)

            engine = create_engine(DB_URL)
            table_name = sheet_name.lower()

            with engine.connect() as conn:
                try:
                    conn.execute(text(f"DELETE FROM {table_name} WHERE DATE({date_col}) = :d"), {"d": target_date_str})
                    conn.commit()
                    click.echo(f"Старые данные за {target_date_str} удалены.")
                except Exception:
                    pass

            df_to_upload.to_sql(table_name, engine, if_exists='append', index=False)
            click.echo(f"Загружено {len(df_to_upload)} строк за {target_date_str}.")
        else:
            df_processed = process_data(df, sheet_name)
            engine = create_engine(DB_URL)
            df_processed.to_sql(sheet_name.lower(), engine, if_exists='append', index=False)
            click.echo("Загружены все данные (колонка даты не найдена).")

        click.echo("Выгрузка успешно завершена!")
        
    except Exception as e:
        click.echo(f"Ошибка: {repr(e)}")

if __name__ == '__main__':
    cli()
