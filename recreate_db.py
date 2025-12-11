#!/usr/bin/env python3
"""
Скрипт для пересоздания базы данных
"""
import logging
from src.loaders.database_manager import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    logger.info("🔧 Recreating database...")
    db_manager = DatabaseManager()
    db_manager.recreate_database()
    logger.info("✅ Database recreated successfully!")

if __name__ == "__main__":
    main()