-- back compat for old kwarg name
  
  
        
            
	    
	    
            
        
    

    

    merge into `connection-123`.`economy_crime_dev_marts`.`cpi` as DBT_INTERNAL_DEST
        using (
        select
        * from `connection-123`.`economy_crime_dev_marts`.`cpi__dbt_tmp`
        ) as DBT_INTERNAL_SOURCE
        on ((DBT_INTERNAL_SOURCE.date_ = DBT_INTERNAL_DEST.date_))

    
    when matched then update set
        `date_` = DBT_INTERNAL_SOURCE.`date_`,`cpi` = DBT_INTERNAL_SOURCE.`cpi`
    

    when not matched then insert
        (`date_`, `cpi`)
    values
        (`date_`, `cpi`)


    