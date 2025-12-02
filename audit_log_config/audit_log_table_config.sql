/*
 Brief - https://docs.google.com/document/d/1Wbjb6M79udFTODgWYOovvITl-8zGQMkYiE0S9xc3594/edit
 Created on 7/17/24
 Created by: Connor

 */


-- This table is for the report level grain - each row here represents an a presentation that had an update made
drop table if exists CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_report_level;
create table CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_report_level
(
    automation_id         VARCHAR   NOT NULL,                   -- Unique identifier for the automation process - hash of the prs_id and timestamp
    template_id           VARCHAR   NOT NULL,                   -- Unique identifier for the template from google api
    template_name         VARCHAR   NOT NULL,                   -- Name of the template
    presentation_id       VARCHAR   NOT NULL,                   -- Unique identifier for the presentation from google api
    presentation_name     VARCHAR   NOT NULL,                   -- Name of the presentation
    presentation_url      VARCHAR   NOT NULL,                   -- URL of the presentation
    is_looker_SA_creds    BOOLEAN,                              -- Flag indicating if Looker service account credentials are used
    update_hidden         BOOLEAN            DEFAULT FALSE,     -- Flag indicating if the update is hidden, default is FALSE
    is_test_run           BOOLEAN,                              -- Flag indicating if this is a test run
    is_successful         BOOLEAN DEFAULT False,                -- Flags to true at end of run
    run_by                VARCHAR,                              -- User or system that initiated the run
    report_start_time_utc TIMESTAMP NOT NULL DEFAULT GETDATE(), -- Timestamp of when the report started, default to current time
    report_end_time_utc   TIMESTAMP                             -- Timestamp of when the report ended
);


insert into CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_report_level
(automation_id, template_id, template_name, presentation_id, presentation_name, presentation_url, is_looker_SA_creds,
 update_hidden, is_test_run, run_by, report_start_time_utc)
values ('id_123', 'template_1', 'template_name', 'prs_id', 'prs_name', 'prs_url', False, True, True, 'connor',
        getdate());

select *
from CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_report_level;

------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
-- This table is at the slide level grain - each row here represents a slide in a presentation
drop table if exists CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_slide_level;
create table CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_slide_level
(
    automation_id                   VARCHAR   NOT NULL,                  -- Unique identifier for the automation process - hash of the prs_id and timestamp
    slide_id                        VARCHAR   NOT NULL,                  -- Unique identifier for the slide from google api
    slide_number                    INT       NOT NULL,                  -- The number of the slide in the presentation
    is_hidden                       BOOLEAN,                             -- Flag indicating if the slide is hidden
    is_added_slide                  BOOLEAN,                             -- Flag indicating if the slide was added
    elements_on_slide               INT,                                 -- Number of elements on the slide from google api
    initial_speaker_notes           VARCHAR,                             -- Initial speaker notes for the slide from google api
    add_slide_summary_notes_seconds INT,                                 -- Time taken to add summary notes in seconds
    log_time_utc                    TIMESTAMP NOT NULL DEFAULT GETDATE() -- Timestamp of the log entry, default to current time
);

insert into CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_slide_level
(automation_id,
 slide_id,
 slide_number,
 is_hidden,
 is_added_slide,
 elements_on_slide,
 initial_speaker_notes,
 add_slide_summary_notes_seconds)
values ('id_123', 'slide_1', 1, False, False, 10, 'text', 3),
       ('id_123', 'slide_2', 2, False, False, 10, 'text', 3),
       ('id_123', 'slide_3', 3, False, False, 10, 'text', 3);

select *
from CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_slide_level;


------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
-- This table is at the instruction grain - each row here represents an update instruction
drop table if exists CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_instructions;
create table CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_instructions
(
    automation_id      VARCHAR   NOT NULL,                   -- Unique identifier for the automation process - hash of the prs_id and timestamp
    update_id          VARCHAR   NOT NULL,                   -- Unique identifier for the update  - hash of the update note and slide id
    slide_id           VARCHAR   NOT NULL,                   -- Unique identifier for the slide
    update_instruction VARCHAR   NOT NULL,                   -- Description or instructions for the update
    update_type        VARCHAR,                              -- Type/category of the update
    is_successful      VARCHAR            DEFAULT FALSE,     -- Flag indicating if the update was successful, default is FALSE
    start_time_utc     TIMESTAMP NOT NULL DEFAULT GETDATE(), -- Timestamp when the update process started, default to current time
    end_time_utc       TIMESTAMP                             -- Timestamp when the update process ended
);

insert into CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_instructions
(automation_id,
 update_id,
 slide_id,
 update_instruction,
 update_type)
