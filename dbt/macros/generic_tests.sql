{% test dbt_utils_free_unique_combo(model, columns) %}
{#- Dependency-free equivalent of dbt_utils.unique_combination_of_columns. -#}
select {{ columns | join(', ') }}, count(*) as n
from {{ model }}
group by {{ columns | join(', ') }}
having count(*) > 1
{% endtest %}
