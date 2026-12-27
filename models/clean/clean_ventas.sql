{{
    config(
        materialized='incremental',
        unique_key='id',
        pre_hook="
            {% if is_incremental() %}
            create table if not exists control.watermark_previo (col_valor timestamp);
            delete from control.watermark_previo;
            insert into control.watermark_previo select max(fecha_carga) from {{ this }}
            {% endif %}
        ",
        post_hook=[
            "create schema if not exists control",
            "create table if not exists control.log_cargas (corrida timestamp, filas_nuevas bigint, monto_nuevo bigint)",
            "
            insert into control.log_cargas
            select
                current_timestamp as corrida,
                count(*) as filas_nuevas,
                coalesce(sum(precio_unitario * cantidad), 0) as monto_nuevo
            from {{ this }}
            {% if is_incremental() %}
            where fecha_carga > (select col_valor from control.watermark_previo)
            {% endif %}
            "
        ]
    )
}}
select
    id,
    producto,
    categoria_id,
    precio as precio_unitario,
    cantidad,
    fecha_venta,
    fecha_carga
from {{source('raw', 'raw_ventas')}}

{% if is_incremental()%}
where fecha_carga>(select max(fecha_carga)from{{this}})
{% endif %}

