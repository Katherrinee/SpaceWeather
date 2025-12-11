import logging
from src.extractors.noaa_extractor import NOAAExtractor
from src.transformers.data_cleaner import DataCleaner
from src.loaders.database_manager import DatabaseManager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_pipeline():
    logger.info("🚀 Starting Space Weather Pipeline")
    
    # Инициализация компонентов
    extractor = NOAAExtractor()
    cleaner = DataCleaner()
    db_manager = DatabaseManager()
    
    try:
        # 1. EXTRACT - Получение данных
        logger.info("📥 Extracting data from NOAA...")
        
        sunspot_data = extractor.get_sunspot_regions()
        probability_data = extractor.get_solar_probabilities() 
        flux_data = extractor.get_solar_flux()
        
        logger.info(f"📊 Extracted: {len(sunspot_data)} regions, {len(probability_data)} probabilities, {len(flux_data)} flux records")
        
        # 2. TRANSFORM - Очистка данных
        logger.info("🔄 Cleaning and transforming data...")
        
        clean_sunspots = cleaner.clean_sunspot_regions(sunspot_data)
        clean_probabilities = cleaner.clean_probabilities(probability_data)
        
        # 3. LOAD - Сохранение в базу данных
        logger.info("💾 Loading data to database...")
        
        db_manager.save_solar_regions(clean_sunspots)
        db_manager.save_flare_probabilities(clean_probabilities)
        db_manager.save_solar_flux(flux_data)
        
        # 4. Показываем результаты
        counts = db_manager.get_table_counts()
        logger.info("📊 Database counts:")
        for table, count in counts.items():
            logger.info(f"   {table}: {count} records")
        
        logger.info("🎉 Pipeline completed successfully!")
        
    except Exception as e:
        logger.error(f"💥 Pipeline failed: {e}")

if __name__ == "__main__":
    run_pipeline()