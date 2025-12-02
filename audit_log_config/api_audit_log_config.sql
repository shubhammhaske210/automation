/*
 Created on 6/9/25
 Created by Connor

 This file sets up the initial creation of the experimental tables to store the Looker API Data
 */

CREATE
OR REPLACE TABLE cistern_experimental.experimental.looker_look_audit_log
(

    look_id                 VARCHAR,
    last_accessed_at_utc    TIMESTAMP,
    last_viewed_at_utc      TIMESTAMP,
    last_updated_at_utc     TIMESTAMP,
    is_run_on_load          boolean,
    fields                  VARIANT,
    dynamic_fields          VARIANT,
    has_table_calculations  boolean,
    pivots                  VARIANT,
    sorts                   VARIANT,
    row_limit               INTEGER,
    filter_config           VARIANT,
    filter_expression       STRING,
    filters                 VARIANT,
    vis_config              VARIANT,
    folder_name             STRING,
    is_personal_folder      BOOLEAN,
    look_title              VARCHAR,
    created_at_utc          TIMESTAMP,
    description             VARCHAR,
    deleted_at_utc          TIMESTAMP,
    model                   VARCHAR,
    view                    VARCHAR,
    view_count              INTEGER,
    last_updated_by         VARCHAR,
    created_by              VARCHAR,
    data_extracted_time_utc TIMESTAMP
);

CREATE OR REPLACE VIEW cistern_experimental.experimental.looker_look_audit_log_vw as
select *
     , array_size(FILTERS) as filter_count -- This is not technically accurage
     , array_size(FIELDS) as field_count

/*
 Can likely also add columns such as num_of_table_calcs, measure_count, etc
 */

from cistern_experimental.experimental.looker_look_audit_log
group by all
qualify max(DATA_EXTRACTED_TIME_UTC) over () = DATA_EXTRACTED_TIME_UTC;

--------------------------------------
--------------------------------------
--------------------------------------


CREATE
OR REPLACE TABLE cistern_experimental.experimental.looker_dashboard_audit_log
(
    dashboard_id              varchar,
    title                     varchar,
    description               varchar,
    folder                    varchar,
    created_by                varchar,
    created_at_utc            TIMESTAMP,

    Last_updated_by           varchar,
    last_updated_time_utc     TIMESTAMP,

    dashboard_filters         variant,
    num_elements_on_dashboard integer,
    num_looks_on_dashboard    integer,
    num_queries_on_dashboard  integer,
    num_notes_on_dashboard    integer,
    num_rich_text_on_dashboard    integer,
    look_ids_on_dashboard     variant,
    views_from_looks          variant,
    deleted_at_utc            TIMESTAMP,
    view_count                integer,
    favorited_count           integer,

    last_viewed_at_utc        TIMESTAMP,
    load_configuration        varchar,
    refresh_interval          varchar,
    data_extracted_time_utc   TIMESTAMP
);

CREATE OR REPLACE VIEW cistern_experimental.experimental.looker_dashboard_audit_log_vw as
select *
from cistern_experimental.experimental.looker_dashboard_audit_log
qualify max(DATA_EXTRACTED_TIME_UTC) over () = DATA_EXTRACTED_TIME_UTC;

--------------------------------------
--------------------------------------
--------------------------------------



CREATE
OR REPLACE TABLE cistern_experimental.experimental.looker_explorer_audit_log
(
    model_name              varchar,
    project_name            varchar,
    explorer_name           varchar,
    explorer_description    varchar,
    title                   varchar,
    is_hidden               boolean,
    explorer_label          varchar,
    explorer_group_label    varchar,
    group_label             varchar,
    explorer_id             varchar,
    explorer_joins          variant,
    always_join             variant,

    always_filter           variant,
    conditionally_filter    variant,


    explorer_sets           variant,
    scopes                  varchar,
    sql_table_name          varchar,
    data_extracted_time_utc TIMESTAMP
);


CREATE OR REPLACE VIEW  cistern_experimental.experimental.looker_explorer_audit_log_vw as
select *
from cistern_experimental.experimental.looker_explorer_audit_log

qualify max(DATA_EXTRACTED_TIME_UTC) over () = DATA_EXTRACTED_TIME_UTC;

