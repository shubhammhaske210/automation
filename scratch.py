import Python.automation_util.gdrive_utils as gu


from Python.WBR_Automation.wbr_utils import wbr_automation_utils as wau
import os
import looker_sdk


# SDK_CRED = 'looker.ini'
SDK_CRED = 'looker_service_acct.ini'
if __name__ == '__main__':
    # Login to gdrive
    os.environ['looker_creds'] = os.path.join(os.path.dirname(__file__), 'credentials', SDK_CRED)
    sdk = looker_sdk.init40(os.environ.get('looker_creds'))

    x= sdk.all_scheduled_plans()
    x=1
