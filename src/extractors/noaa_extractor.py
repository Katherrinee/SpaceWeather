import requests
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class NOAAExtractor:
    def __init__(self):
        self.base_url = "https://services.swpc.noaa.gov/json"
    
    def get_sunspot_regions(self):
        """Получаем данные о солнечных регионах из solar_regions.json"""
        try:
            url = f"{self.base_url}/solar_regions.json"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Retrieved {len(data)} solar regions")
            
            # Создаем DataFrame
            df = pd.DataFrame(data)
            
            # Переименовываем колонки для удобства
            column_mapping = {
                'observed_date': 'date',  # Теперь эта колонка будет в базе
                'region': 'region_number', 
                'latitude': 'latitude',
                'longitude': 'longitude',
                'area': 'area',
                'spot_class': 'spot_class',
                'number_spots': 'spots_count',
                'mag_class': 'magnetic_class',
                'c_flare_probability': 'c_flare_prob',
                'm_flare_probability': 'm_flare_prob', 
                'x_flare_probability': 'x_flare_prob'
            }
            
            # Выбираем только нужные колонки
            available_columns = [col for col in column_mapping.keys() if col in df.columns]
            df = df[available_columns].rename(columns=column_mapping)
            
            # Преобразуем дату в правильный формат
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
            
            # Добавляем timestamp
            df['timestamp'] = pd.Timestamp.now()
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting solar regions: {e}")
            return pd.DataFrame()
    
    def get_solar_probabilities(self):
        """Получаем вероятности солнечных вспышек"""
        try:
            url = f"{self.base_url}/solar_probabilities.json"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Retrieved {len(data)} probability records")
            
            df = pd.DataFrame(data)
            
            # Переименовываем колонки
            column_mapping = {
                'date': 'date',
                'c_class_1_day': 'c_flare_1d',
                'm_class_1_day': 'm_flare_1d',
                'x_class_1_day': 'x_flare_1d'
            }
            
            available_columns = [col for col in column_mapping.keys() if col in df.columns]
            df = df[available_columns].rename(columns=column_mapping)
            
            # Преобразуем дату
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
            
            df['timestamp'] = pd.Timestamp.now()
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting solar probabilities: {e}")
            return pd.DataFrame()
    
    def get_solar_flux(self):
        """Получаем данные о солнечном потоке"""
        try:
            url = f"{self.base_url}/f107_cm_flux.json"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Retrieved {len(data)} flux records")
            
            df = pd.DataFrame(data)
            
            # Переименовываем колонки
            if 'time_tag' in df.columns:
                df['time_tag'] = pd.to_datetime(df['time_tag'])
            
            # Берем только последние 30 дней
            if not df.empty:
                df = df.head(90)
            
            df['timestamp'] = pd.Timestamp.now()
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting solar flux: {e}")
            return pd.DataFrame()