--------------------------------------
--------------------------------------
--------------------------------------


CREATE
OR REPLACE TABLE cistern_experimental.experimental.looker_explorer_field_audit_log
(
    model_name              varchar,
    project_name            varchar,
    explorer_name           varchar,
    explorer_group_label    varchar,

    label                   varchar,
    label_short             varchar,
    name                    varchar,
    field_type              varchar,
    type                    varchar,
    scope                   varchar,

    description             varchar,
    sql                     varchar,

    value_format            varchar,

    field_group_label       varchar,
    field_group_variant     varchar,
    lookml_link             varchar,
    dynamic                 varchar,
    enumerations            variant,
    dimension_group         varchar,
    filters                 variant,

    is_primary_key          boolean,
    is_sortable             boolean,
    can_filter              boolean,
    is_hidden               boolean,

    source_file_path        varchar,
    times_used              integer,
    view                    varchar,
    data_extracted_time_utc TIMESTAMP
);



CREATE OR REPLACE VIEW  cistern_experimental.experimental.looker_explorer_field_audit_log_vw as
select *
from cistern_experimental.experimental.looker_explorer_field_audit_log
qualify max(DATA_EXTRACTED_TIME_UTC) over () = DATA_EXTRACTED_TIME_UTC;

--------------------------------------
--------------------------------------
--------------------------------------

CREATE
OR REPLACE TABLE cistern_experimental.experimental.looker_datagroup_audit_log
(
    datagroup_id            varchar,
    created_at_utc          TIMESTAMP,
    model_name              varchar,
    name                    varchar,
    stale_before_utc        TIMESTAMP,

    trigger_check_at_utc    TIMESTAMP,
    trigger_error           varchar,
    trigger_value           TIMESTAMP,
    triggered_at_utc        TIMESTAMP,
    data_extracted_time_utc TIMESTAMP
);



CREATE OR REPLACE VIEW  cistern_experimental.experimental.looker_datagroup_audit_log_vw as
select *
from cistern_experimental.experimental.looker_datagroup_audit_log
qualify max(DATA_EXTRACTED_TIME_UTC) over () = DATA_EXTRACTED_TIME_UTC;

--------------------------------------
--------------------------------------
--------------------------------------

CREATE
OR REPLACE TABLE cistern_experimental.experimental.looker_scheduled_sends_audit_log
(
    plan_name VARCHAR,
    plan_id INTEGER,
    destination VARIANT,
    scheduled_send_filters VARCHAR,
    filters_string VARCHAR,
    dashboard_id INTEGER,
    custom_url_params VARCHAR,
    datagroup VARCHAR,
    is_enabled BOOLEAN,
    crontab VARCHAR,
    cron_readable VARCHAR,
    timezone VARCHAR,
    last_run_at_utc TIMESTAMP,
    next_run_at_utc TIMESTAMP,
    run_as_recipient BOOLEAN,
    include_links BOOLEAN,
    send_all_results BOOLEAN,
    user_name VARCHAR,
    require VARIANT,
    data_extracted_time_utc TIMESTAMP

);


CREATE OR REPLACE VIEW cistern_experimental.experimental.looker_scheduled_sends_audit_log_vw as
select *
from cistern_experimental.experimental.looker_scheduled_sends_audit_log
qualify max(DATA_EXTRACTED_TIME_UTC) over () = DATA_EXTRACTED_TIME_UTC;

--------------------------------------
--------------------------------------
--------------------------------------

CREATE
OR REPLACE TABLE cistern_experimental.experimental.looker_project_view_file_audit_log
(
    project_name             VARCHAR,
    view_id                  VARCHAR,
    title                    VARCHAR,
    file_path                VARCHAR,
    mime_type                VARCHAR,
    file_type                VARCHAR,
    git_status               VARCHAR,
    data_extracted_time_utc  TIMESTAMP
);


CREATE OR REPLACE View  cistern_experimental.experimental.looker_project_view_file_audit_log_vw as
select *
from cistern_experimental.experimental.looker_project_view_file_audit_log
qualify max(DATA_EXTRACTED_TIME_UTC) over () = DATA_EXTRACTED_TIME_UTC;

--------------------------------------
--------------------------------------
--------------------------------------