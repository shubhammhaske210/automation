from Python.automation_util import cistern_conn
import os
import looker_sdk
import pandas as pd
import datetime as dt
import json
from snowflake.snowpark.functions import parse_json, col
# from graphviz import Source
from cron_descriptor import get_description, ExpressionDescriptor

def all_user_df(sdk__):
    """Retrieve all Looker users and return basic user metadata as a DataFrame."""
    all_users = sdk__.all_users()
    user_list = [{
        "id": u.id,
        "last_updated_by": u.display_name,
        "email": u.email,
    } for u in all_users]
    return pd.DataFrame(user_list)


def all_look_df(sdk__):
    """Retrieve metadata for all Looks in Looker."""
    all_looks = sdk__.all_looks()
    print(f'Found {len(all_looks)} Looks in Looker.')
    look_data = []

    for look_ in all_looks:
        look = sdk__.look(look_.id)
        # print(look)
        try:
            look_data.append({
                "look_id": look.id,
                "last_accessed_at_utc": look.last_accessed_at,
                "last_viewed_at_utc": look.last_viewed_at,
                "last_updated_at_utc": look.updated_at,
                "last_updated_by_id": look.last_updater_id,
                "is_run_on_load": look.is_run_on_load,

                "fields": look.query.fields,
                "dynamic_fields": look.query.dynamic_fields,
                "has table calculations": look.query.has_table_calculations,

                "pivots": look.query.pivots,
                "sorts": look.query.sorts,
                "row_limit": look.query.limit,

                "filter_config": look.query.filter_config,
                "filter_expression": look.query.filter_expression,
                "filters": look.query.filters,

                "vis_config": look.query.vis_config,

                "folder_name": look.folder.name,
                "is_personal_folder": look.folder.is_personal,

                "look_title": look.title,
                "created_at_utc": look.created_at,
                "description": look.description,
                "deleted_at_utc": look.deleted_at,
                "model": look.model.label,
                "view": look.query.view,
                "view_count": look.view_count,
                "created_by_id": look.user_id,
            })
        except Exception as e:
            print(f'Could not extract data from look {look.id}: {e}')
            continue
    df = pd.DataFrame(look_data)
    df['data_extracted_time_utc'] = dt.datetime.today()
    return df


def get_dashboard_data(sdk__):
    "Pull dashboard data"
    all_dashboards = sdk__.all_dashboards()
    dashboard_data = []

    for dash in all_dashboards:
        dashboard_details = sdk__.dashboard(dash.id)
        dashboard_data.append({
            "dashboard_id": dash.id,
            "title": dashboard_details.title,
            "description": dash.description,
            "folder": dash.folder.name,
            "created_by": dashboard_details.user_name,
            "created_at_utc": dashboard_details.created_at,

            "Last_updated_by": dashboard_details.last_updater_name,
            "last_updated_time_utc": dashboard_details.updated_at,
            "dashboard_filters": {a.dimension: a.default_value for a in dashboard_details.dashboard_filters},
            "num_elements_on_dashboard": len(dashboard_details.dashboard_elements),
            "num_looks_on_dashboard": len(
                [a.look_id for a in dashboard_details.dashboard_elements if a.look_id is not None]),
            "num_queries_on_dashboard": len(
                [a.query_id for a in dashboard_details.dashboard_elements if a.query_id is not None]),
            "num_notes_on_dashboard": len(
                [a.rich_content_json for a in dashboard_details.dashboard_elements if
                 a.body_text is not None]),
            "num_rich_text_on_dashboard": len(
                [a.rich_content_json for a in dashboard_details.dashboard_elements if a.rich_content_json is not None]),
            "look_ids_on_dashboard": [a.look_id for a in dashboard_details.dashboard_elements if a.look_id is not None],
            "views_from_looks": list(set([a.look.query.view for a in dashboard_details.dashboard_elements if
                                          a.look is not None and a.look.query is not None])),
            "deleted_at_utc": dashboard_details.deleted_at,
            "view_count": dashboard_details.view_count,
            "favorited_count": dashboard_details.favorite_count,

            "last_viewed_at_utc": dashboard_details.last_viewed_at,
            "load_configuration": dashboard_details.load_configuration,
            "refresh_interval": dashboard_details.refresh_interval,
        })
    df = pd.DataFrame(dashboard_data)
    df['data_extracted_time_utc'] = dt.datetime.today()
    return df


