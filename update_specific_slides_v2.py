import os
from Python.WBR_Automation.wbr_utils import wbr_automation_utils as wau
import secrets

TESTING_TEMPLATE = '1oFgnIQ_Qo367eK0RKDVo8p-oT7uEPC7uQrT2ZJzv1-o'  # testing template

PRS_ID = os.environ.get('PRS_ID') or TESTING_TEMPLATE

CREATE_COPY = bool(os.environ.get('CREATE_COPY', False))
# SDK_CRED = 'looker_admin.ini'
SDK_CRED = 'looker_service_acct.ini'

SLIDES_IN_SCOPE = [35]
if __name__ == '__main__':
    os.environ['image_save_location'] = '1CSWpQYcAWLX8mF0CWikkt0cxl7r9LmmV'
    os.environ['looker_creds'] = os.path.join(os.path.dirname(__file__), 'credentials', SDK_CRED)

    os.environ['audit_log_schema'] = 'cistern_experimental.experimental'
    os.environ['audit_log_report_table'] = 'wbr_update_audit_log_report_level'
    os.environ['audit_log_inst_table'] = 'wbr_update_audit_log_instructions'
    os.environ['audit_log_looker_api_table'] = 'wbr_update_audit_log_looker_api'
    os.environ['audit_log_google_api_table'] = 'wbr_update_audit_log_google_api'
    os.environ['audit_log_query_table'] = 'wbr_update_audit_log_query_runner'
    os.environ['audit_log_slide_table'] = 'wbr_update_audit_log_slide_level'

    # os.environ['alert_channel_hook'] = 'TAY84HH6D/B07PSLVK4GL/DKACCR4y7bGQtp9BlZVr6oD1'

    os.environ['is_test_run'] = 'True'  # True = does not save in gsheets
    os.environ['log_updates'] = 'False'
    os.environ['is_mbr'] = 'False' #True = process the decks at MBR level
    os.environ['run_id'] = secrets.token_hex(32)
    os.environ['query_tag'] = 'WBR_automation_specific_slides'


    template = {'template_id': PRS_ID,
                'destination_folder_id': '',

                'create_copy': CREATE_COPY,
                'update_hidden': True,
                'slides_in_scope': SLIDES_IN_SCOPE,
                # 'slack_alert': None,
                # 'slack_hook': None #os.environ.get('alert_channel_hook')
                }

    decks_to_run = [
        template
    ]

    for d in decks_to_run:
        wau.run_main_wbr_script(d)
