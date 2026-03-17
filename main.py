from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="Inventario API",
    description="API REST para gestión de inventario de productos",
    version="1.0.0"
)

# ─── MODELO ───────────────────────────────────────────
class Producto(BaseModel):
    nombre: str
    precio: float
    stock: int
    descripcion: Optional[str] = None

class ProductoActualizar(BaseModel):
    nombre: Optional[str] = None
    precio: Optional[float] = None
    stock: Optional[int] = None
    descripcion: Optional[str] = None

# ─── BASE DE DATOS EN MEMORIA ─────────────────────────
productos_db = [
    {"id": 1, "nombre": "Laptop", "precio": 999.99, "stock": 10, "descripcion": "Laptop 15 pulgadas"},
    {"id": 2, "nombre": "Mouse",  "precio": 29.99,  "stock": 50, "descripcion": "Mouse inalámbrico"},
]
contador_id = 3  # próximo ID disponible

# ─── ENDPOINTS ────────────────────────────────────────
@app.get("/")
def inicio():
    return {"mensaje": "Bienvenido a la API de Inventario 🚀"}

@app.get("/productos")
def obtener_productos():
    return productos_db

@app.get("/productos/{id}")
def obtener_producto(id: int):
    producto = next((p for p in productos_db if p["id"] == id), None)
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto

@app.post("/productos", status_code=201)
def crear_producto(producto: Producto):
    global contador_id
    nuevo = {"id": contador_id, **producto.model_dump()}
    productos_db.append(nuevo)
    contador_id += 1
    return nuevo

@app.put("/productos/{id}")
def actualizar_producto(id: int, datos: ProductoActualizar):
    producto = next((p for p in productos_db if p["id"] == id), None)
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    campos = datos.model_dump(exclude_unset=True)
    producto.update(campos)
    return producto

@app.delete("/productos/{id}")
def eliminar_producto(id: int):
    global productos_db
    producto = next((p for p in productos_db if p["id"] == id), None)
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    productos_db = [p for p in productos_db if p["id"] != id]
    return {"mensaje": f"Producto '{producto['nombre']}' eliminado"}