values ('id_123', 'id_1', 'slide_1', 'inst_1', 'gsheet'),
       ('id_123', 'id_2', 'slide_1', 'inst_2', 'look'),
       ('id_123', 'id_3', 'slide_2', 'inst_3', 'look'),
       ('id_123', 'id_4', 'slide_3', 'inst_4', 'query'),
       ('id_123', 'id_5', 'slide_3', 'inst_5', 'query');


------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
-- This table is at the instruction grain - each row here represents looker related api details
drop table if exists CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_looker_api;
create table CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_looker_api
(
    automation_id       VARCHAR   NOT NULL,                  -- Unique identifier for the automation process - hash of the prs_id and timestamp
    update_id           VARCHAR   NOT NULL,                  -- Unique identifier for the update -hash of the update note and slide id
    Filters             VARCHAR,                             -- Filters applied during the update - from speaker notes
    look_id             VARCHAR,                             -- Unique identifier for the Looker look - from update_dict
    update_type         VARCHAR   NOT NULL,                  -- Type or category of the update - from update_dict
    sheet_id            VARCHAR,                             -- Identifier for the sheet being updated (if applicable) - from update_dict
    sheet_name          VARCHAR,                             -- Name of the tab within the sheet (if applicable) - from update_dict
    cell                VARCHAR,                             -- Specific cell being updated (if applicable) - from update_dict
    looker_look_title   VARCHAR,                             -- Title of the Looker look - from looker_api
    looker_model        VARCHAR,                             -- Model used in Looker - from looker_api
    looker_view         VARCHAR,                             -- View used in Looker - from looker_api
    looker_last_updated DATETIME,                            -- Timestamp of the last update in Looker - from looker_api
    looker_folder       VARCHAR,                             -- Folder containing the Looker look - from looker_api
    records             INT,                                 -- Number of records processed; NULL if update_type is "look"
    looker_share_url    VARCHAR,                             -- Shareable URL for the Looker look - from looker_api
    api_process_time    INT,                                 -- Time taken to process the update, in seconds
    log_time_utc        TIMESTAMP NOT NULL DEFAULT GETDATE() -- Timestamp of the log entry, default to current time
);

insert into CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_looker_api
(automation_id,
 update_id,
 Filters,
 look_id,
 update_type,
 sheet_id,
 sheet_name,
 cell,
 looker_look_title,
 looker_model,
 looker_view,
 looker_last_updated,
 looker_folder,
 records,
 looker_share_url,
 api_process_time,
 log_time_utc)
values ('id_123', 'id_1', 'filter', '1234', 'gsheet', 'sheet', 'tab', 'cell', 'title', 'model', 'view', getdate(),
        'folder', 10, 'url', 3, getdate()),
       ('id_123', 'id_2', 'filter', '1234', 'look', null, null, null, 'title', 'model', 'view', getdate(),
        'folder', 10, 'url', 4, getdate())
;

select *
from CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_looker_api;

------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
-- This table is at the instruction grain - each row here represents query execution details
drop table if exists CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_query_runner;
create table CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_query_runner
(
    automation_id     VARCHAR   NOT NULL,                  -- Unique identifier for the automation process - hash of the prs_id and timestamp
    update_id         VARCHAR   NOT NULL,                  -- Unique identifier for the specific update - hash of the update note
    query_file_name   VARCHAR,                             -- Name of the query file used in the process - from update_dict
    sheet_id          VARCHAR,                             -- Identifier for the sheet related to the query - from update_dict
    sheet_name        VARCHAR,                             -- Name of the sheet related to the query - from update_dict
    cell              VARCHAR,                             -- Specific cell being updated or processed - from update_dict
    destination_table VARCHAR,                             -- Name of the destination table where data is processed or inserted - from SQL file, if avail
    environment       VARCHAR,                             -- Name of the database where the destination table resides - TBD...
    api_process_time  INT,                                 -- Time taken to process the query or data update, in seconds
    log_time_utc      TIMESTAMP NOT NULL DEFAULT GETDATE() -- Timestamp of when the log entry was created, default to current time
);

insert into CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_query_runner
(automation_id,
 update_id,
 query_file_name,
 sheet_id,
 sheet_name,
 cell,
 destination_table,
 environment,
 api_process_time)
values ('id_123', 'id_3', 'query name', 'sheet_id', 'sheet_name', 'cell', 'table_name', 'non-phi', 5),
       ('id_123', 'id_4', 'query name', 'sheet_id', 'sheet_name', 'cell', 'table_name', 'non-phi', 6),
       ('id_123', 'id_5', 'query name', 'sheet_id', 'sheet_name', 'cell', 'table_name', 'non-phi', 7);


select *
from CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_query_runner;

