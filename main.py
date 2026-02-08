import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
import pandas as pd
from sqlalchemy import create_engine, text
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext

# 1. CARGA DE CONFIGURACIÓN SEGURA
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(title="Abarro API - Seguridad")

from fastapi.middleware.cors import CORSMiddleware
# gracias a este extracto el index html puede comunicarse con la api FASTAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. CONEXIÓN A LA BASE DE DATOS
engine = create_engine(DATABASE_URL)

# 3. CONFIGURACIÓN DE SEGURIDAD (ENCRIPTACIÓN)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 4. MODELOS DE DATOS (VALIDACIÓN)
class VendedorRegistro(BaseModel):
    nombre_completo: str
    celular: str
    email: EmailStr
    password: str
    mercado_id: str  

# 5. ENDPOINTS (LAS PUERTAS DE TU API)

@app.get("/")
def inicio():
    return {"mensaje": "Servidor de Abarro Activo y Protegido"}

# BUSCADOR INTELIGENTE DE MERCADOS
@app.get("/mercados/{distrito}")
def buscar_mercados(distrito: str):
    # Usamos los nombres de columnas que verificamos en pgAdmin
    query = f"SELECT id_anonimo_cenama, distrito, tipo_mercado, nro_puestos_fijos FROM mercados_cenama WHERE distrito = '{distrito.upper()}'"
    try:
        df = pd.read_sql(query, engine)
        if df.empty:
            raise HTTPException(status_code=404, detail="No hay mercados en este distrito")
        return df.to_dict(orient="records")
    except Exception as e:
        return {"error": str(e)}

# REGISTRO SEGURO CON ENCRIPTACIÓN
@app.post("/registro-vendedor")
def registrar_vendedor(v: VendedorRegistro):
    # A. HASHEAR CONTRASEÑA: La clave real nunca toca la base de datos
    hashed_pass = pwd_context.hash(v.password)
    
    # B. SQL PARA INSERTAR: Usamos parámetros :nom, :mail, etc. por seguridad (Evita SQL Injection)
    query = text("""
        INSERT INTO vendedores (nombre_completo, celular, email, password_hash, mercado_id)
        VALUES (:nom, :cel, :mail, :pass, :merc_id)
    """)
    
    try:
        with engine.connect() as con:
            con.execute(query, {
                "nom": v.nombre_completo,
                "cel": v.celular,
                "mail": v.email,
                "pass": hashed_pass,
                "merc_id": v.mercado_id
            })
            con.commit() 
        return {"status": "Protegido", "mensaje": f"Vendedor {v.nombre_completo} registrado con éxito"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al registrar: {str(e)}")