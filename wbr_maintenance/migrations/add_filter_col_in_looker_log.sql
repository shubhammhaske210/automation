/*
 This file adds 2 new columns to the wbr_update_audit_log_looker_api table
 to track the existing filters on looks and visualization configuration

 Created on: 5/6/25
 Created by: Connor

 */

alter table cistern_experimental.EXPERIMENTAL.wbr_update_audit_log_looker_api
add column look_id_filter_config varchar default null;

alter table cistern_experimental.EXPERIMENTAL.wbr_update_audit_log_looker_api
add column look_id_viz_config varchar default null;



alter table cistern_experimental.EXPERIMENTAL.wbr_update_audit_log_report_level
add column run_id varchar default null;