def get_datagroup_data(sdk__):
    "Pull datgroup data"

    all_datagroups = sdk__.all_datagroups()
    datagroup_data = []

    for dg in all_datagroups:
        datagroup_details = sdk__.datagroup(dg.id)
        datagroup_data.append({
            "datagroup_id": datagroup_details.id,
            "created_at_utc": dt.datetime.utcfromtimestamp(datagroup_details.created_at),
            "model_name": datagroup_details.model_name,
            "name": datagroup_details.name,
            "stale_before_utc": dt.datetime.utcfromtimestamp(
                datagroup_details.stale_before) if datagroup_details.stale_before else None,
            "trigger_check_at_utc": dt.datetime.utcfromtimestamp(
                datagroup_details.trigger_check_at) if datagroup_details.trigger_check_at else None,
            "trigger_error": datagroup_details.trigger_error,
            "trigger_value": datagroup_details.trigger_value,
            "triggered_at_utc": dt.datetime.utcfromtimestamp(
                datagroup_details.triggered_at) if datagroup_details.triggered_at else None
        })
    df = pd.DataFrame(datagroup_data)
    df['data_extracted_time_utc'] = dt.datetime.today()
    return df


def get_scheduled_plan_data(sdk__):
    "Pull details from scheduled sends"

    all_plans = sdk__.all_scheduled_plans()
    plan_data = []

    for p in all_plans:
        try:
            cron_desc = get_description(p.crontab)
        except Exception as e:
            cron_desc=''

        plan_data.append({
            "plan_name": p.name,
            "plan_id": p.id,
            "destination": [{'Address': a.address,
                             'destination_type': a.type,
                             "format": a.format,
                             "apply_vis": a.apply_vis,
                             "apply_formatting": a.apply_formatting,
                             "parameters": a.parameters
                             } for a in p.scheduled_plan_destination],
            "scheduled_send_filters": p.dashboard_filters,
            "filters_string": p.filters_string,
            "dashboard_id": p.dashboard_id,
            "custom_url_params": p.custom_url_params,
            "datagroup": p.datagroup,
            "is_enabled": p.enabled,
            "crontab": p.crontab,
            "cron_readable": cron_desc,
            "timezone": p.timezone,
            "last_run_at_utc": p.last_run_at,
            "next_run_at_utc": p.next_run_at,
            "run_as_recipient": p.run_as_recipient,
            "include_links": p.include_links,
            "send_all_results": p.send_all_results,
            "user_name": p.user.display_name,
            "require": {"require_change":p.require_change,
                        "require_results": p.require_results,
                        "require_no_results":p.require_no_results,
                        },
        })
    df = pd.DataFrame(plan_data)
    df['data_extracted_time_utc'] = dt.datetime.today()
    return df


def get_view_file_data(sdk__):
    "Pull details from view files"

    all_projects = set([a.project_name for a in sdk__.all_lookml_models()])
    view_data = []

    for p in all_projects:
        try:
            all_views = sdk__.all_project_files(p)
            for v in all_views:
                view_data.append({
                    'project_name':p,
                    'view_id': v.id,
                    'title': v.title,
                    'file_path': v.path,
                    'mime_type': v.mime_type,
                    'file_type': v.type,
                    'git_status': v.git_status,
                })
        except Exception as e:
            print(f'Unable to access project {p}')
            print(f'Error details {str(e)}')

    df = pd.DataFrame(view_data)
    df['data_extracted_time_utc'] = dt.datetime.today()
    return df


