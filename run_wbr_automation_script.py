from Python.WBR_Automation.wbr_utils import wbr_automation_utils as wau
from Python.WBR_Automation.wbr_utils.wbr_api_templates import *
import secrets

# SDK_CRED = 'looker.ini' # Personal API Access
# SDK_CRED = 'looker_service_acct.ini'  # service account API Access
SDK_CRED = 'looker_admin.ini' # admin access
if __name__ == '__main__':
    os.environ['image_save_location'] = '1CSWpQYcAWLX8mF0CWikkt0cxl7r9LmmV'
    os.environ['template_location'] = ''
    os.environ['output_location'] = '1C1J4gbxC1_hz04y2kMDheP2qrE2lmZho'  # WBR Output (mydrive)
    os.environ['looker_creds'] = os.path.join(os.path.dirname(__file__), 'credentials', SDK_CRED)

    os.environ['audit_log_schema'] = 'cistern_experimental.experimental'
    os.environ['audit_log_report_table'] = 'wbr_update_audit_log_report_level'
    os.environ['audit_log_inst_table'] = 'wbr_update_audit_log_instructions'
    os.environ['audit_log_looker_api_table'] = 'wbr_update_audit_log_looker_api'
    os.environ['audit_log_google_api_table'] = 'wbr_update_audit_log_google_api'
    os.environ['audit_log_query_table'] = 'wbr_update_audit_log_query_runner'
    os.environ['audit_log_slide_table'] = 'wbr_update_audit_log_slide_level'

    # os.environ['alert_channel_hook'] = 'TAY84HH6D/B07PSLVK4GL/DKACCR4y7bGQtp9BlZVr6oD1'  # alert test channel
    os.environ['alert_channel_hook'] = 'TAY84HH6D/B07QQU0KX7A/nZCDcGsAP4gXwJd9dkrGZlkK'  # wbr_tactical
    wbr_pune_hook = 'TAY84HH6D/B07QV7ZC5JM/NcbwwXqbuf3d1KV35mGtIFts'

    os.environ['is_test_run'] = 'False' # True = does not save in gsheets
    os.environ['log_updates'] = 'True' # False = does not save in audit log tables

    os.environ['run_id'] = secrets.token_hex(32)
    os.environ['query_tag'] = 'WBR_automation'


    slides_in_scope = None

    decks_to_run = [
        spo, 

        zo,
        seo,
        company_wide,
        local,
        enterprise,
        operations_qualification,
        appointments,
        strategic_finance,
        provider_product,
        scheduling,
        new_patient_wbr_v3,
        interop,
        payor_wellhive,
        payor_bsc,
        trust_safety,
        service



    ]

    for d in decks_to_run:
        wau.run_main_wbr_script(d)
