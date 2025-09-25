"""
Configuración de conexión a base de datos con SQLModel
Modern async database connections with SQLAlchemy 2.0
"""

from typing import Generator, Optional
from sqlmodel import SQLModel, Session, create_engine, select
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.pool import QueuePool
import logging
import time

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Global engine instance
_engine: Optional[Engine] = None

def create_db_engine() -> Engine:
    """Create database engine with proper configuration"""
    settings = get_settings()
    
    # Configure engine based on database type
    if settings.database_url.startswith("sqlite"):
        # SQLite configuration
        engine = create_engine(
            settings.database_url,
            echo=settings.db_echo,
            connect_args={"check_same_thread": False}  # SQLite specific
        )
    else:
        # PostgreSQL configuration
        engine = create_engine(
            settings.database_url,
            echo=settings.db_echo,
            poolclass=QueuePool,
            pool_size=settings.db_pool_size,
            max_overflow=settings.db_max_overflow,
            pool_pre_ping=True,  # Verify connections before use
            pool_recycle=3600,   # Recreate connections every hour
            connect_args={
                "sslmode": "require" if settings.is_production else "prefer",
                "connect_timeout": 30,
                "application_name": "dropi-validacion-api"
            }
        )
    
    # Log only critical slow queries in production
    if settings.is_development:
        @event.listens_for(engine, "before_cursor_execute")
        def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            context._query_start_time = time.time()
        
        @event.listens_for(engine, "after_cursor_execute") 
        def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            total = time.time() - context._query_start_time
            if total > 2.0:  # Only log very slow queries in production (2+ seconds)
                logger.error(f"CRITICAL slow query ({total:.3f}s): {statement[:100]}...")
    
    return engine

def get_engine() -> Engine:
    """Get database engine (singleton pattern)"""
    global _engine
    if _engine is None:
        _engine = create_db_engine()
    return _engine

def get_session() -> Generator[Session, None, None]:
    """
    Dependency para obtener sesiones de base de datos
    Para usar con FastAPI Depends()
    """
    engine = get_engine()
    with Session(engine) as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

def init_db() -> None:
    """
    Inicializar base de datos y crear tablas
    Solo crea tablas, no ejecuta migraciones
    """
    try:
        engine = get_engine()
        
        # Importar todos los modelos para que SQLModel los registre
        from app.models.submission import Submission, DropiUser, FieldResponse
        # from app.models.user import User  # Pendiente de crear
        
        # Crear todas las tablas
        SQLModel.metadata.create_all(engine)
        
        logger.info("Database tables created successfully")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise

def check_db_connection() -> bool:
    """
    Verificar conectividad con la base de datos
    Útil para health checks
    """
    try:
        engine = get_engine()
        with Session(engine) as session:
            # Simple query para verificar conexión
            session.execute(select(1))
            return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False

async def get_db_health() -> dict:
    """
    Health check detallado de la base de datos
    Para endpoints de monitoreo
    """
    try:
        engine = get_engine()
        
        with Session(engine) as session:
            # Check basic connectivity
            session.execute(select(1))
            
            # Get pool status (conditional for different pool types)
            pool = engine.pool
            pool_status = {}
            try:
                if hasattr(pool, 'size'):
                    pool_status["size"] = getattr(pool, 'size')()
                if hasattr(pool, 'checkedin'):
                    pool_status["checked_in"] = getattr(pool, 'checkedin')()
                if hasattr(pool, 'checkedout'):
                    pool_status["checked_out"] = getattr(pool, 'checkedout')()
                if hasattr(pool, 'overflow'):
                    pool_status["overflow"] = getattr(pool, 'overflow')()
            except Exception:
                pool_status["error"] = "Pool status unavailable"
            
            return {
                "status": "healthy",
                "connection": "active",
                "pool": pool_status,
                "database": get_settings().postgres_db
            }
            
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "connection": "failed"
        }

# Context manager para transacciones manuales
class DatabaseTransaction:
    """Context manager para transacciones manuales con rollback automático"""
    
    def __init__(self):
        self.session: Optional[Session] = None
    
    def __enter__(self) -> Session:
        engine = get_engine()
        self.session = Session(engine)
        return self.session
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Error occurred, rollback
            if self.session:
                self.session.rollback()
        else:
            # Success, commit
            if self.session:
                self.session.commit()
        
        if self.session:
            self.session.close()

# Utility functions
def execute_raw_sql(query: str, params: Optional[dict] = None) -> list:
    """
    Ejecutar SQL raw cuando SQLModel no sea suficiente
    Usar con precaución
    """
    engine = get_engine()
    with Session(engine) as session:
        from sqlalchemy import text
        result = session.execute(text(query), params or {})
        return list(result.fetchall())

def get_table_info(table_name: str) -> dict:
    """
    Obtener información de una tabla específica
    Útil para debugging y migraciones
    """
    query = """
        SELECT column_name, data_type, is_nullable, column_default
        FROM information_schema.columns
        WHERE table_name = :table_name
        ORDER BY ordinal_position;
    """
    
    try:
        rows = execute_raw_sql(query, {"table_name": table_name})
        return {
            "table": table_name,
            "columns": [
                {
                    "name": row[0],
                    "type": row[1], 
                    "nullable": row[2] == "YES",
                    "default": row[3]
                }
                for row in rows
            ]
        }
    except Exception as e:
        logger.error(f"Error getting table info for {table_name}: {e}")
        return {"table": table_name, "error": str(e)}