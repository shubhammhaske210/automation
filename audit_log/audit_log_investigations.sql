-- Identify reports to analyze
select *, convert_timezone('America/New_York', REPORT_START_TIME_UTC)
from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL
where presentation_name ilike '%company%'
  and date(REPORT_START_TIME_UTC) in ('2024-07-22', '2024-07-23');


------------------------------------------------------------
------------------------------------------------------------
------------------------------------------------------------
/*
 Are there any differences in the google API timing?
 */

    -- Total time
select api.AUTOMATION_ID
     , RUN_BY
    , sum(SAVE_IMAGE_TO_DRIVE_SECONDS)  as SAVE_IMAGE_TO_DRIVE_SECONDS
    , sum(DELETE_IMAGE_FROM_DRIVE_SECONDS) as DELETE_IMAGE_FROM_DRIVE_SECONDS
    , sum(REPLACE_IMAGE_SECONDS) as REPLACE_IMAGE_SECONDS
    , sum(UPLOAD_CSV_TO_SHEETS_SECONDS) as UPLOAD_CSV_TO_SHEETS_SECONDS

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_GOOGLE_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')

group by 1,2
order by 2, 3;

-- Time to save image
select api.AUTOMATION_ID
     , RUN_BY
     , SAVE_IMAGE_TO_DRIVE_SECONDS
     , count(*)                                                                    as total_updates
     , sum(SAVE_IMAGE_TO_DRIVE_SECONDS * total_updates) over (partition by RUN_BY) as total_time

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_GOOGLE_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
  and SAVE_IMAGE_TO_DRIVE_SECONDS is not null
group by api.AUTOMATION_ID, SAVE_IMAGE_TO_DRIVE_SECONDS, RUN_BY
order by 2, 3;


-- Time to delete image
select api.AUTOMATION_ID
     , RUN_BY
     , DELETE_IMAGE_FROM_DRIVE_SECONDS
     , count(*)                                                                        as total_updates
     , sum(DELETE_IMAGE_FROM_DRIVE_SECONDS * total_updates) over (partition by RUN_BY) as total_time

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_GOOGLE_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
  and DELETE_IMAGE_FROM_DRIVE_SECONDS is not null
group by api.AUTOMATION_ID, DELETE_IMAGE_FROM_DRIVE_SECONDS, RUN_BY
order by 2, 3;


-- Time to replace image
select api.AUTOMATION_ID
     , RUN_BY
     , REPLACE_IMAGE_SECONDS
     , count(*)                                                              as total_updates
     , sum(REPLACE_IMAGE_SECONDS * total_updates) over (partition by RUN_BY) as total_time

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_GOOGLE_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
  and REPLACE_IMAGE_SECONDS is not null
group by 1, 2, 3
order by 2, 3;


-- Time to upload csv
select api.AUTOMATION_ID
     , RUN_BY
     , UPLOAD_CSV_TO_SHEETS_SECONDS
     , count(*)                                                                     as total_updates
     , sum(UPLOAD_CSV_TO_SHEETS_SECONDS * total_updates) over (partition by RUN_BY) as total_time

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_GOOGLE_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
  and UPLOAD_CSV_TO_SHEETS_SECONDS is not null
group by 1, 2, 3
order by 2, 3;


------------------------------------------------------------
------------------------------------------------------------
------------------------------------------------------------
/*
 Are there any differences in the Looker API timing?
 */

select *
from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')


-- Time to process updates
select
    sum(case when r.RUN_BY = 'SMHASKE' then API_PROCESS_TIME else null end)  as pune_time
     , sum(case when r.RUN_BY != 'SMHASKE' then API_PROCESS_TIME else null end) as us_time
     , pune_time/us_time -1 as dif

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')


-- Time to process updates

select UPDATE_TYPE
    , sum(case when r.RUN_BY = 'SMHASKE' then API_PROCESS_TIME else null end)  as pune_time
     , sum(case when r.RUN_BY != 'SMHASKE' then API_PROCESS_TIME else null end) as us_time
     , pune_time/us_time -1 as dif

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
group by UPDATE_TYPE
;



-- Time to process updates by model
select LOOKER_MODEL
    , sum(case when r.RUN_BY = 'SMHASKE' then API_PROCESS_TIME else null end)  as pune_time
     , sum(case when r.RUN_BY != 'SMHASKE' then API_PROCESS_TIME else null end) as us_time
     , pune_time/us_time -1 as dif
, count(*)

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
group by 1
;


-- Time to process updates by view
select LOOKER_VIEW
    , sum(case when r.RUN_BY = 'SMHASKE' then API_PROCESS_TIME else null end)  as pune_time
     , sum(case when r.RUN_BY != 'SMHASKE' then API_PROCESS_TIME else null end) as us_time
     , pune_time/us_time -1 as dif
, count(*)

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
group by LOOKER_VIEW
;


-- Time to process updates, look level
select LOOK_ID, LOOKER_LOOK_TITLE
     , LOOKER_MODEL, LOOKER_VIEW
     , avg(case when r.RUN_BY = 'SMHASKE' then API_PROCESS_TIME else null end)  as pune_time
     , avg(case when r.RUN_BY != 'SMHASKE' then API_PROCESS_TIME else null end) as us_time
 , pune_time/us_time -1 as dif

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
group by 1,2,3,4
having pune_time >100 or us_time >100
order by 1;

-- Time to process updates, look level
select LOOK_ID, LOOKER_LOOK_TITLE
     , LOOKER_MODEL, LOOKER_VIEW
     , avg(case when r.RUN_BY = 'SMHASKE' then API_PROCESS_TIME else null end)  as pune_time
     , avg(case when r.RUN_BY != 'SMHASKE' then API_PROCESS_TIME else null end) as us_time
 , pune_time/us_time -1 as dif

from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
         left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where api.automation_id in ('ed8c2a586a9a002974b0114d49196683', '48d4cf0cb3eb00236c4a3c3cab8b812c')
group by 1,2,3,4
having abs(dif) >.5 and pune_time >5 and us_time >5
order by 1;

select  convert_timezone('America/New_York', log_time_utc), *


from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_LOOKER_API api
  left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
                   on api.AUTOMATION_ID = r.AUTOMATION_ID
where look_id  in (7483,7575)
and r.AUTOMATION_ID = 'ed8c2a586a9a002974b0114d49196683'

select RUN_BY, TEMPLATE_NAME, sum(datediff('seconds', REPORT_START_TIME_UTC, REPORT_END_TIME_UTC)), count(*)
from CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_REPORT_LEVEL r
--     left join CISTERN_EXPERIMENTAL.experimental.WBR_UPDATE_AUDIT_LOG_INSTRUCTIONS i on r.AUTOMATION_ID=i.AUTOMATION_ID
where not IS_TEST_RUN
and r.AUTOMATION_ID not in ('8e914f14dd8e32d758c58291c98ec043', 'cfdeaf91c8c6cb35ddc4b4202f4639cf', 'b1888e05bc6d445ebabc7990a1d75c4c')
and TEMPLATE_NAME not in ('API Testing File')
group by all

select  18260-17665