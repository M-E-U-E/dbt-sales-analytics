{% test assert_positive_price(model, column_name) %}

select *
from {{ model }}
where {{ column_name }} <= 0

{% endtest %}