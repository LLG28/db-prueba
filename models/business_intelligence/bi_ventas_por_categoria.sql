{{ config(materialized='table') }}

select
    d.categoria_nombre,
    sum(f.monto_total) as total_vendido,
    sum(f.cantidad) as unidades_vendidas
from {{ ref('fct_ventas') }} as f
left join {{ ref('dim_categorias') }} as d
    on f.categoria_id = d.categoria_id
group by d.categoria_nombre