def get_model_data(sdk__):
    "Pull explorer data"
    all_models = sdk__.all_lookml_models()
    explorer_field_data = []
    explorer_data = []

    for m in all_models:
        for e in m.explores:
            explorer_details = sdk__.lookml_model_explore(m.name, e.name)

            fields = (explorer_details.fields.dimensions or []) + (explorer_details.fields.measures or []) + (
                    explorer_details.fields.filters or []) + (explorer_details.fields.parameters or [])
            explorer_data.append({
                "model_name": m.name,
                "project_name": m.project_name,
                "explorer_name": e.name,
                "explorer_description": explorer_details.description,
                "title": explorer_details.title,
                "is_hidden": explorer_details.hidden,
                "explorer_label": explorer_details.label,
                "explorer_group_label": e.group_label,
                "group_label": explorer_details.group_label,
                "explorer_id": explorer_details.id,
                "explorer_joins": [{k: v for k, v in a.items()} for a in explorer_details.joins] if len(
                    explorer_details.joins) > 0 else None,
                "always_join": [{k: v for k, v in a.items()} for a in explorer_details.always_join] if len(
                    explorer_details.always_join) > 0 else None,
                "always_filter": [{k: v for k, v in a.items()} for a in explorer_details.always_filter] if len(
                    explorer_details.always_filter) > 0 else None,
                "conditionally_filter": [{k: v for k, v in a.items()} for a in
                                         explorer_details.conditionally_filter] if len(
                    explorer_details.conditionally_filter) > 0 else None,


                "explorer_sets": {s.name: s.value for s in explorer_details.sets},
                "scopes": explorer_details.scopes,
                "sql_table_name": explorer_details.sql_table_name,
            })

            for f in fields:
                explorer_field_data.append({
                    "model_name": m.name,
                    "project_name": m.project_name,
                    "explorer_name": e.name,
                    "explorer_group_label": e.group_label,

                    "label": f.label,
                    "label_short": f.label_short,
                    "name": f.name,
                    "field_type": f.category.name,
                    "type": f.type,
                    "scope": f.scope,

                    "description": f.description,
                    "sql": f.sql,

                    "value_format": f.value_format,

                    "field_group_label": f.field_group_label,
                    "field_group_variant": f.field_group_variant,
                    "lookml_link": f.lookml_link,

                    "dynamic": f.dynamic,
                    "enumerations": {e.label: e.value for e in f.enumerations} if f.enumerations else None,
                    "dimension_group": f.dimension_group,
                    "filters": [{k: v for k, v in a.items()} for a in f.filters] if f.filters else None,

                    "is_primary_key": f.primary_key,
                    "is_sortable": f.sortable,
                    "can_filter": f.can_filter,
                    "is_hidden": f.hidden,

                    "source_file_path": f.source_file_path,
                    "times_used": f.times_used,
                    "view": f.view,

                })

    df_explorer = pd.DataFrame(explorer_data)
    df_explorer['data_extracted_time_utc'] = dt.datetime.today()

    df_explorer_field = pd.DataFrame(explorer_field_data)
    df_explorer_field['data_extracted_time_utc'] = dt.datetime.today()
    return df_explorer, df_explorer_field


def update_look_data_with_usernames(sdk__, user_df):
    """Join Look metadata with user info to resolve 'last updated by' names."""
    all_looks_df = all_look_df(sdk__)

    user_df['created_by'] = user_df['last_updated_by']

    merged_df = all_looks_df.merge(
        user_df[["id", "last_updated_by"]],
        left_on="last_updated_by_id",
        right_on="id",
        how="left"
    ).drop(["last_updated_by_id", "id"], axis=1)


    merged_df1 = merged_df.merge(
        user_df[["id", "created_by"]],
        left_on="created_by_id",
        right_on="id",
        how="left"
    ).drop(['created_by_id', 'id'], axis=1)

    cols = merged_df1.columns.tolist()
    cols.remove('data_extracted_time_utc')
    cols.append('data_extracted_time_utc')

    return merged_df1[cols]


def sanitize_for_snowflake(df: pd.DataFrame) -> pd.DataFrame:
    """Clean datetime and null values; JSON-encode nested structures"""
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            if df[col].dt.tz is not None:
                df[col] = df[col].dt.tz_convert(None)
            df[col] = df[col].dt.strftime('%Y-%m-%d %H:%M:%S')

        if df[col].apply(lambda x: isinstance(x, (list, dict))).any():
            try:
                df[col] = df[col].apply(json.dumps)
            except:
                pass

    return df.where(pd.notnull(df), None)


def insert_df(cur, schema, table, df):
    """
    Insert dataframe into a Snowflake table using Snowpark, handling VARIANT fields.
    Assumes the target table exists and that column types match (VARIANT columns are stringified JSON).
    """
    variant_columns = {
        "DYNAMIC_FIELDS", "FIELDS", "PIVOTS", "SORTS", "VIEWS_FROM_LOOKS", "LOOK_IDS_ON_DASHBOARD",
        "FILTERS", "FILTER_CONFIG", "VIS_CONFIG", "DASHBOARD_FILTERS",
        "ENUMERATIONS", "EXPLORER_SETS", "EXPLORER_JOINS", "ALWAYS_JOIN", "ALWAYS_FILTER", "CONDITIONALLY_FILTER",
        "DESTINATION", "REQUIRE"
    }

    df_new = sanitize_for_snowflake(df)

    # Step 1: Convert Pandas DF to Snowpark DF
    rows = df_new.values.tolist()
    columns = df_new.columns.tolist()
    snowpark_df = cur.create_dataframe(rows, schema=columns)

    # Step 2: Cast JSON string columns to VARIANT using parse_json
    for col_name in variant_columns:

        if col_name.upper() in snowpark_df.columns:
            snowpark_df = snowpark_df.with_column(col_name, parse_json(col(col_name)))

    original_col_order = df.columns.tolist()
    snowpark_df = snowpark_df.select([c for c in original_col_order])

    # Step 3: Insert into the permanent table
    try:
        snowpark_df.write.save_as_table(f"{schema}.{table}", mode="append")
        print(f'{len(df)} records inserted into {schema}.{table}')
        return True, None  # returns true for success and empty msg
    except Exception as e:
        print(str(e))
        return False, str(e)  # returns False for failure and error msg


