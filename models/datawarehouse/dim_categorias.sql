select
    categoria_id,
    categoria_nombre
from {{ ref('categorias') }}
