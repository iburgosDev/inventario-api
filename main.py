from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import crear_tabla, get_connection

app = FastAPI(
    title="Inventario API",
    description="API REST para gestión de inventario de productos",
    version="1.0.0"
)

# Crear la tabla al iniciar si no existe
crear_tabla()

# ─── MODELOS ──────────────────────────────────────────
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

# ─── ENDPOINTS ────────────────────────────────────────
@app.get("/")
def inicio():
    return {"mensaje": "Bienvenido a la API de Inventario 🚀"}

@app.get("/productos")
def obtener_productos():
    conn = get_connection()
    productos = conn.execute("SELECT * FROM productos").fetchall()
    conn.close()
    return [dict(p) for p in productos]

@app.get("/productos/{id}")
def obtener_producto(id: int):
    conn = get_connection()
    producto = conn.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()
    conn.close()
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return dict(producto)

@app.post("/productos", status_code=201)
def crear_producto(producto: Producto):
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO productos (nombre, precio, stock, descripcion) VALUES (?, ?, ?, ?)",
        (producto.nombre, producto.precio, producto.stock, producto.descripcion)
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    conn.close()
    return {**producto.model_dump(), "id": nuevo_id}

@app.put("/productos/{id}")
def actualizar_producto(id: int, datos: ProductoActualizar):
    conn = get_connection()
    producto = conn.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()
    if producto is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    campos = datos.model_dump(exclude_unset=True)
    for campo, valor in campos.items():
        conn.execute(
            f"UPDATE productos SET {campo} = ? WHERE id = ?", (valor, id)
        )
    conn.commit()

    actualizado = conn.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()
    conn.close()
    return dict(actualizado)

@app.delete("/productos/{id}")
def eliminar_producto(id: int):
    conn = get_connection()
    producto = conn.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()
    if producto is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    conn.execute("DELETE FROM productos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return {"mensaje": f"Producto '{producto['nombre']}' eliminado"}