import pandas as pd
import logging

logger = logging.getLogger(__name__)

class DataCleaner:
    def clean_sunspot_regions(self, df):
        """Очистка данных о солнечных регионах с мягкой фильтрацией"""
        if df.empty:
            return df
        
        clean_df = df.copy()
        
        original_count = len(clean_df)
        
        # МЯГКАЯ ФИЛЬТРАЦИЯ: удаляем только совсем некорректные данные
        clean_df = self._soft_filter_sunspots(clean_df)
        
        # Преобразуем числовые колонки
        numeric_columns = ['region_number', 'latitude', 'longitude', 'area', 'spots_count']
        for col in numeric_columns:
            if col in clean_df.columns:
                clean_df[col] = pd.to_numeric(clean_df[col], errors='coerce')
        
        # Преобразуем вероятности
        prob_columns = ['c_flare_prob', 'm_flare_prob', 'x_flare_prob']
        for col in prob_columns:
            if col in clean_df.columns:
                clean_df[col] = pd.to_numeric(clean_df[col], errors='coerce') / 100  # Конвертируем проценты
        
        # Заполняем пропуски нулями (вместо удаления)
        clean_df = clean_df.fillna(0)
        
        # Логируем только если что-то отфильтровалось
        filtered_count = original_count - len(clean_df)
        if filtered_count > 0:
            logger.info(f"Soft filtered {filtered_count} invalid records from {original_count} total")
        
        logger.info(f"Cleaned {len(clean_df)} sunspot regions")
        return clean_df
    
    def _soft_filter_sunspots(self, df):
        """Мягкая фильтрация - удаляем только совсем плохие данные"""
        if df.empty:
            return df
        
        filtered_df = df.copy()
        
        # 1. Удаляем записи с полностью отсутствующими координатами
        if 'latitude' in filtered_df.columns and 'longitude' in filtered_df.columns:
            coord_mask = filtered_df['latitude'].notna() & filtered_df['longitude'].notna()
            filtered_df = filtered_df[coord_mask]
        
        # 2. Удаляем записи с нулевым номером региона
        if 'region_number' in filtered_df.columns:
            region_mask = pd.to_numeric(filtered_df['region_number'], errors='coerce') != 0
            filtered_df = filtered_df[region_mask]
        
        # НЕ фильтруем по area=0 и spots_count=0, так как это валидные данные!
        # Маленькие области и регионы с 1 пятном - это нормально
        
        return filtered_df
    
    def clean_probabilities(self, df):
        """Очистка данных о вероятностях"""
        if df.empty:
            return df
        
        clean_df = df.copy()
        
        # Преобразуем дату
        if 'date' in clean_df.columns:
            clean_df['date'] = pd.to_datetime(clean_df['date'])
        
        # Преобразуем вероятности
        prob_columns = ['c_flare_1d', 'm_flare_1d', 'x_flare_1d']
        for col in prob_columns:
            if col in clean_df.columns:
                clean_df[col] = pd.to_numeric(clean_df[col], errors='coerce')
        
        clean_df = clean_df.fillna(0)
        
        logger.info(f"Cleaned {len(clean_df)} probability records")
        return clean_df
    
    def get_cleaning_report(self, original_df, cleaned_df, data_type="sunspots"):
        """Простой отчет об очистке"""
        filtered = len(original_df) - len(cleaned_df)
        if filtered > 0:
            return f"Filtered {filtered} invalid {data_type} records"
        return f"No filtering needed for {data_type}"