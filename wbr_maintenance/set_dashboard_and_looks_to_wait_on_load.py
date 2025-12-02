import os
import looker_sdk
from Python.automation_util import cistern_conn

LOOK_EXCLUSION_LIST = []
DASHBOARD_EXCLUSION_LIST = []

def update_dashboards(cur, e=None):
    sdk = looker_sdk.init40(os.environ.get('looker_creds'))
    dashboard_update = looker_sdk.models40.WriteDashboard(load_configuration='wait')

    get_dashboard_id_query = '''
    select DASHBOARD_ID from cistern_experimental.EXPERIMENTAL.looker_dashboard_audit_log_vw
    where LOAD_CONFIGURATION != 'wait'
    '''
    dashboards_in_scope = cur.sql(get_dashboard_id_query).collect()

    completed_updates = []
    for d in dashboards_in_scope:
        try:
            if d[0] in DASHBOARD_EXCLUSION_LIST:
                continue
            else:
                a = sdk.update_dashboard(str(d[0]), dashboard_update)
                if a.load_configuration == 'wait':
                    completed_updates.append(d[0])
                    print(f'Completed {len(completed_updates)} of {len(dashboards_in_scope)} updates')
        except Exception as e:
            print(f'Could not update dashboard {d[0]}: {e}')
    return True, completed_updates


def update_looks(cur, e=None):
    sdk = looker_sdk.init40(os.environ.get('looker_creds'))
    look_update = looker_sdk.models40.WriteLookWithQuery(is_run_on_load=False)

    get_look_id_query = '''
    select LOOK_ID from cistern_experimental.EXPERIMENTAL.looker_look_audit_log_vw
    where IS_RUN_ON_LOAD
    '''
    looks_in_scope = cur.sql(get_look_id_query).collect()

    completed_updates = []
    for l in looks_in_scope:
        try:
            if l[0] in LOOK_EXCLUSION_LIST:
                continue
            else:
                sdk.update_look(str(l[0]), look_update)
                completed_updates.append(l[0])
                print(f'Completed {len(completed_updates)} of {len(looks_in_scope)} updates')
        except Exception as e:
            print(f'Could not update {l[0]}: {e}')
    return True, completed_updates


def update_wbr_looks(cur, e=None):
    sdk = looker_sdk.init40(os.environ.get('looker_creds'))
    look_update = looker_sdk.models40.WriteLookWithQuery(is_run_on_load=False)

    get_look_id_query = '''
    select distinct a.LOOK_ID
    from cistern_experimental.EXPERIMENTAL.WBR_AUDIT_LOG_VW  a
        left join cistern_experimental.EXPERIMENTAL.LOOKER_LOOK_AUDIT_LOG_VW b on a.LOOK_ID = b.LOOK_ID
    where REPORT_START_TIME_UTC >=dateadd('day',-8,getdate())
    and b.IS_RUN_ON_LOAD
    '''
    looks_in_scope = cur.sql(get_look_id_query).collect()

    completed_updates = []
    for l in looks_in_scope:
        try:
            if l[0] in LOOK_EXCLUSION_LIST:
                continue
            else:
                sdk.update_look(str(l[0]), look_update)
                completed_updates.append(l[0])
                print(f'Completed {len(completed_updates)} of {len(looks_in_scope)} updates')
        except Exception as e:
            print(f'Could not update {l[0]}: {e}')
    return True, completed_updates


SDK_CRED = 'looker_admin.ini'
if __name__ == '__main__':
    os.environ['looker_creds'] = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'credentials', SDK_CRED)
    cur = cistern_conn.snowflake_conn(use_sso=False)
    # update_looks(cur)
    # update_dashboards(cur)
