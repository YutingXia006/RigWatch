with base as (
    select * from {{ ref('stg_sensor_data') }}
)

select
    date_trunc('minute', timestamp)          as minute,
    round(avg(cpu_package_temp)::numeric, 2) as avg_cpu_temp,
    round(avg(cpu_total_load)::numeric, 2)   as avg_cpu_load,
    round(avg(gpu_temperature)::numeric, 2)  as avg_gpu_temp,
    round(avg(gpu_utilization)::numeric, 2)  as avg_gpu_load,
    round(avg(physical_memory_load)::numeric, 2) as avg_ram_load,
    count(*)                                 as record_count
from base
group by 1
order by 1 desc