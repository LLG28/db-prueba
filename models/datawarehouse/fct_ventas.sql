{{ config(materialized='table') }}

select
    id,
    producto,
    categoria_id,
    precio_unitario,
    cantidad,
    {{ calcular_monto_total('precio_unitario', 'cantidad') }} as monto_total,
    fecha_venta
from {{ ref('clean_ventas') }}