def run_and_insert_look_data(cur, sdk_=None):
    """Extract and insert Look metadata."""

    if sdk_.__class__.__name__ != 'Looker40SDK':
        sdk_ = looker_sdk.init40(os.environ.get('looker_creds'))
    user_df = all_user_df(sdk_)

    look_df = update_look_data_with_usernames(sdk_, user_df)
    return insert_df(cur,
                     os.environ.get('looker_audit_log_schema'),
                     os.environ.get('looker_look_audit_table'),
                     look_df)


def run_and_insert_dashboard_data(cur, sdk_=None):
    """Extract and insert dashboard metadata."""

    if sdk_.__class__.__name__ != 'Looker40SDK':
        sdk_ = looker_sdk.init40(os.environ.get('looker_creds'))
    dash_df = get_dashboard_data(sdk_)
    return insert_df(cur,
                     os.environ.get('looker_audit_log_schema'),
                     os.environ.get('looker_dashboard_audit_table'),
                     dash_df)


def run_and_insert_scheduled_sends_data(cur, sdk_=None):
    """Extract and insert scheduled send metadata."""

    if sdk_.__class__.__name__ != 'Looker40SDK':
        sdk_ = looker_sdk.init40(os.environ.get('looker_creds'))
    scheduled_df = get_scheduled_plan_data(sdk_)
    return insert_df(cur,
                     os.environ.get('looker_audit_log_schema'),
                     os.environ.get('looker_scheduled_send_audit_table'),
                     scheduled_df)


def run_and_insert_view_files(cur, sdk_=None):
    """Extract and insert project view file metadata."""

    if sdk_.__class__.__name__ != 'Looker40SDK':
        sdk_ = looker_sdk.init40(os.environ.get('looker_creds'))
    scheduled_df = get_view_file_data(sdk_)
    return insert_df(cur,
                     os.environ.get('looker_audit_log_schema'),
                     os.environ.get('looker_project_view_file_audit_table'),
                     scheduled_df)


def run_and_insert_data_group_data(cur, sdk_=None):
    """Extract and insert datagroup metadata."""

    if sdk_.__class__.__name__ != 'Looker40SDK':
        sdk_ = looker_sdk.init40(os.environ.get('looker_creds'))
    datagroup_df = get_datagroup_data(sdk_)
    return insert_df(cur,
                     os.environ.get('looker_audit_log_schema'),
                     os.environ.get('looker_datagroup_audit_table'),
                     datagroup_df)


def run_and_insert_explorer_and_field_data(cur, sdk_=None):
    """Extract and insert explorer and field metadata."""

    if sdk_.__class__.__name__ != 'Looker40SDK':
        sdk_ = looker_sdk.init40(os.environ.get('looker_creds'))

    df_explorer, df_explorer_field = get_model_data(sdk_)
    try:
        insert_df(cur,
                  os.environ.get('looker_audit_log_schema'),
                  os.environ.get('looker_explorer_audit_table'),
                  df_explorer)

        insert_df(cur,
                  os.environ.get('looker_audit_log_schema'),
                  os.environ.get('looker_explorer_field_audit_table'),
                  df_explorer_field)
        return True, None
    except Exception as e:
        print(str(e))
        return False, str(e)


SDK_CRED = 'looker_admin.ini'
if __name__ == '__main__':
    os.environ['looker_audit_log_schema'] = 'cistern_experimental.experimental'
    os.environ['looker_look_audit_table'] = 'looker_look_audit_log'
    os.environ['looker_dashboard_audit_table'] = 'looker_dashboard_audit_log'
    os.environ['looker_datagroup_audit_table'] = 'looker_datagroup_audit_log'
    os.environ['looker_explorer_audit_table'] = 'looker_explorer_audit_log'
    os.environ['looker_explorer_field_audit_table'] = 'looker_explorer_field_audit_log'
    os.environ['looker_scheduled_send_audit_table'] = 'looker_scheduled_sends_audit_log'
    os.environ['looker_project_view_file_audit_table'] = 'looker_project_view_file_audit_log'
    os.environ['looker_creds'] = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'credentials', SDK_CRED)
    sdk = looker_sdk.init40(os.environ.get('looker_creds'))
    # cur = cistern_conn.snowflake_conn()
    cur=1
    sdk=1
    # run_and_insert_explorer_and_field_data(cur, sdk)

    # run_and_insert_data_group_data(cur, sdk)
    run_and_insert_look_data(cur, sdk)
    # run_and_insert_dashboard_data(cur, sdk)
    #
    #
    # run_and_insert_view_files(cur, sdk)
    #
    # run_and_insert_scheduled_sends_data(cur, sdk)
