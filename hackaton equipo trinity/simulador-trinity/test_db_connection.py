"""
Script de prueba para verificar la conexión a la base de datos
Ejecutar: python test_db_connection.py
"""
import asyncio
import sys
from sqlalchemy import text
from app.database import engine, AsyncSessionLocal
from app.models.db_perfil_inversion import PerfilInversionDB


async def test_connection():
    """Probar la conexión a la base de datos"""
    print("🔍 Probando conexión a la base de datos MySQL...")
    
    try:
        async with AsyncSessionLocal() as session:
            # Probar consulta simple
            result = await session.execute(text("SELECT 1"))
            print("✅ Conexión exitosa a MySQL")
            
            # Probar consulta a tabla
            result = await session.execute(text("SELECT VERSION()"))
            version = result.scalar()
            print(f"✅ Versión de MySQL: {version}")
            
            # Listar tablas
            result = await session.execute(text("SHOW TABLES"))
            tables = result.fetchall()
            print(f"\n📋 Tablas en la base de datos ({len(tables)}):")
            for table in tables:
                print(f"   - {table[0]}")
            
            # Contar perfiles de inversión
            result = await session.execute(text("SELECT COUNT(*) FROM perfiles_inversion"))
            count = result.scalar()
            print(f"\n📊 Perfiles de inversión encontrados: {count}")
            
            if count > 0:
                result = await session.execute(text("SELECT nombre, rentabilidad_esperada FROM perfiles_inversion"))
                perfiles = result.fetchall()
                print("\n💼 Perfiles disponibles:")
                for nombre, rent in perfiles:
                    print(f"   - {nombre}: {rent}% rentabilidad esperada")
            
            print("\n✅ Todas las pruebas pasaron exitosamente")
            return True
            
    except Exception as e:
        print(f"\n❌ Error de conexión: {str(e)}")
        print("\n💡 Soluciones posibles:")
        print("   1. Verifica que MySQL esté corriendo: docker-compose ps")
        print("   2. Verifica las credenciales en .env")
        print("   3. Inicia los servicios: docker-compose up -d")
        return False
    
    finally:
        await engine.dispose()


async def main():
    success = await test_connection()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
