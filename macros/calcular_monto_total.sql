{% macro calcular_monto_total(precio, cantidad) %}
    ({{ precio }} * {{ cantidad }})
{% endmacro %}
