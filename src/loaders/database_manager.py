import sqlite3
import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path="data/space_weather.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Инициализация базы данных"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблица для солнечных регионов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS solar_regions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                region_number INTEGER,
                latitude REAL,
                longitude REAL,
                area REAL,
                spot_class TEXT,
                spots_count INTEGER,
                magnetic_class TEXT,
                c_flare_prob REAL,
                m_flare_prob REAL, 
                x_flare_prob REAL,
                timestamp DATETIME
            )
        ''')
        
        # Таблица для вероятностей вспышек
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS flare_probabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                c_flare_1d REAL,
                m_flare_1d REAL,
                x_flare_1d REAL,
                timestamp DATETIME
            )
        ''')
        
        # Таблица для солнечного потока
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS solar_flux (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                time_tag DATETIME,
                flux REAL,
                ninety_day_mean REAL,
                timestamp DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized")
    
    def _convert_timestamps(self, df):
        """Конвертирует Timestamp колонки в строки для SQLite"""
        df_copy = df.copy()
        
        for column in df_copy.columns:
            if pd.api.types.is_datetime64_any_dtype(df_copy[column]):
                df_copy[column] = df_copy[column].dt.strftime('%Y-%m-%d %H:%M:%S')
        
        return df_copy
    
    def save_solar_regions(self, df):
        """Сохранение данных о солнечных регионах"""
        if df.empty:
            logger.warning("No solar regions data to save")
            return
        
        conn = sqlite3.connect(self.db_path)
        
        # Конвертируем Timestamp колонки
        df_converted = self._convert_timestamps(df)
        
        # Убедимся, что у нас есть только существующие колонки
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(solar_regions)")
        table_columns = [column[1] for column in cursor.fetchall()]
        
        # Оставляем только колонки, которые есть в таблице
        columns_to_save = [col for col in df_converted.columns if col in table_columns]
        df_to_save = df_converted[columns_to_save]
        
        # Сохраняем в базу
        df_to_save.to_sql('solar_regions', conn, if_exists='append', index=False)
        
        # Проверяем сохранение
        count = pd.read_sql("SELECT COUNT(*) as count FROM solar_regions", conn)['count'][0]
        logger.info(f"Saved {len(df_to_save)} solar regions. Total in DB: {count}")
        
        conn.close()
    
    def save_flare_probabilities(self, df):
        """Сохранение вероятностей вспышек"""
        if df.empty:
            logger.warning("No flare probabilities data to save")
            return
        
        conn = sqlite3.connect(self.db_path)
        
        # Конвертируем Timestamp колонки
        df_converted = self._convert_timestamps(df)
        
        # Убедимся, что у нас есть только существующие колонки
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(flare_probabilities)")
        table_columns = [column[1] for column in cursor.fetchall()]
        
        # Оставляем только колонки, которые есть в таблице
        columns_to_save = [col for col in df_converted.columns if col in table_columns]
        df_to_save = df_converted[columns_to_save]
        
        # Удаляем старые записи для тех же дат
        if 'date' in df_to_save.columns:
            dates = df_to_save['date'].tolist()
            placeholders = ','.join(['?'] * len(dates))
            cursor.execute(f"DELETE FROM flare_probabilities WHERE date IN ({placeholders})", dates)
        
        df_to_save.to_sql('flare_probabilities', conn, if_exists='append', index=False)
        
        count = pd.read_sql("SELECT COUNT(*) as count FROM flare_probabilities", conn)['count'][0]
        logger.info(f"Saved {len(df_to_save)} probability records. Total in DB: {count}")
        
        conn.close()
    
    def save_solar_flux(self, df):
        """Сохранение данных о солнечном потоке"""
        if df.empty:
            logger.warning("No solar flux data to save")
            return
        
        conn = sqlite3.connect(self.db_path)
        
        # Конвертируем Timestamp колонки
        df_converted = self._convert_timestamps(df)
        
        # Убедимся, что у нас есть только существующие колонки
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(solar_flux)")
        table_columns = [column[1] for column in cursor.fetchall()]
        
        # Оставляем только колонки, которые есть в таблице
        columns_to_save = [col for col in df_converted.columns if col in table_columns]
        df_to_save = df_converted[columns_to_save]
        
        df_to_save.to_sql('solar_flux', conn, if_exists='append', index=False)
        
        count = pd.read_sql("SELECT COUNT(*) as count FROM solar_flux", conn)['count'][0]
        logger.info(f"Saved {len(df_to_save)} flux records. Total in DB: {count}")
        
        conn.close()
    
    def get_table_counts(self):
        """Получение количества записей в таблицах"""
        conn = sqlite3.connect(self.db_path)
        
        counts = {}
        tables = ['solar_regions', 'flare_probabilities', 'solar_flux']
        
        for table in tables:
            count = pd.read_sql(f"SELECT COUNT(*) as count FROM {table}", conn)['count'][0]
            counts[table] = count
        
        conn.close()
        return counts
    
    def recreate_database(self):
        """Пересоздание базы данных (если нужно исправить структуру)"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
            logger.info("Removed old database")
        
        self._init_database()
        logger.info("Database recreated with updated structure")