------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
-- This table is at the instruction grain - each row here represents google api details
drop table if exists CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_google_api;
create table CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_google_api
(
    automation_id                   VARCHAR   NOT NULL,                  -- Unique identifier for the automation process - hash of the prs_id and timestamp
    update_id                       VARCHAR   NOT NULL,                  -- Unique identifier for the specific update - hash of the update note
    save_image_to_drive_seconds     INT,                                 -- Time taken to save an image to drive, in seconds
    replace_image_seconds           INT,                                 -- Time taken to replace an image, in seconds
    delete_image_from_drive_seconds INT,                                 -- Time taken to delete an image from drive, in seconds
    upload_csv_to_sheets_seconds    INT,                                 -- Time taken to upload a CSV to Google Sheets, in seconds
    log_time_utc                    TIMESTAMP NOT NULL DEFAULT GETDATE() -- Timestamp of when the log entry was created, default to current time
);


insert into CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_google_api
(automation_id,
 update_id,
 save_image_to_drive_seconds,
 replace_image_seconds,
 delete_image_from_drive_seconds,
 upload_csv_to_sheets_seconds)
values ('id_123', 'id_1', null, null, null, 3),
       ('id_123', 'id_2', 2, 2, 2, Null),
       ('id_123', 'id_3', 3, 3, 3, Null),
       ('id_123', 'id_4', null, null, null, 5),
       ('id_123', 'id_5', null, null, null, 5);



select *
from CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_google_api;


------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------
------------------------------------------------------------------------------------------------------------------------


-- Create or replace the view to aggregate audit log information
CREATE OR REPLACE VIEW CISTERN_EXPERIMENTAL.experimental.wbr_audit_log_vw AS
SELECT
    -- Report-level fields
    report.RUN_ID,
    report.AUTOMATION_ID,
    report.TEMPLATE_ID,
    report.TEMPLATE_NAME,
    report.PRESENTATION_ID,
    report.PRESENTATION_NAME,
    report.PRESENTATION_URL,
    report.IS_LOOKER_SA_CREDS,
    report.UPDATE_HIDDEN,
    report.IS_TEST_RUN,
    report.is_successful as is_report_successful,
    report.RUN_BY,
    report.report_start_time_utc,
    report.report_end_time_utc,

    -- Slide-level fields
    slide.initial_speaker_notes,
    slide.slide_id,
    slide.slide_number,

    -- Instruction-level fields
    inst.update_id,
    inst.update_instruction,
    inst.update_type,
    inst.is_successful,



    -- Looker-specific fields
    looker.Filters,
    looker.look_id,
    looker.looker_look_title,
    looker.looker_model,
    looker.looker_view,
    looker.looker_last_updated,
    looker.looker_folder,
    looker.records,
    looker.looker_share_url,
    looker.look_id_filter_config like '%time_period_crossview.date_interval_selector%' as has_time_param_filter,

    -- Query-specific fields
    query.query_file_name,
    query.destination_table,
    query.environment,
    COALESCE(looker.sheet_id, query.sheet_id)         AS sheet_id,             -- Coalesce sheet ID
    COALESCE(looker.sheet_name, query.sheet_name)     AS sheet_name,           -- Coalesce sheet name
    COALESCE(looker.cell, query.cell)                 AS cell,                 -- Coalesce cell





        -- Coalesced process time from Looker and Query processing
    COALESCE(looker.api_process_time, query.api_process_time) AS api_specific_process_time,

        -- Google API-specific fields
    gapi.save_image_to_drive_seconds,
    gapi.replace_image_seconds,
    gapi.upload_csv_to_sheets_seconds,
    gapi.delete_image_from_drive_seconds,

        -- Instruction-level timestamps
    inst.start_time_utc as inst_start_time,
    inst.end_time_utc as inst_end_time,

    datediff('seconds', inst.start_time_utc, inst.END_TIME_UTC ) as total_inst_process_time

FROM CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_report_level report
         -- Join with slide-level data
         LEFT JOIN CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_slide_level slide
                   ON report.automation_id = slide.automation_id
    -- Join with instruction-level data
         LEFT JOIN CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_instructions inst
                   ON inst.automation_id = slide.automation_id
                       AND inst.slide_id = slide.slide_id
    -- Join with Looker API-specific data
         LEFT JOIN CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_looker_api looker
                   ON inst.automation_id = looker.automation_id
                       AND inst.update_id = looker.update_id
    -- Join with query-specific data
         LEFT JOIN CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_query_runner query
                   ON inst.automation_id = query.automation_id
                       AND inst.update_id = query.update_id
    -- Join with Google API-specific data
         LEFT JOIN CISTERN_EXPERIMENTAL.experimental.wbr_update_audit_log_google_api gapi
                   ON inst.automation_id = gapi.automation_id
                       AND inst.update_id = gapi.update_id

-- Order the results by report start time in descending order
ORDER BY report.report_start_time_utc DESC;
--        ,  coalesce(looker.log_time_utc, query.log_time_utc)

