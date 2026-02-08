import pandas as pd
from sqlalchemy import create_engine

# 1. Conexión
engine = create_engine('postgresql://postgres:hachiko2025@localhost:5432/abarro_db')

try:
    print("Leyendo archivo...")
    # Usamos sep='|' porque EL CSV USA PALITO, no comas
    df = pd.read_csv('dat_cenamav3_limpio.csv', sep='|', encoding='cp1252')

    # LIMPIEZA DE: nombres de columnas (quita espacios y símbolos raros)
    df.columns = df.columns.str.strip().str.replace(' ', '_').str.lower()

    print(f"Cargando {len(df)} filas a PostgreSQL...")
    
    # 'replace' creará la tabla desde cero con las columnas exactas de tu Excel
    df.to_sql('mercados_cenama', engine, if_exists='replace', index=False)
    
    print("¡LOGRADO! revisar pgAdmin.")

except Exception as e:
    print(f"Error al cargar: {e}")