with source as (
    select * from sensor_data
),

cleaned as (
    select
        to_timestamp(timestamp)      as timestamp,
        source,
        cpu_package_temp,
        cpu_total_load,
        gpu_temperature,
        gpu_utilization,
        physical_memory_load,
        current_timestamp            as loaded_at
    from source
    where cpu_package_temp is not null
)

select * from cleaned